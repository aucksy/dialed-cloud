package com.dialed.app.ui.home

import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Find
import com.dialed.app.catalog.Shade
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice

/**
 * Find a face: a palette of colours, and a way to see only the faces full of facts. Each tap works at once, so the page behind
 * already shows what fits. What would leave no face at all is dim and cannot be tapped.
 */
@Composable
fun FindSheet(find: Find, onFind: (Find) -> Unit, onClose: () -> Unit) {
    BackHandler(onBack = onClose)
    val wide = LocalWide.current
    Box(Modifier.fillMaxSize()) {
        // A tap beside the sheet closes it. A screen reader has the cross.
        Box(Modifier.fillMaxSize().background(Color.Black.copy(alpha = 0.46f)).clickable(remember { MutableInteractionSource() }, null, onClick = onClose).semantics { contentDescription = "Close" })
        val shape = if (wide) RoundedCornerShape(topStart = 28.dp, bottomStart = 28.dp) else RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp)
        BoxWithConstraints(Modifier.fillMaxSize(), contentAlignment = if (wide) Alignment.CenterEnd else Alignment.BottomCenter) {
            Column(
                (if (wide) Modifier.width(500.dp).fillMaxHeight() else Modifier.fillMaxWidth().heightIn(max = maxHeight * 0.86f)).clip(shape).background(Room.Sheet).border(1.dp, Room.Line, shape)
                    .pointerInput(Unit) { detectTapGestures { } } // a tap on the sheet stays on the sheet
                    .windowInsetsPadding(WindowInsets.safeDrawing.only(if (wide) WindowInsetsSides.Vertical + WindowInsetsSides.End else WindowInsetsSides.Bottom + WindowInsetsSides.Horizontal)),
            ) {
                Row(Modifier.fillMaxWidth().padding(start = 24.dp, end = 12.dp, top = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("Find a face", Modifier.weight(1f).semantics { heading() }, style = Voice.Group, color = Room.Ink)
                    RoundButton(Icons.Close, "Close", onClose)
                }
                Column(Modifier.weight(1f, fill = false).clicks().verticalScroll(rememberScrollState()).padding(bottom = 8.dp)) {
                    Text("Colour", Modifier.padding(start = 24.dp, top = 8.dp, bottom = 6.dp).semantics { heading() }, style = Voice.Label, color = Room.Soft)
                    val across = (if (wide) 7 else 5) - if (LocalDensity.current.fontScale > 1.3f) 1 else 0
                    Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp).selectableGroup()) {
                        Shade.entries.chunked(across).forEach { row ->
                            Row(Modifier.fillMaxWidth()) {
                                row.forEach { s ->
                                    val to = Find(s, find.full)
                                    Swatch(s, find.shade == s, to.faces.size, Modifier.weight(1f)) { onFind(if (find.shade == s) find.copy(shade = null) else to) }
                                }
                                repeat(across - row.size) { Box(Modifier.weight(1f)) }
                            }
                        }
                    }
                    Text("Facts", Modifier.padding(start = 24.dp, top = 12.dp, bottom = 6.dp).semantics { heading() }, style = Voice.Label, color = Room.Soft)
                    FlowRow(Modifier.fillMaxWidth().padding(horizontal = 20.dp).selectableGroup(), Arrangement.spacedBy(8.dp)) {
                        Chip("All faces", !find.full, true) { onFind(find.copy(full = false)) }
                        Chip("Full of facts", find.full, find.copy(full = true).faces.isNotEmpty()) { onFind(find.copy(full = true)) }
                    }
                    Text("Full of facts: ${Find.MANY} or more on one face, like steps, heart rate, battery and weather.", Modifier.padding(start = 24.dp, end = 24.dp, top = 4.dp), style = Voice.Small, color = Room.Soft)
                }
                Row(Modifier.fillMaxWidth().padding(start = 12.dp, end = 24.dp, top = 8.dp, bottom = 16.dp), verticalAlignment = Alignment.CenterVertically) {
                    if (find.on) TextLink("Clear", { onFind(Find()) })
                    else Box(Modifier.width(12.dp))
                    BigButton(if (find.on) "Show ${find.title}" else "Show all ${FaceCatalog.faces.size} faces", onClose, Modifier.weight(1f))
                }
            }
        }
    }
}

