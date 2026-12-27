package com.dialed.app.ui.setup

import android.os.SystemClock
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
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
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.delay
import kotlin.math.exp

/** One thing that must happen on the way. [hint] stands below it while we wait for it. */
data class Stop(val text: String, val hint: String = "")

/** The seconds since [since] (SystemClock.elapsedRealtime), counted while this is on the screen. */
@Composable
fun rememberWait(since: Long?): State<Int> = produceState(seconds(since), since) {
    while (since != null) { value = seconds(since); delay(1_000) }
}

private fun seconds(since: Long?) = if (since == null) 0 else ((SystemClock.elapsedRealtime() - since) / 1_000).toInt().coerceAtLeast(0)

/**
 * What happens on the watch, as a line with places on it. [done] of them are behind us and gold; the next one is what we wait for.
 *
 * It is honest: a phone cannot see how far the Play Store of a watch is, so there is no per cent here. The line to the next
 * place has a bar that grows slower and slower and never gets to its end by itself. A place turns gold only when the phone knows it.
 */
@Composable
fun Journey(stops: List<Stop>, done: Int, seconds: () -> Int, modifier: Modifier = Modifier) {
    val still = LocalStill.current
    val beat = if (still || done >= stops.size) null else rememberInfiniteTransition(label = "wait").animateFloat(0f, 1f, infiniteRepeatable(tween(1500, easing = LinearEasing), RepeatMode.Restart), label = "beat")
    Column(modifier.widthIn(max = 360.dp).fillMaxWidth()) {
        stops.forEachIndexed { i, s ->
            val behind = i < done
            val now = i == done
            // When all of it is done at one time, the places light up one after the other.
            val wait = if (done == stops.size) (i - 1).coerceAtLeast(0) * 220 else 0
            val lit by animateFloatAsState(if (behind) 1f else 0f, tween(420, wait, Motion.Out), label = "lit")
            val line by animateFloatAsState(if (behind) 1f else 0f, tween(420, wait, Motion.Out), label = "line")
            Row(
                Modifier.fillMaxWidth().semantics(mergeDescendants = true) { stateDescription = if (behind) "Done" else if (now) "Waiting" else "Later" }.drawBehind {
                    val x = 13.dp.toPx(); val y = 12.dp.toPx(); val dot = 11.dp.toPx(); val gap = 5.dp.toPx()
                    if (i < stops.lastIndex) {
                        val a = y + dot + gap; val b = size.height + y - dot - gap
                        drawLine(Room.Line, Offset(x, a), Offset(x, b), 2.5.dp.toPx(), StrokeCap.Round)
                        if (line > 0f) drawLine(Room.Gold, Offset(x, a), Offset(x, a + (b - a) * line), 2.5.dp.toPx(), StrokeCap.Round)
                    }
                    val c = Offset(x, y)
                    drawCircle(if (now) Room.Gold else Room.Line, dot - 1.dp.toPx(), c, style = Stroke(2.dp.toPx()))
                    if (now) {
                        val t = beat?.value ?: 0.25f
                        val swell = 1f - (2 * t - 1) * (2 * t - 1)
                        drawCircle(Room.Gold.copy(alpha = 0.45f + 0.55f * swell), (3.2f + 2.2f * swell).dp.toPx(), c)
                    }
                    if (lit > 0f) drawCircle(Room.Gold, dot * lit, c)
                }.padding(bottom = if (i < stops.lastIndex) 20.dp else 0.dp),
                Arrangement.spacedBy(14.dp),
            ) {
                Box(Modifier.size(26.dp, 24.dp), contentAlignment = Alignment.Center) {
                    if (lit > 0f) Icon(Icons.Check, null, Modifier.size(17.dp).graphicsLayer { val k = 0.4f + 0.6f * lit; scaleX = k; scaleY = k; alpha = lit }, tint = Room.OnGold)
                }
                Column(Modifier.weight(1f), Arrangement.spacedBy(2.dp)) {
                    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
                        Text(s.text, Modifier.weight(1f), style = if (now) Voice.Body.copy(fontWeight = Voice.Button.fontWeight) else Voice.Body, color = if (now) Room.Ink else if (behind) Room.Soft else Room.Faint)
                        // Not read aloud: a voice that counts each second is no help.
                        if (now && done > 0) seconds().let { Roll("${it / 60}:${"%02d".format(it % 60)}", Voice.Body, Room.Gold, silent = true) }
                    }
                    if (now) Creep(seconds, Modifier.padding(top = 8.dp, bottom = 6.dp))
                    if (now && s.hint.isNotEmpty()) Text(s.hint, style = Voice.Small.copy(lineBreak = LineBreak.Heading), color = Room.Soft)
                }
            }
        }
    }
}

/** The bar of a wait whose end nobody knows: a light runs through it all the time, and the gold grows slower and slower. */
@Composable
fun Creep(seconds: () -> Int, modifier: Modifier = Modifier) {
    val run = if (LocalStill.current) null else rememberInfiniteTransition(label = "bar").animateFloat(-0.3f, 1.3f, infiniteRepeatable(tween(1_500, easing = LinearEasing), RepeatMode.Restart), label = "run")
    val full = animateFloatAsState(creep(seconds()), tween(1_000, easing = LinearEasing), label = "full")
    Box(modifier.fillMaxWidth().height(6.dp).clip(CircleShape).semantics { progressBarRangeInfo = ProgressBarRangeInfo.Indeterminate }.drawBehind {
        drawRect(Room.Line)
        drawRoundRect(Room.Gold, size = Size(size.width * full.value, size.height), cornerRadius = CornerRadius(size.height / 2))
        val x = (run?.value ?: return@drawBehind) * size.width
        val half = 46.dp.toPx()
        drawRect(Brush.horizontalGradient(listOf(Color.Transparent, Color.White.copy(alpha = 0.75f), Color.Transparent), x - half, x + half), Offset(x - half, 0f), Size(2 * half, size.height))
    })
}

/** From a small start towards nine tenths, slower and slower: half of it after about half a minute. */
private fun creep(seconds: Int): Float = 0.10f + 0.78f * (1f - exp(-seconds / 45f))
