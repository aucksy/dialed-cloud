package com.dialed.app.ui.live

import android.content.Context
import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Path
import android.graphics.PorterDuff
import android.util.Log
import androidx.compose.runtime.Stable
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.Find
import com.dialed.app.wardrobe.FacePack
import com.dialed.player.FacePlayer
import com.dialed.player.FaceSetting
import com.dialed.player.FaceSource
import com.dialed.player.FaceState
import com.dialed.player.apkFaceSource
import com.dialed.player.lightOf
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.util.Calendar
import kotlin.math.abs

/** Where the faces come from: the packs in the app, or the face folders in a test. */
interface FaceBox {
    fun source(face: Face): FaceSource

    /** The settings the phone can send along with a face. */
    fun travels(face: Face): Set<String>
}

/** A face that is ready to live on the screen. [player] draws on the main thread only. */
@Stable
class Living(val face: Face, val player: FacePlayer, val travels: Set<String>, val darkroom: Darkroom) {
    /** The settings that go to the watch: the colours first, the on/off ones last. */
    val sent: List<FaceSetting> = player.settings.filter { it.id in travels }
        .sortedBy { when (it.kind) { FaceSetting.Kind.COLOR -> 0; FaceSetting.Kind.TOGGLE -> 2; else -> 1 } }

    /** The settings that only the watch itself can change. */
    val watchOnly: List<FaceSetting> = player.settings.filter { it.id !in travels }

    /** The choices with nothing missing and nothing extra, so that two equal looks are equal. */
    fun full(choices: Map<String, String>): Map<String, String> = sent.associate { s ->
        s.id to (choices[s.id]?.takeIf { v -> s.options.any { it.id == v } } ?: s.defaultId)
    }

    /** "Racing Green, Vintage": how a person would name this look. */
    fun nameOf(choices: Map<String, String>): String = full(choices).let { all ->
        sent.filter { it.kind != FaceSetting.Kind.TOGGLE }.mapNotNull { s -> s.options.firstOrNull { it.id == all[s.id] }?.name }.joinToString(", ")
    }
}

/**
 * The faces that are open. One is opened when a place on the screen asks for it, and stays open as long as it is shown.
 * Of the others only the last [spare] ones stay: each open face holds its pictures, and there are many faces. Main thread only.
 */
@Stable
class Shelf(
    private val box: FaceBox,
    private val scope: CoroutineScope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate),
    private val work: CoroutineDispatcher = Dispatchers.Default.limitedParallelism(2),
    private val bench: CoroutineDispatcher = Dispatchers.Default.limitedParallelism(1),
    /** About as large as the glass on the stage: pictures are read in the size that is asked for first. */
    private val first: Int = 480,
    private val spare: Int = 8,
) {
    private val ready = mutableStateMapOf<String, Living>()
    private val asked = HashSet<String>()
    private val shown = HashMap<String, Int>()
    private val idle = LinkedHashSet<String>() // the longest away first

    /** The light that a face threw last, so that a page that comes back is not grey first. */
    val lights = HashMap<String, Color>()

    operator fun get(face: Face): Living? = ready[face.id]

    fun want(face: Face) {
        if (!asked.add(face.id)) return
        scope.launch {
            runCatching { withContext(work) { open(face) } }
                .onSuccess { ready[face.id] = it; if (face.id !in shown) { idle.add(face.id); tidy() } }
                .onFailure { Log.e("Shelf", "cannot open ${face.id}", it); asked.remove(face.id) }
        }
    }

    /** A place on the screen shows this face from now on, until [leave]. */
    fun hold(face: Face) {
        shown.merge(face.id, 1, Int::plus)
        idle.remove(face.id)
        want(face)
    }

    fun leave(face: Face) {
        val left = (shown[face.id] ?: return) - 1
        if (left > 0) { shown[face.id] = left; return }
        shown.remove(face.id)
        if (face.id in ready) { idle.add(face.id); tidy() }
    }

    private fun tidy() {
        while (idle.size > spare) {
            val old = idle.first()
            idle.remove(old); asked.remove(old)
            ready.remove(old)?.player?.release()
        }
    }

    private val stills = HashMap<String, ImageBitmap>()

    /** The small still picture of a face, for a page that shows many faces at one time: in the look of [choices] when there is a picture of it, else as the face starts. */
    suspend fun still(face: Face, from: Resources, choices: Map<String, String> = emptyMap()): ImageBitmap = Find.picture(face, choices).let { own ->
        val key = own ?: face.id
        stills[key] ?: withContext(work) {
            if (own != null) from.assets.open(own).use { BitmapFactory.decodeStream(it) }.asImageBitmap()
            else BitmapFactory.decodeResource(from, face.previewRes, BitmapFactory.Options().apply { inScaled = false; inSampleSize = 2 }).asImageBitmap()
        }.also { stills[key] = it }
    }

    /** For tests: open it here and now, and keep it. */
    fun put(face: Face) { ready[face.id] = open(face); asked.add(face.id); shown.merge(face.id, 1, Int::plus) }

    /** For tests: the faces that are open now. */
    val open: Set<String> get() = ready.keys.toSet()

    private fun open(face: Face): Living = timed("open ${face.id}") {
        val source = box.source(face)
        val player = FacePlayer(source)
        player.blackCorners = false
        // The first drawing reads all pictures. Do it here, so that no frame on the screen has to wait for it.
        val b = Bitmap.createBitmap(first, first, Bitmap.Config.ARGB_8888)
        player.draw(Canvas(b), first.toFloat(), FaceState(epochMillis = TEN_PAST_TEN))
        b.recycle()
        Living(face, player, box.travels(face), Darkroom(source, bench))
    }

    /** Memory is short: let go of the pictures. The next drawing reads them again. */
    fun rest() { stills.clear(); ready.values.forEach { it.player.release() } }
}

