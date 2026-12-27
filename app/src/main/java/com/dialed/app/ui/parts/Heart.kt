package com.dialed.app.ui.parts

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.dialed.app.catalog.Face
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.theme.Room
import kotlinx.coroutines.launch
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/** The faces a person gave a heart, the newest first. They stay on the phone, unless the person said yes to the counting (ui/share). */
@Immutable
data class Hearts(val ids: List<String> = emptyList(), val tap: (Face) -> Unit = {})

/** Give [face] a heart, or take it back. A new heart jumps, and small sparks fly off. */
@Composable
fun HeartButton(face: Face, hearts: Hearts, modifier: Modifier = Modifier) {
    val on = face.id in hearts.ids
    val still = LocalStill.current
    val hand = rememberTouch()
    val scope = rememberCoroutineScope()
    val touch = remember { MutableInteractionSource() }
    val full by animateFloatAsState(if (on) 1f else 0f, tween(if (on) 140 else 220), label = "heart")
    val jump = remember(face.id) { Animatable(1f) }
    val spark = remember(face.id) { Animatable(1f) }
    Box(
        modifier.gives(touch, 0.86f).drawBehind {
            val t = spark.value
            if (t >= 1f) return@drawBehind
            for (i in 0 until 10) {
                val a = (i * 36f + 18f) * PI.toFloat() / 180f
                val far = size.minDimension * (0.30f + (if (i % 2 == 0) 0.42f else 0.30f) * t)
                drawCircle(Room.Gold.copy(alpha = (1f - t) * 0.95f), (if (i % 2 == 0) 2.6.dp else 1.8.dp).toPx() * (1f - 0.5f * t), Offset(center.x + cos(a) * far, center.y + sin(a) * far))
            }
        }.size(48.dp).clip(CircleShape).background(Room.Fill).border(1.dp, Room.Line, CircleShape)
            .toggleable(on, touch, ripple(color = Room.Ink), role = Role.Checkbox) {
                if (it) hand.beat() else hand.soft()
                hearts.tap(face)
                if (it && !still) {
                    scope.launch { jump.snapTo(0.5f); jump.animateTo(1f, Motion.bounce()) }
                    scope.launch { spark.snapTo(0f); spark.animateTo(1f, tween(620, easing = Motion.Out)) }
                }
            }.semantics { contentDescription = "Heart for ${face.name}" },
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.size(24.dp).graphicsLayer { scaleX = jump.value; scaleY = jump.value }) {
            Icon(Icons.Heart, null, Modifier.size(24.dp).graphicsLayer { alpha = 1f - full }, tint = Room.Ink)
            Icon(Icons.HeartFull, null, Modifier.size(24.dp).graphicsLayer { alpha = full }, tint = Room.Gold)
        }
    }
}
