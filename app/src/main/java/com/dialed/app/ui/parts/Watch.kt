package com.dialed.app.ui.parts

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.dialed.app.catalog.Face
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LiveFace
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.theme.Room
import kotlin.math.PI
import kotlin.math.cos

/** How much of the watch's width is glass. */
const val GLASS = 0.885f

/** A quiet dark titanium watch, so that the eye goes to the face. The light on the metal follows the phone. */
@Composable
fun WatchCase(modifier: Modifier = Modifier, lean: Lean? = null, crown: Boolean = true, wind: () -> Float = { 0f }, glass: @Composable BoxScope.() -> Unit) {
    Box(modifier.aspectRatio(1f).drawBehind { case(lean?.x ?: 0f, crown, wind()) }, contentAlignment = Alignment.Center) {
        Box(Modifier.fillMaxSize(GLASS), content = glass)
    }
}

@Composable
fun LiveWatch(
    face: Face,
    choices: Map<String, String>,
    modifier: Modifier = Modifier,
    lean: Lean? = null,
    asleep: () -> Float = { 0f },
    shift: () -> Long = { 0L },
    running: Boolean = true,
    everyFrames: Int = 1,
    crown: Boolean = true,
    /** How far the crown is turned: 1 is one click. */
    wind: () -> Float = { 0f },
) = WatchCase(modifier, lean, crown, wind) {
    LiveFace(face, choices, Modifier.fillMaxSize(), lean, asleep, shift, running, everyFrames)
}

/** A small picture of a face, round, without a watch around it. The words beside it say the same, so nobody has to read it aloud. */
@Composable
fun Dial(face: Face, modifier: Modifier = Modifier) {
    val shelf = LocalShelf.current
    val from = LocalContext.current.resources
    val picture by produceState<ImageBitmap?>(null, face.id) { value = shelf.still(face, from) }
    Box(modifier.clip(CircleShape).background(Room.Black)) {
        picture?.let { Image(it, null, Modifier.fillMaxSize(), filterQuality = FilterQuality.Medium) }
        Box(Modifier.fillMaxSize().border(1.dp, Room.Ink.copy(alpha = 0.20f), CircleShape))
    }
}

private val METAL = listOf(0f to 0xFF2A2A2D, 0.10f to 0xFF7E7E84, 0.17f to 0xFF38383C, 0.33f to 0xFF1B1B1D, 0.45f to 0xFF4C4C51,
    0.58f to 0xFF97979D, 0.66f to 0xFF3A3A3E, 0.82f to 0xFF19191B, 0.93f to 0xFF515156, 1f to 0xFF2A2A2D).map { it.first to Color(it.second) }.toTypedArray()

private fun DrawScope.case(lean: Float, crown: Boolean, wind: Float) {
    val r = size.minDimension / 2
    val c = center
    // It hangs a little above the floor of the room.
    drawCircle(Brush.radialGradient(0.80f to Color.Black.copy(alpha = 0.62f), 1f to Color.Transparent, center = c + Offset(0f, r * 0.07f), radius = r * 1.13f), r * 1.13f, c + Offset(0f, r * 0.07f))
    val body = r * 0.985f
    if (crown) {
        val h = r * 0.27f
        val w = r * 0.10f
        val at = Offset(c.x + body - w * 0.45f, c.y - h / 2)
        drawRoundRect(Brush.verticalGradient(0f to Color(0xFF1C1C1E), 0.28f to Color(0xFF85858B), 0.5f to Color(0xFF3B3B3F), 0.75f to Color(0xFF5C5C61), 1f to Color(0xFF151517), startY = at.y, endY = at.y + h), at, Size(w, h), CornerRadius(w * 0.38f))
        // The grooves of the crown: they lie closer at its ends, as on a real one, and move when it turns.
        val turn = ((wind % 1f) + 1f) % 1f
        for (i in 0..9) {
            val y = at.y + h * (0.5f - 0.5f * cos(PI.toFloat() * ((i + turn) / 10f).coerceIn(0.06f, 0.94f)))
            drawLine(Color.Black.copy(alpha = 0.42f), Offset(at.x + w * 0.5f, y), Offset(at.x + w * 0.96f, y), r * 0.006f)
        }
    }
    rotate(lean * 2.2f, c) { drawCircle(Brush.sweepGradient(*METAL, center = c), body, c) }
    drawCircle(Color.Black.copy(alpha = 0.55f), body, c, style = Stroke(r * 0.012f))
    drawCircle(Color.White.copy(alpha = 0.20f), body * 0.972f, c, style = Stroke(r * 0.006f))
    drawCircle(Color(0xFF040405), body * 0.925f, c)
}