/** Makes small still pictures of a face, away from the main thread, with a player of its own. */
class Darkroom(private val source: FaceSource, private val bench: CoroutineDispatcher) {
    private var player: FacePlayer? = null
    private val sets = LinkedHashMap<String, List<ImageBitmap>>()
    private val lights = HashMap<Map<String, String>, Color>()

    /**
     * One small picture per option of [setting], all with the other [choices] kept, taken so that the options can be
     * told apart: by day, else in the dark (a lume), else asleep; and from close by when only a small part changes.
     */
    suspend fun options(setting: FaceSetting, choices: Map<String, String>, px: Int): List<ImageBitmap> {
        val others = choices - setting.id
        val key = "${setting.id}|$px|${others.toSortedMap()}"
        sets[key]?.let { return it }
        val made = withContext(bench) {
            timed("${setting.options.size} pictures of ${setting.id}") { develop(setting.options.map { others + (setting.id to it.id) }, px).map { it.asImageBitmap() } }
        }
        if (sets.size > 24) sets.remove(sets.keys.first())
        sets[key] = made
        return made
    }

    /** The colour of the light this look throws into the room. */
    suspend fun light(choices: Map<String, String>): Color =
        lights[choices] ?: withContext(bench) { Color(lightOf(print(choices, DAY, 48, WHOLE))) }.also { lights[choices] = it }

    private fun develop(looks: List<Map<String, String>>, px: Int): List<Bitmap> {
        fun shoot(moment: Moment, frame: Frame) = looks.map { print(it, moment, px, frame) }
        var moment = DAY
        var prints = shoot(DAY, WHOLE)
        for (m in listOf(NIGHT, ASLEEP)) {
            if (kinds(prints) == looks.size) break
            val p = shoot(m, WHOLE)
            if (kinds(p) > kinds(prints)) { prints = p; moment = m }
        }
        val frame = close(prints)
        if (frame != WHOLE) prints = shoot(moment, frame)
        if (moment != DAY || kinds(prints) == looks.size) return prints
        // Two options are twins by day but not by night. The one that changes with the hour shows both halves.
        val night = shoot(NIGHT, frame)
        return prints.mapIndexed { i, day ->
            val twin = prints.indices.firstOrNull { it != i && !differ(day, prints[it]) && differ(night[i], night[it]) }
            if (twin != null && changed(day, night[i]) > changed(prints[twin], night[twin])) halves(day, night[i]) else day
        }
    }

    private fun print(choices: Map<String, String>, moment: Moment, px: Int, frame: Frame): Bitmap {
        val p = player ?: FacePlayer(source).also { it.blackCorners = false; player = it }
        val big = Bitmap.createBitmap(px * 2, px * 2, Bitmap.Config.ARGB_8888)
        val side = px * 2 / frame.side
        val c = Canvas(big).apply { translate(-frame.x * side, -frame.y * side) }
        p.draw(c, side, FaceState(epochMillis = moment.at, choices = choices, ambient = moment.ambient))
        return Bitmap.createScaledBitmap(big, px, px, true)
    }

    /** How many of the [prints] a person can tell apart. */
    private fun kinds(prints: List<Bitmap>): Int =
        prints.fold(emptyList<Bitmap>()) { seen, p -> if (seen.all { differ(it, p) }) seen + p else seen }.size

