package com.dialed.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import com.dialed.app.R

/**
 * The app is a dark room with one watch in it. The room has no colour of its own: the face gives the light.
 * So there is one theme, black, and one accent, gold.
 */
object Room {
    val Black = Color(0xFF09090A)
    val Sheet = Color(0xFF161618)
    val Ink = Color(0xFFF6F3ED)
    val Soft = Ink.copy(alpha = 0.72f)
    val Faint = Ink.copy(alpha = 0.56f)
    val Line = Ink.copy(alpha = 0.16f)
    val Fill = Ink.copy(alpha = 0.09f)
    val Warn = Color(0xFFFFB59E)
    /** Champagne gold, the colour of Dialed: the way forward, what is chosen, what is done. Words on it are [OnGold]. */
    val Gold = Color(0xFFD8BC7A)
    val OnGold = Color(0xFF221A06)
}

object Voice {
    val Sans = FontFamily(
        Font(R.font.archivo_500, FontWeight.Medium),
        Font(R.font.archivo_600, FontWeight.SemiBold),
        Font(R.font.archivo_700, FontWeight.Bold),
    )
    val Head = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Bold, fontSize = 32.sp, lineHeight = 36.sp, letterSpacing = (-0.015).em, lineBreak = LineBreak.Heading)
    val Group = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Bold, fontSize = 24.sp, lineHeight = 29.sp, letterSpacing = (-0.01).em)
    val Title = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 25.sp)
    val Body = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Medium, fontSize = 16.sp, lineHeight = 23.sp)
    /** Body for words in the middle of the screen: the lines share the width evenly. */
    val Say = Body.copy(textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
    val Label = TextStyle(fontFamily = Sans, fontWeight = FontWeight.SemiBold, fontSize = 15.sp, lineHeight = 20.sp)
    val Small = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Medium, fontSize = 13.sp, lineHeight = 18.sp)
    val Button = TextStyle(fontFamily = Sans, fontWeight = FontWeight.Bold, fontSize = 17.sp, lineHeight = 20.sp)

    /** Each face signs its name in the letters of its own dial. */
    fun name(faceId: String): TextStyle = when (faceId.substringAfter('_')) {
        "soleil", "selene", "sextant", "sector" -> sign(R.font.marcellus_regular, 48f)
        "tourbillon" -> sign(R.font.cormorant_garamond_medium, 54f)
        "words" -> sign(R.font.cormorant_garamond_medium_italic, 56f)
        "magnolia", "butterfly", "necklace", "pearls", "blossom", "ribbon", "velvet", "pleat" -> sign(R.font.bodonimoda_400, 46f)
        "horizon", "city" -> sign(R.font.jost_300, 50f)
        "filament", "scales" -> sign(R.font.jost_300, 50f, 0.04f)
        "poise", "garden", "circuit", "swirl", "facet", "elixir", "straw", "peacock", "opal", "turbine", "flip", "donut", "ramen", "buddy", "keys", "crane", "tunnel", "rope",
        "zip", "insomnia", "midnight", "lantern", "serpent", "sequin", "betta", "raven", "nightdrive" -> sign(R.font.jost_500, 46f)
        "planets", "hourglass", "pace", "orbit", "dome", "columns", "pebbles", "groove", "firstsnow", "aloft", "prism", "knot", "chateau", "skyline", "lightning" -> sign(R.font.outfit_300, 46f, -0.01f)
        "tape", "mixer", "radio" -> sign(R.font.ibm_plex_mono_medium, 42f, -0.03f)
        "record" -> sign(R.font.barlow_condensed_bold, 50f, 0.01f)
        "overprint", "bloc", "meter", "paper" -> sign(R.font.archivo_black, 44f, -0.02f)
        "pulse", "loop" -> sign(R.font.spacegrotesk_500, 46f, -0.02f)
        "abyss", "gt", "summit", "aperture", "palace", "velodrome", "cockpit" -> sign(R.font.sairasemicondensed_600, 48f)
        "beach", "theatre", "cablecar", "dominoes", "pendulums", "wheels", "map", "water", "shutter", "kintsugi", "weave" -> sign(R.font.archivo_700, 42f, -0.015f)
        else -> Head
    }

    private fun sign(font: Int, size: Float, spacing: Float = 0f) =
        TextStyle(fontFamily = FontFamily(Font(font)), fontSize = size.sp, lineHeight = (size * 1.12f).sp, letterSpacing = spacing.em)
}

@Composable
fun RoomTheme(content: @Composable () -> Unit) = MaterialTheme(
    colorScheme = darkColorScheme(
        primary = Room.Gold, onPrimary = Room.OnGold, background = Room.Black, onBackground = Room.Ink,
        surface = Room.Black, onSurface = Room.Ink, onSurfaceVariant = Room.Soft, outline = Room.Line,
    ),
    content = content,
)
