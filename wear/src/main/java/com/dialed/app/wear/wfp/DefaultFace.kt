package com.dialed.app.wear.wfp

import android.content.Context
import android.content.pm.PackageManager
import android.util.Log
import java.io.File

/**
 * The face that this app brings along: Soleil, as it leaves the shop. Setup installs it and makes it active, so
 * Dialed owns the place on the watch: each later face lands there and shows at once, with no question. Taking a face
 * off brings this one back, so that place is never given away.
 *
 * It is the same APK as the phone's first look of Soleil (tools/wardrobe.py makes both), so the phone knows it too.
 */
object DefaultFace {
    const val PACKAGE = "com.dialedfaces.app.watchfacepush.lucent.soleil.v000"

    /** The plain first default face, on watches that were set up before version 1. */
    const val OLD_PACKAGE = "com.dialedfaces.app.watchfacepush.dialed.classic"

    const val APK_ASSET = "default_watchface.apk"
    const val TOKEN_ASSET = "default_watchface.token"
}

/**
 * All looks of a face have one package, so that the watch keeps what the wearer chose in the small fields when a new colour comes.
 * Which look it is stands in the manifest of the face, under [LOOK] (tools/wardrobe.py). Phone and watch call a look "<package>.v012".
 */
object Labels {
    const val LOOK = "com.dialedfaces.app.look"

    /** A face from before 1.17.0 has no label: there the look is in the package itself. */
    fun name(packageName: String, look: String?): String = if (look.isNullOrEmpty()) packageName else "$packageName.$look"
}

/** "…watchfacepush.lucent.soleil.v000" -> "Soleil", for when the phone's own name is not known. */
fun faceNameOf(packageName: String): String =
    packageName.replace(Regex("""\.v\d+$"""), "").substringAfterLast('.')
        .let { if (it.length < 3) it.uppercase() else it.replaceFirstChar(Char::uppercase) }

/** The files of the faces on this watch, so that the app can draw them: the last one that came, and the default. */
class Closet(context: Context) {
    private val app = context.applicationContext
    private val came = File(app.filesDir, "came")

    /** A place for a face that is on its way. */
    fun arrival(): File = File(came.apply { mkdirs() }, "arrival.part").apply { delete() }

    /** The face has arrived: give it its name. Without one it stays where it is, and nothing can draw it later. */
    fun keep(arrival: File): File {
        val info = runCatching { app.packageManager.getPackageArchiveInfo(arrival.path, PackageManager.GET_META_DATA) }.getOrNull() ?: return arrival
        val pkg = Labels.name(info.packageName, info.applicationInfo?.metaData?.getString(Labels.LOOK))
        val kept = File(came, "$pkg.apk")
        return if (arrival.renameTo(kept)) kept else arrival
    }

    /** Only [file] is on the watch now: the others can go. */
    fun tidy(file: File) {
        came.listFiles()?.filter { it != file }?.forEach { it.delete() }
    }

    fun find(packageName: String): File? =
        if (packageName == DefaultFace.PACKAGE) default() else File(came, "$packageName.apk").takeIf { it.exists() }

    /** The default face as a file, copied out of the app once per version. Null in a build without it. */
    @Synchronized
    fun default(): File? = try {
        val stamp = app.packageManager.getPackageInfo(app.packageName, 0).lastUpdateTime
        val file = File(app.filesDir, "default-$stamp.apk")
        if (!file.exists()) {
            app.filesDir.listFiles()?.filter { it.name.startsWith("default-") }?.forEach { it.delete() }
            val part = File(app.filesDir, "default.part")
            app.assets.open(DefaultFace.APK_ASSET).use { i -> part.outputStream().use { i.copyTo(it) } }
            check(part.renameTo(file))
        }
        file
    } catch (e: Exception) {
        Log.w("DialedCloset", "no default face in this build", e)
        null
    }

    fun defaultToken(): String? = runCatching {
        app.assets.open(DefaultFace.TOKEN_ASSET).bufferedReader().use { it.readText().trim() }
    }.getOrNull()?.ifEmpty { null }
}
