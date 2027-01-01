@file:OptIn(androidx.compose.animation.ExperimentalSharedTransitionApi::class)

package com.dialed.app.ui

import android.app.Application
import android.graphics.Bitmap
import android.graphics.Canvas
import android.view.View
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SharedTransitionLayout
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.animateScrollBy
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshots.Snapshot
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performTouchInput
import androidx.core.graphics.Insets
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.model.WatchConnection
import com.dialed.app.model.WatchStatus
import com.dialed.app.shop.Counter
import com.dialed.app.shop.EVERYTHING
import com.dialed.app.shop.Rights
import com.dialed.app.transport.PushStatus
import com.dialed.app.ui.home.HomeScreen
import com.dialed.app.ui.home.WallScreen
import com.dialed.app.ui.live.FaceBox
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalNow
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.live.Shelf
import com.dialed.app.ui.parts.Flight
import com.dialed.app.ui.parts.LocalFlight
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.StageScreen
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.RoomTheme
import com.dialed.app.ui.wear.HandOver
import com.dialed.player.FolderFaceSource
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import org.junit.Assume.assumeTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.Calendar
import kotlin.math.PI
import kotlin.math.pow
import kotlin.math.sin

/**
 * The real app as a film, one picture each 16 milliseconds, for the promo reels. A finger that is not there pushes the real screens.
 * It runs only on the branch "film" (FILM=1): the other builds do not need 800 pictures. Beside the pictures stands takes/<name>.json: the
 * finger, the time on the dial, and the places of words that must not be in an ad (how many faces there are, "Unlocked", "New").
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = Application::class, qualifiers = "w412dp-h892dp-xxhdpi")
class FilmTest {
    @get:Rule val rule = createComposeRule()

    @Before fun onlyForFilms() = assumeTrue(System.getenv("FILM") == "1")

    private val out = File(System.getProperty("screens.out")!!, "takes").apply { mkdirs() }
    private val film = Wrist(WatchStatus(WatchConnection.CONNECTED, "Your watch"))
    private val all = Locks(Rights(setOf(EVERYTHING)), Counter())
    private val noon = Calendar.getInstance().apply { set(2026, Calendar.JUNE, 17, 10, 8, 30); set(Calendar.MILLISECOND, 0) }.timeInMillis
    private fun the(key: String) = FaceCatalog.faces.first { it.id == "lucent_$key" }.copy(free = false)

    private object Folders : FaceBox {
        private val root = File(System.getProperty("faces.root")!!)
        private val line = File(System.getProperty("line.json")!!).readText()
        private fun key(face: Face) = face.id.substringAfter('_')
        private val folders = root.list()!!.associateBy { it.lowercase() }
        override fun source(face: Face) = FolderFaceSource(File(root, "${folders.getValue("lucent-${key(face)}")}/app/src/main/res"))
        override fun travels(face: Face): Set<String> =
            Regex("\"(\\w+)\"").findAll(Regex("\"${key(face)}\":\\s*\\[([^]]*)]").find(line)!!.groupValues[1]).map { it.groupValues[1] }.toSet()
    }
    private val shelf = Shelf(Folders, CoroutineScope(Dispatchers.Unconfined), Dispatchers.Unconfined, Dispatchers.Unconfined)

    // ---------- the camera ----------
    private lateinit var view: View
    private val lean = Lean()
    private var take = ""
    private var n = 0
    private var on = false
    private var touch: Offset? = null
    private val rows = ArrayList<String>()

    private fun show(page: @Composable () -> Unit) {
        rule.mainClock.autoAdvance = false
        rule.setContent {
            view = LocalView.current
            CompositionLocalProvider(LocalShelf provides shelf, LocalStill provides false, LocalNow provides { noon + rule.mainClock.currentTime }, LocalWide provides false) { RoomTheme { page() } }
        }
        rule.mainClock.advanceTimeByFrame()
        rule.runOnUiThread { // the place of the camera hole, and of the line at the foot
            ViewCompat.dispatchApplyWindowInsets(view, WindowInsetsCompat.Builder().setInsets(WindowInsetsCompat.Type.systemBars(), Insets.of(0, 38 * 3, 0, 14 * 3)).build())
        }
        run(1_600)
    }

    private fun begin(name: String) { take = name; n = 0; rows.clear(); on = true }
    private fun end() { on = false; File(out, "$take.json").writeText("[\n" + rows.joinToString(",\n") + "\n]\n"); println("TAKE $take: $n pictures") }
    private fun mark(what: String) { println("MARK $take $n $what"); rows += "{\"mark\":\"$what\",\"n\":$n}" }

    /** Words that an ad must not show: they change, or they are about money. */
    private fun hidden(): String {
        val found = ArrayList<String>()
        for (w in listOf("Unlocked", "New", ", new", "face of", "worn", " faces")) for (node in rule.onAllNodes(hasText(w, substring = true), useUnmergedTree = true).fetchSemanticsNodes(atLeastOneRootRequired = false)) {
            val s = node.config.getOrNull(SemanticsProperties.Text)?.joinToString { it.text }.orEmpty()
            val hide = when (w) { "New" -> s == "New"; "Unlocked", ", new" -> true; else -> s.any { it.isDigit() } }
            val b = node.boundsInRoot
            if (hide) found += "[${b.left.toInt()},${b.top.toInt()},${b.right.toInt()},${b.bottom.toInt()},\"$w\"]"
        }
        return found.joinToString(",")
    }

    /** One step of 16 milliseconds, and its picture. */
    private fun step() {
        val t = rule.mainClock.currentTime
        rule.runOnUiThread { lean.x = 13f * sin(2 * PI * t / 5_200).toFloat(); lean.y = 4f * sin(2 * PI * t / 7_100).toFloat(); Snapshot.sendApplyNotifications() }
        rule.mainClock.advanceTimeByFrame()
        rule.waitForIdle()
        if (!on) return
        val b = rule.runOnIdle { Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888).also { view.draw(Canvas(it)) } }
        File(out, "$take-%04d.jpg".format(n)).outputStream().use { b.compress(Bitmap.CompressFormat.JPEG, 93, it) }
        b.recycle()
        rows += "{\"n\":$n,\"t\":${rule.mainClock.currentTime},\"lean\":${lean.x},\"finger\":${touch?.let { "[${it.x.toInt()},${it.y.toInt()}]" }},\"hide\":[${hidden()}]}"
        n++
    }

    private fun run(ms: Int) = repeat(ms / 16) { step() }

    private fun at(x: Float, y: Float) = Offset(view.width * x, view.height * y)

    /** The finger comes down, draws a line that ends with speed, and lets go. */
    private fun push(from: Offset, to: Offset, ms: Int, power: Double = 1.7) {
        val root = rule.onRoot()
        root.performTouchInput { down(from) }
        touch = from
        val steps = ms / 16
        for (i in 1..steps) {
            val p = from + (to - from) * (i.toDouble() / steps).pow(power).toFloat()
            root.performTouchInput { moveTo(p) }
            touch = p
            step()
        }
        root.performTouchInput { up() }
        touch = null
    }

    private fun tap(p: Offset) {
        val root = rule.onRoot()
        root.performTouchInput { down(p) }; touch = p
        repeat(5) { step() }
        root.performTouchInput { up() }; touch = null
    }

    // ---------- the takes ----------
    /** The first page glides. The thumb goes with the page until it lets go. */
    @Test fun home() {
        var go by mutableStateOf(false)
        lateinit var pages: LazyListState
        val spots = hashMapOf("group_classics" to 2, "group_chrono" to 4, "group_tailor" to 6, "group_wrist" to 0)
        show {
            val list = rememberLazyListState().also { pages = it }
            LaunchedEffect(go) { if (go) list.animateScrollBy(list.layoutInfo.visibleItemsInfo.take(2).sumOf { it.size }.toFloat(), tween(2_100, easing = CubicBezierEasing(0.36f, 0f, 0.14f, 1f))) }
            HomeScreen(emptyMap(), film, all, lean, {}, {}, {}, {}, {}, list, spots = spots)
        }
        begin("home")
        run(160)
        rule.runOnUiThread { go = true; Snapshot.sendApplyNotifications() }
        val rows = { rule.runOnIdle { pages.layoutInfo.visibleItemsInfo.associate { it.index to it.offset } } }
        var gone = 0f
        var was = rows()
        repeat(2_128 / 16) {
            touch = if (gone < view.height * 0.5f) Offset(view.width * 0.66f, view.height * 0.80f - gone) else null
            step()
            val now = rows()
            now.keys.firstOrNull { it in was }?.let { gone += was.getValue(it) - now.getValue(it) }
            was = now
        }
        mark("rest")
        run(320)
        end()
    }

    /** Like the list of the app, but the marks below the watch start at its first face: these faces come from many groups. */
    private class Reel(private val l: List<Face>) : AbstractList<Face>() {
        override val size get() = l.size
        override fun get(index: Int) = l[index]
        override fun indexOf(element: Face) = l.indexOfFirst { it.id == element.id }.coerceAtLeast(0)
    }

    private enum class Place { WALL, STAGE }
    private val START = 11

    /** The wall glides; one watch opens and flies to the stage; the next ones come; a new colour; and the face goes to the watch. */
    @Test fun path() {
        val stage = Reel(listOf("poise", "birdseye", "necklace", "serpent", "kaleido", "tweed", "filament", "map", "gt", "record", "flurry", "pebbles").map(::the))
        val line = listOf(
            "tourbillon", "kaleido", "serpent", "tweed", "filament", "birdseye", "gt",
            "record", "abyss", "poise", "necklace", "openwork", "map", "selene", "soleil", "flurry", "sunray", "blacktie", "pebbles",
            "eclipse", "regatta", "houndstooth", "iris", "sextant", "nightwatch", "herringbone", "giant", "chalkstripe", "raven", "spiral", "velvet", "glencheck", "pearls", "doctor", "sector", "dome", "rally",
            "runway", "windowpane", "plasma", "medusa", "disco", "sequin", "betta", "magnolia", "butterfly", "ribbon", "planets", "tape", "radio", "hourglass", "meter", "orbit", "cockpit", "summit", "kintsugi", "facet", "swirl", "marble", "weave", "bubble", "loop",
        ).filter { n -> FaceCatalog.faces.any { it.id == "lucent_$n" } }.map(::the) // without those that wait, when the app hides them
        var walls by mutableStateOf(line)
        var round by mutableIntStateOf(0)
        var rest = line[0]
        var place by mutableStateOf(Place.WALL)
        var sent by mutableStateOf<Face?>(null)
        var news by mutableStateOf<PushStatus>(PushStatus.Sending)
        var looks by mutableStateOf(mapOf<String, Map<String, String>>())
        show {
            val pager = rememberPagerState(2) { stage.size }
            SharedTransitionLayout(Modifier.background(Room.Black)) {
                AnimatedContent(place, transitionSpec = {
                    (fadeIn(tween(380)) + scaleIn(tween(520, easing = Motion.Out), 0.94f)) togetherWith (fadeOut(tween(220)) + scaleOut(tween(320, easing = Motion.Out), 1.05f))
                }, label = "place") { here ->
                    CompositionLocalProvider(LocalFlight provides Flight(this@SharedTransitionLayout, this)) {
                        when (here) {
                            Place.WALL -> key(round) { WallScreen(walls, looks, film, all, lean, walls[START], { rest = it }, { place = Place.STAGE }, {}) }
                            Place.STAGE -> StageScreen(stage, pager, looks, film, all, lean, { f, l -> looks = looks + (f.id to l) }, { sent = it }, {}, {}, {}, {})
                        }
                    }
                }
            }
            AnimatedContent(sent, transitionSpec = { fadeIn(tween(320)) togetherWith fadeOut(tween(240)) using null }, label = "handover") {
                if (it != null) HandOver(it, looks[it.id].orEmpty(), news, null, false, lean, {}, {}, {})
            }
        }
        val glide = {
            push(at(0.74f, 0.50f), at(0.30f, 0.36f), 520)
            run(540)
            push(at(0.36f, 0.62f), at(0.52f, 0.30f), 460)
            run(1_200)
        }
        // First without the camera: where does the wall stop? The necklace takes that place.
        glide()
        println("The wall stops at ${rest.name}")
        rule.runOnUiThread {
            val a = walls.indexOf(rest)
            val b = walls.indexOf(the("necklace"))
            walls = walls.toMutableList().apply { val x = this[a]; this[a] = this[b]; this[b] = x }
            round = 1
            Snapshot.sendApplyNotifications()
        }
        run(1_600)
        begin("path")
        run(48)
        glide()
        mark("rests at ${rest.name}")
        tap(at(0.5f, 0.40f))
        mark("stage")
        run(720)
        push(at(0.80f, 0.42f), at(0.30f, 0.42f), 380); run(500)
        mark("second")
        push(at(0.80f, 0.42f), at(0.30f, 0.42f), 380); run(560)
        mark("third")
        val prints = rule.onAllNodesWithContentDescription(": ", substring = true, useUnmergedTree = true).fetchSemanticsNodes()
            .filter { it.config.getOrNull(SemanticsProperties.Selected) != null && it.boundsInRoot.center.x in 0f..view.width.toFloat() }.sortedBy { it.boundsInRoot.center.x }
        prints.forEach { println("PRINT ${it.config.getOrNull(SemanticsProperties.ContentDescription)} ${it.boundsInRoot}") }
        tap(prints[1].boundsInRoot.center); mark("colour"); run(960)
        val button = rule.onNodeWithText("Put it on my watch").fetchSemanticsNode().boundsInRoot
        tap(button.center)
        mark("send")
        run(1_216)
        rule.runOnUiThread { news = PushStatus.Done(false); Snapshot.sendApplyNotifications() }
        mark("done")
        run(2_200)
        end()
    }
}
