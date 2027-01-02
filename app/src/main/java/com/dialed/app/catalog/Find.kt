package com.dialed.app.catalog

import androidx.compose.runtime.Immutable

/** A colour that a person can look for. [word] stands in "24 blue faces"; the three tones, light to deep, paint its button. */
enum class Shade(val title: String, val light: Long, val tone: Long, val deep: Long, val word: String = title.lowercase()) {
    BLACK("Black", 0xFF4A4A50, 0xFF17171A, 0xFF050506),
    GREY("Grey", 0xFFC9CBCF, 0xFF8A8D93, 0xFF4E5157),
    WHITE("White", 0xFFFFFFFF, 0xFFECECEE, 0xFFBFC1C6),
    CREAM("Cream", 0xFFFFF8E8, 0xFFEFE1C4, 0xFFC9B48C),
    GOLD("Gold", 0xFFF7E2A8, 0xFFD2AC5C, 0xFF87642A),
    BROWN("Brown", 0xFFB98A5E, 0xFF7A4E2D, 0xFF3C2414),
    ORANGE("Orange", 0xFFFFB46B, 0xFFEE7A22, 0xFFA3460C),
    RED("Red", 0xFFF0655C, 0xFFBE1F2A, 0xFF64101A),
    PINK("Pink", 0xFFFFD0DC, 0xFFEE8FAC, 0xFFB04E70),
    PURPLE("Purple", 0xFFB79BEA, 0xFF7347B5, 0xFF38206A),
    NAVY("Dark blue", 0xFF4A659F, 0xFF1B2F5E, 0xFF0A1530),
    BLUE("Blue", 0xFF9CCBFA, 0xFF3D82D6, 0xFF1B4689),
    TEAL("Turquoise", 0xFF9BE5E0, 0xFF25A09F, 0xFF0D5558),
    GREEN("Green", 0xFF8CC79A, 0xFF2E7D4F, 0xFF123E27);

    /** The faces that can wear this colour, the strongest first, each with the look that does it. */
    internal val wearers: Map<String, Map<String, String>> by lazy {
        Shades.LOOKS[name].orEmpty().split('|').filter { ' ' in it }.associate { it.substringBefore(' ') to readChoices(it.substringAfter(' ')) }
    }
}

/** What the person looks for: a [shade], only the [free] faces, or both. Empty: all faces. */
@Immutable
data class Find(val shade: Shade? = null, val free: Boolean = false) {
    val on: Boolean get() = shade != null || free

    /** The faces that fit. With a colour the strongest come first, so that they hang in the middle of the wall. */
    val faces: List<Face> by lazy {
        val some = shade?.wearers?.keys?.mapNotNull { id -> FaceCatalog.faces.firstOrNull { it.id == id } } ?: FaceCatalog.faces
        if (free) some.filter { it.free } else some
    }

    /** Each of these faces in the colour that was asked for. */
    val looks: Map<String, Map<String, String>> by lazy { shade?.let { s -> faces.associate { it.id to s.wearers.getValue(it.id) } }.orEmpty() }

    /** "24 blue faces", "16 free faces", "4 free blue faces". */
    val title: String get() = faces.size.let { n -> "$n ${if (free) "free " else ""}${shade?.let { it.word + " " }.orEmpty()}${if (n == 1) "face" else "faces"}" }

    /** What a group says when only [n] of its [all] faces fit: "2 of 7 are blue". The price beside it is still that of the whole group. */
    fun part(n: Int, all: Int): String = "$n of $all ${if (n == 1) "is" else "are"} ${listOfNotNull(shade?.word, "free".takeIf { free }).joinToString(" and ")}"

    /** Enough of them for a wall. Fewer would hang there again and again, so the collections show them. */
    val wall: Boolean get() = faces.size >= 7

    fun save(): String = "${shade?.name.orEmpty()};$free"

    companion object {
        fun read(text: String) = Find(Shade.entries.firstOrNull { it.name == text.substringBefore(';') }, text.endsWith("true"))

        /** The small still picture of a look that is not the one the face starts with; null when the app has none. */
        fun picture(face: Face, choices: Map<String, String>): String? =
            choices.takeIf { it.isNotEmpty() }?.let { "${face.id.substringAfter('_')}-${it.toSortedMap().entries.joinToString("-") { (k, v) -> k + v }}" }?.takeIf { it in Shades.PICTURES }?.let { "looks/$it.webp" }
    }
}

private fun readChoices(text: String) = text.split(';').associate { it.substringBefore('=') to it.substringAfter('=') }