    private fun differ(a: Bitmap, b: Bitmap) = changed(a, b) > 0.004f

    /** The part of the picture, 0..1, that is clearly not the same. */
    private fun changed(a: Bitmap, b: Bitmap): Float {
        val u = pixels(a); val v = pixels(b)
        return u.indices.count { far(u[it], v[it]) } / u.size.toFloat()
    }

    /** The square round everything that changes, when that is only a small part of the dial. */
    private fun close(prints: List<Bitmap>): Frame {
        val w = prints[0].width
        val all = prints.map(::pixels)
        val hit = all[0].indices.filter { i -> all.any { far(it[i], all[0][i]) } }
        if (hit.isEmpty()) return WHOLE
        val x0 = hit.minOf { it % w }; val x1 = hit.maxOf { it % w } + 1
        val y0 = hit.first() / w; val y1 = hit.last() / w + 1
        val side = maxOf(maxOf(x1 - x0, y1 - y0) * 1.16f / w, 0.36f)
        if (side > 0.74f) return WHOLE
        return Frame(((x0 + x1) / 2f / w - side / 2).coerceIn(0f, 1 - side), ((y0 + y1) / 2f / w - side / 2).coerceIn(0f, 1 - side), side)
    }

    private fun halves(day: Bitmap, night: Bitmap): Bitmap = day.copy(Bitmap.Config.ARGB_8888, true).also {
        val w = it.width
        val cut = Path().apply { moveTo(w * 0.62f, 0f); lineTo(w.toFloat(), 0f); lineTo(w.toFloat(), w.toFloat()); lineTo(w * 0.38f, w.toFloat()); close() }
        Canvas(it).apply { clipPath(cut); drawColor(android.graphics.Color.TRANSPARENT, PorterDuff.Mode.CLEAR); drawBitmap(night, 0f, 0f, null) }
    }

    private fun pixels(b: Bitmap) = IntArray(b.width * b.height).also { b.getPixels(it, 0, b.width, 0, 0, b.width, b.height) }

    private fun far(p: Int, q: Int) = p != q && (abs((p and 255) - (q and 255)) > 28 || abs((p shr 8 and 255) - (q shr 8 and 255)) > 28 || abs((p shr 16 and 255) - (q shr 16 and 255)) > 28)

    private class Moment(val at: Long, val ambient: Float)
    private data class Frame(val x: Float, val y: Float, val side: Float)
    private companion object {
        val DAY = Moment(TEN_PAST_TEN, 0f)
        val NIGHT = Moment(TEN_PAST_TEN + 12 * 3_600_000L, 0f)
        val ASLEEP = Moment(TEN_PAST_TEN, 1f)
        val WHOLE = Frame(0f, 0f, 1f)
    }
}

/** For `adb logcat -s Dialed`: how long the slow things take. */
private inline fun <T> timed(what: String, work: () -> T): T {
    val t = System.nanoTime()
    return work().also { Log.i("Dialed", "$what: ${(System.nanoTime() - t) / 1_000_000} ms") }
}

/** Every still picture shows the same moment: ten past ten in the morning, with the sun up. */
val TEN_PAST_TEN: Long = Calendar.getInstance().apply {
    set(Calendar.HOUR_OF_DAY, 10); set(Calendar.MINUTE, 8); set(Calendar.SECOND, 36); set(Calendar.MILLISECOND, 0)
}.timeInMillis

/** The packs that the app carries in its assets. */
class AssetFaces(context: Context) : FaceBox {
    private val app = context.applicationContext
    private val dir: File by lazy {
        val stamp = app.packageManager.getPackageInfo(app.packageName, 0).lastUpdateTime
        val all = File(app.noBackupFilesDir, "faces")
        all.listFiles()?.filter { it.name != "$stamp" }?.forEach { it.deleteRecursively() }
        File(all, "$stamp").apply { mkdirs() }
    }

    override fun source(face: Face): FaceSource {
        // Android reads resources only from a real file, so the pack is copied out once per version of the app.
        val apk = File(dir, "${face.id}.apk")
        if (!apk.exists()) {
            val part = File(dir, "${face.id}.part")
            app.assets.open(face.apkAsset).use { i -> part.outputStream().use { i.copyTo(it) } }
            check(part.renameTo(apk)) { "cannot keep ${face.id}" }
        }
        return apkFaceSource(app, apk)
    }

    override fun travels(face: Face): Set<String> = FacePack.open(app.assets, face.id).base.choices.keys
}

val LocalShelf = staticCompositionLocalOf<Shelf> { error("no shelf") }
