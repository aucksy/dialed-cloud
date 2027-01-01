package com.dialed.app.catalog

import androidx.annotation.DrawableRes

/** One watch face of the line. Its looks live in its pack, see wardrobe/FacePack. */
data class Face(
    val id: String,                 // "lucent_soleil", also the asset key
    val name: String,               // "Soleil"
    val kind: String,               // "Sunray dial"
    val line: String,               // what it does, in one breath
    @param:DrawableRes val previewRes: Int,
    val packageName: String,        // the family, com.dialedfaces.app.watchfacepush.lucent.soleil; a look adds .vNNN
    val apkAsset: String,           // the complete base look: "faces/lucent_soleil.apk"
    val free: Boolean = false,
    /** It is new this month. */
    val fresh: Boolean = false,
    /** It is made better first: see HIDE_WAITING. */
    val waits: Boolean = false,
)

/** Faces that belong together and are bought together. One of them is free. */
data class Group(
    /** Also the id of the product in Play Console. It can never change. */
    val id: String,
    val name: String,
    val line: String,
    val faces: List<Face>,
    /** It is new this month. */
    val fresh: Boolean = false,
) {
    val free: Face get() = faces.first { it.free }
    val paid: List<Face> get() = faces.filter { !it.free }
}
