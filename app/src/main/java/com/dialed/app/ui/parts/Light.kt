package com.dialed.app.ui.parts

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.State
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import com.dialed.app.catalog.Face
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.theme.Room

/** The colour of the light that this look of the face throws, with a soft change when the look changes. */
@Composable
fun lightOf(face: Face, choices: Map<String, String>): State<Color> {
    val shelf = LocalShelf.current
    val living = shelf[face]
    var light by remember(face) { mutableStateOf(shelf.lights[face.id] ?: NO_LIGHT) }
    LaunchedEffect(living, choices) { if (living != null) light = living.darkroom.light(living.full(choices)).also { shelf.lights[face.id] = it } }
    return animateColorAsState(light, tween(700), label = "light")
}

val NO_LIGHT = Color(0xFF55524C)

/** The room: black, with the light of the face behind the watch. [height] is where the watch hangs, from the top. */
fun Modifier.room(height: Float = 0.36f, strength: Float = 1f, light: () -> Color): Modifier = drawBehind {
    val l = light()
    val k = strength * l.alpha
    drawRect(Room.Black)
    val at = Offset(size.width / 2, size.height * height)
    val far = maxOf(size.width, size.height) * 0.62f
    drawRect(Brush.radialGradient(
        0f to l.copy(alpha = 0.46f * k), 0.35f to l.copy(alpha = 0.27f * k),
        0.70f to l.copy(alpha = 0.08f * k), 1f to Color.Transparent, center = at, radius = far,
    ))
}
