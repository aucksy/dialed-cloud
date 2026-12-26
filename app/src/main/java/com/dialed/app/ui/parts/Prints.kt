package com.dialed.app.ui.parts

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.Orientation
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.live.Living
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import com.dialed.player.FaceSetting

/**
 * The options of one setting. Each is a small real picture of the face with that option, so nobody has to guess
 * what "Racing Green" looks like. With [names] the words stand below.
 */
@Composable
fun Prints(living: Living, setting: FaceSetting, choices: Map<String, String>, onPick: (String) -> Unit, modifier: Modifier = Modifier,
           each: Dp = 46.dp, names: Boolean = false, edge: Dp = 24.dp) {
    val px = with(LocalDensity.current) { each.roundToPx() }
    val all = living.full(choices)
    val others = all - setting.id
    var made by remember(living, setting) { mutableStateOf<List<ImageBitmap>?>(null) }
    LaunchedEffect(living, setting, others, px) { made = living.darkroom.options(setting, all, px) }
    val hand = rememberTouch()
    val gap = if (names) 4.dp else 6.dp
    val cell = if (names) maxOf(each + 12.dp, 78.dp) else each + 10.dp
    BoxWithConstraints(modifier.fillMaxWidth()) {
        val scroll = rememberScrollState()
        // Start with the chosen one in sight.
        val at = setting.options.indexOfFirst { it.id == all[setting.id] }.coerceAtLeast(0)
        val step = with(LocalDensity.current) { (cell + gap).toPx() }
        val half = with(LocalDensity.current) { (maxWidth / 2).toPx() }
        LaunchedEffect(living, scroll.maxValue) { if (scroll.maxValue in 1..<Int.MAX_VALUE) scroll.scrollTo((step * (at + 0.5f) - half).toInt().coerceIn(0, scroll.maxValue)) }
        Row(
            Modifier.clicks(Orientation.Horizontal, cell + gap, Feel.TICK).horizontalScroll(scroll).widthIn(min = maxWidth).padding(horizontal = edge).selectableGroup(),
            horizontalArrangement = Arrangement.spacedBy(gap, if (names) Alignment.Start else Alignment.CenterHorizontally),
        ) {
            setting.options.forEachIndexed { i, o ->
                val on = o.id == all[setting.id]
                val grow by animateFloatAsState(if (on) 1f else 0f, Motion.bounce(), label = "pick")
                val label = titleOf(setting, o.id, o.name)
                val touch = remember { MutableInteractionSource() }
                Column(
                    Modifier.width(cell).gives(touch, 0.92f).selectable(on, touch, null, role = Role.RadioButton) {
                        if (!on) { hand.step(); onPick(o.id) }
                    }.semantics { contentDescription = "${setting.title}: $label" },
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Box(
                        Modifier.padding(vertical = 4.dp).size(each + 10.dp).drawBehind {
                            drawCircle(Room.Gold.copy(alpha = grow.coerceIn(0f, 1f)), size.minDimension / 2 - 1.dp.toPx(), style = Stroke(2.dp.toPx()))
                        },
                        contentAlignment = Alignment.Center,
                    ) {
                        val pic = made?.getOrNull(i)
                        val m = Modifier.size(each).graphicsLayer { val k = 1f - 0.06f * grow; scaleX = k; scaleY = k }.clip(CircleShape)
                        if (pic != null) Image(pic, null, m) else Box(m.background(Room.Fill))
                    }
                    if (names) Text(label, Modifier.padding(top = 2.dp), style = Voice.Small, color = if (on) Room.Ink else Room.Soft,
                        textAlign = TextAlign.Center, maxLines = 2, overflow = TextOverflow.Ellipsis)
                }
            }
        }
    }
}

/** An on/off setting has no names for its two sides. */
fun titleOf(setting: FaceSetting, id: String, name: String): String =
    if (setting.kind == FaceSetting.Kind.TOGGLE) (if (id.equals("TRUE", true)) "On" else "Off") else name
