package com.dialed.app.ui.parts

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.interaction.InteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.live.LocalStill
import kotlinx.coroutines.delay

/** The numbers of all movement in Dialed. Nobody types their own: that is why everything feels like one thing. */
object Motion {
    /** How far a thing goes in under the finger. */
    const val PRESS = 0.96f

    /** Between two things that come one after the other, in milliseconds. */
    const val APART = 40

    /** Fast, then a long soft stop. */
    val Out = CubicBezierEasing(0.16f, 1f, 0.3f, 1f)

    /** A thing that a finger takes, pushes over and lets go: slow for a moment, then quick, then soft. For what moves by itself and must be seen. */
    val Push = CubicBezierEasing(0.42f, 0f, 0.12f, 1f)

    fun <T> press() = spring<T>(0.5f, 900f)
    fun <T> settle() = spring<T>(0.8f, 320f)
    fun <T> bounce() = spring<T>(0.45f, 380f)
}

/** It gives way under the finger and springs back. */
@Composable
fun Modifier.gives(touch: InteractionSource, most: Float = Motion.PRESS): Modifier {
    val pressed by touch.collectIsPressedAsState()
    val k = animateFloatAsState(if (pressed) most else 1f, Motion.press(), label = "press")
    return graphicsLayer { scaleX = k.value; scaleY = k.value }
}

/** When a page opens, its parts come up one after the other: [order] 0 first. */
@Composable
fun Modifier.comes(order: Int = 0): Modifier {
    if (LocalStill.current) return this
    val t = remember { Animatable(0f) }
    LaunchedEffect(Unit) { delay(80L + order * Motion.APART); t.animateTo(1f, tween(460, easing = Motion.Out)) }
    return graphicsLayer { alpha = t.value; translationY = (1f - t.value) * 26.dp.toPx() }
}

/** Words of which only the letters that change move: a new number rolls in, like a date on a dial. */
@Composable
fun Roll(text: String, style: TextStyle, color: Color, modifier: Modifier = Modifier, silent: Boolean = false) {
    val even = remember(style) { style.copy(fontFeatureSettings = "tnum") }
    Row(modifier.clearAndSetSemantics { if (!silent) contentDescription = text }) {
        text.forEachIndexed { i, c ->
            key(i) {
                AnimatedContent(c, transitionSpec = {
                    (slideInVertically(Motion.settle()) { it } + fadeIn(tween(160))) togetherWith (slideOutVertically(Motion.settle()) { -it } + fadeOut(tween(120))) using SizeTransform(clip = false)
                }, label = "roll") { Text("$it", style = even, color = color, maxLines = 1, softWrap = false) }
            }
        }
    }
}

/** A ring of light that leaves the watch when its look changes, so that nobody misses that it did. */
@Stable
class Wave {
    internal val at = Animatable(1f)
    suspend fun go() { at.snapTo(0f); at.animateTo(1f, tween(820, easing = Motion.Out)) }
}

/** Draws the [wave] from the edge of a watch as large as [part] of the shorter side, in the middle of this place. */
fun Modifier.wave(wave: Wave, part: Float, light: () -> Color): Modifier = drawBehind {
    val t = wave.at.value
    if (t >= 1f) return@drawBehind
    val r = size.minDimension / 2 * part * (0.96f + 0.62f * t)
    val l = light()
    val k = (1f - t) * (1f - t)
    drawCircle(Brush.radialGradient(
        0f to Color.Transparent, 0.70f to Color.Transparent, 0.90f to l.copy(alpha = 0.75f * k), 0.94f to Color.White.copy(alpha = 0.55f * k), 1f to Color.Transparent,
        center = center, radius = r,
    ), r)
}
