package com.dialed.app.wear.ui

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
import androidx.wear.compose.material3.ColorScheme
import androidx.wear.compose.material3.MaterialTheme
import com.dialed.app.wear.R

/** The same dark room as on the phone, but really black: here the room is the glass of the watch. Its light is gold. */
object Room {
    val Black = Color(0xFF000000)
    val Ink = Color(0xFFF6F3ED)
    val Soft = Ink.copy(alpha = 0.76f)
    val Warn = Color(0xFFFFB59E)
    val Gold = Color(0xFFD8BC7A)
    val OnGold = Color(0xFF221A06)
}

/** All words stand in the middle of a round glass, so the lines share the width evenly. */
object Voice {
    private val sans = FontFamily(Font(R.font.archivo_500, FontWeight.Medium), Font(R.font.archivo_700, FontWeight.Bold))
    val Head = TextStyle(fontFamily = sans, fontWeight = FontWeight.Bold, fontSize = 28.sp, lineHeight = 31.sp, letterSpacing = (-0.015).em, textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
    val News = TextStyle(fontFamily = sans, fontWeight = FontWeight.Bold, fontSize = 22.sp, lineHeight = 25.sp, letterSpacing = (-0.01).em, textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
    val Title = TextStyle(fontFamily = sans, fontWeight = FontWeight.Bold, fontSize = 18.sp, lineHeight = 21.sp, textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
    val Text = TextStyle(fontFamily = sans, fontWeight = FontWeight.Medium, fontSize = 14.sp, lineHeight = 18.sp, textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
    val Button = TextStyle(fontFamily = sans, fontWeight = FontWeight.Bold, fontSize = 16.sp, lineHeight = 20.sp, textAlign = TextAlign.Center, lineBreak = LineBreak.Heading)
}

@Composable
fun RoomTheme(content: @Composable () -> Unit) = MaterialTheme(
    colorScheme = ColorScheme(primary = Room.Gold, onPrimary = Room.OnGold, background = Room.Black, onBackground = Room.Ink, onSurface = Room.Ink, onSurfaceVariant = Room.Soft),
    content = content,
)
