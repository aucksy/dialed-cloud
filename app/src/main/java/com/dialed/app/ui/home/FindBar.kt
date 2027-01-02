package com.dialed.app.ui.home

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.dialed.app.catalog.Find
import com.dialed.app.catalog.Shade
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice

/**
 * The one bar at the foot of both first pages: all faces or only the free ones, and the colour. The wall also has the dice
 * here ([onToss]). What would leave no face at all is dim and cannot be tapped.
 */
@Composable
internal fun FindBar(find: Find, onFind: (Find) -> Unit, onColour: () -> Unit, modifier: Modifier = Modifier, onToss: (() -> Unit)? = null) {
    Row(modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp, Alignment.CenterHorizontally), Alignment.CenterVertically) {
        if (onToss != null) RoundButton(Icons.Dice, "Surprise me", onToss, filled = true, large = true)
        // The gold slides to the side that was tapped.
        val at = animateFloatAsState(if (find.free) 1f else 0f, Motion.settle(), label = "free")
        Row(
            Modifier.weight(1f, fill = false).widthIn(max = 300.dp).fillMaxWidth().clip(CircleShape).background(Room.Sheet).border(1.dp, Room.Line, CircleShape).drawBehind {
                val gap = 4.dp.toPx()
                val long = size.width / 2 - gap
                val high = size.height - 2 * gap
                drawRoundRect(Room.Gold, Offset(gap + at.value * long, gap), Size(long, high), CornerRadius(high / 2))
            }.selectableGroup(),
        ) {
            Side("All", !find.free, true) { onFind(find.copy(free = false)) }
            Side("Free", find.free, find.free || find.copy(free = true).faces.isNotEmpty()) { onFind(find.copy(free = true)) }
        }
        Colour(find.shade, onColour)
    }
}

@Composable
private fun RowScope.Side(words: String, on: Boolean, enabled: Boolean, onTap: () -> Unit) {
    val hand = rememberTouch()
    val ink by animateColorAsState(when { on -> Room.OnGold; enabled -> Room.Ink; else -> Room.Ink.copy(alpha = 0.34f) }, tween(200), label = "ink")
    Box(
        Modifier.weight(1f).heightIn(min = 56.dp).selectable(on, remember { MutableInteractionSource() }, null, enabled = enabled, role = Role.RadioButton) { if (!on) { hand.step(); onTap() } },
        contentAlignment = Alignment.Center,
    ) { Text(words, style = Voice.Button, color = ink, maxLines = 1) }
}

/** All the colours in one ring; or, when one is chosen, that colour with a gold edge. */
@Composable
private fun Colour(shade: Shade?, onTap: () -> Unit) {
    val hand = rememberTouch()
    val touch = remember { MutableInteractionSource() }
    Box(
        Modifier.gives(touch, 0.90f).size(56.dp).clip(CircleShape).background(Room.Sheet).clickable(touch, null, role = Role.Button) { hand.tick(); onTap() }
            .semantics { contentDescription = if (shade == null) "Choose a colour" else "Choose a colour, now ${shade.word}" }
            .drawBehind {
                val r = size.minDimension / 2
                drawCircle(if (shade == null) Room.Line else Room.Gold, r - 1.dp.toPx(), style = Stroke((if (shade == null) 1f else 2f).dp.toPx()))
                if (shade != null) sun(shade, r - 6.dp.toPx())
                else drawCircle(Brush.sweepGradient(WHEEL), r - 16.dp.toPx(), style = Stroke(9.dp.toPx()))
            },
    )
}

private val WHEEL = listOf(Shade.RED, Shade.ORANGE, Shade.GOLD, Shade.GREEN, Shade.TEAL, Shade.BLUE, Shade.PURPLE, Shade.PINK, Shade.RED).map { Color(it.tone) }