/** One colour: a small dial with the light of the sun on it, and its name. */
@Composable
private fun Swatch(shade: Shade, on: Boolean, count: Int, modifier: Modifier, onTap: () -> Unit) {
    val hand = rememberTouch()
    val touch = remember { MutableInteractionSource() }
    val grow by animateFloatAsState(if (on) 1f else 0f, Motion.bounce(), label = "swatch")
    Column(
        modifier.gives(touch, 0.92f).selectable(on, touch, null, enabled = count > 0, role = Role.RadioButton) { hand.step(); onTap() }
            .semantics { contentDescription = "${shade.title}, $count ${if (count == 1) "face" else "faces"}" }
            .graphicsLayer { alpha = if (count > 0) 1f else 0.28f }.padding(vertical = 4.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(Modifier.size(56.dp).drawBehind {
            drawCircle(Room.Gold.copy(alpha = grow.coerceIn(0f, 1f)), size.minDimension / 2 - 1.dp.toPx(), style = Stroke(2.dp.toPx()))
            sun(shade, size.minDimension / 2 - (4f + 2f * grow).dp.toPx())
        })
        Text(shade.title, Modifier.padding(top = 2.dp), style = Voice.Small, color = if (on) Room.Ink else Room.Soft, textAlign = TextAlign.Center, maxLines = 1)
    }
}

/** Brushed metal in one colour: four bright rays and four deep ones, as on a dial in the sun. */
internal fun DrawScope.sun(shade: Shade, r: Float, at: Offset = center) {
    val (a, b, c) = listOf(shade.light, shade.tone, shade.deep).map(::Color)
    drawCircle(Brush.sweepGradient(0f to b, 0.10f to a, 0.22f to b, 0.36f to c, 0.50f to b, 0.60f to a, 0.72f to b, 0.86f to c, 1f to b, center = at), r, at)
    drawCircle(Color.White.copy(alpha = 0.26f), r, at, style = Stroke(1.dp.toPx()))
    drawCircle(Color.Black.copy(alpha = 0.34f), r * 0.10f, at)
}

@Composable
private fun Chip(words: String, on: Boolean, enabled: Boolean, onTap: () -> Unit) {
    val hand = rememberTouch()
    val touch = remember { MutableInteractionSource() }
    Box(
        Modifier.gives(touch).heightIn(min = 48.dp).selectable(on, touch, null, enabled = enabled, role = Role.RadioButton) { if (!on) { hand.step(); onTap() } }.graphicsLayer { alpha = if (enabled) 1f else 0.38f },
        contentAlignment = Alignment.Center,
    ) {
        Text(words, Modifier.clip(CircleShape).background(if (on) Room.Gold else Room.Fill).border(1.dp, if (on) Room.Gold else Room.Line, CircleShape).padding(horizontal = 18.dp, vertical = 9.dp), style = Voice.Label, color = if (on) Room.OnGold else Room.Ink)
    }
}

/** What is looked for now, and the way back to all faces. */
@Composable
internal fun Found(find: Find, onClear: () -> Unit, modifier: Modifier = Modifier) {
    Row(modifier.fillMaxWidth().padding(start = 24.dp, end = 10.dp), verticalAlignment = Alignment.CenterVertically) {
        find.shade?.let { s -> Box(Modifier.padding(end = 10.dp).size(20.dp).drawBehind { sun(s, size.minDimension / 2) }) }
        Text(find.title, Modifier.weight(1f).semantics { heading() }, style = Voice.Title, color = Room.Ink)
        TextLink("Show all", onClear, color = Room.Gold)
    }
}
