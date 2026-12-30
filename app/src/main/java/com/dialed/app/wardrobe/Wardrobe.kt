package com.dialed.app.wardrobe

import android.content.res.AssetManager
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog

/** A face with the choices that make its look, e.g. "lucent_soleil" with tone=3, finish=1. */
data class WornLook(val faceId: String, val choices: Map<String, String>)

/** From the package the watch reports back to a face and a look. */
object Wardrobe {
    private val LOOK = Regex("""\.v\d+$""")

    /** "com.dialedfaces.app.watchfacepush.lucent.gt.v012" -> "com.dialedfaces.app.watchfacepush.lucent.gt" */
    fun family(packageName: String): String = packageName.replace(LOOK, "")

    fun faceOf(packageName: String): Face? =
        family(packageName).let { f -> FaceCatalog.every.firstOrNull { it.packageName == f } } // also one that the app hides

    /** Null when it is not a catalog face. A look this app no longer ships reads as the face with no choices. */
    fun lookOf(packageName: String, open: (Face) -> FacePack): WornLook? {
        val face = faceOf(packageName) ?: return null
        val choices = runCatching { open(face).byPackage(packageName)?.choices }.getOrNull()
        return WornLook(face.id, choices ?: emptyMap())
    }

    /** Reads the pack: call off the main thread. */
    fun lookOf(assets: AssetManager, packageName: String): WornLook? =
        lookOf(packageName) { FacePack.open(assets, it.id) }
}
