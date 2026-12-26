package com.dialed.app.ui.studio

import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.drag
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.setProgress
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.theme.Room
import kotlin.math.PI
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sin

const val DAY = 24 * 60

/** One small notch of the ring, in minutes. */
private const val PART = 20

/**
 * The day as a ring round the watch: noon at the top, midnight at the foot, the sun on its way from left to right.
 * Drag it and the face lives through the day. [minute] is the minute of the day, 0 to 1439.
 */
@Composable
fun DayRim(minute: () -> Int, onMinute: (Int) -> Unit, words: String, modifier: Modifier = Modifier, watch: @Composable BoxScope.() -> Unit) {
    val hand = rememberTouch()
    val move by rememberUpdatedState(onMinute)
    Box(
        modifier.aspectRatio(1f)
            .pointerInput(Unit) {
                val c = Offset(size.width / 2f, size.height / 2f)
                val inner = size.width / 2f - EDGE.toPx() * 1.35f
                fun at(p: Offset): Int {
                    val a = atan2(p.x - c.x, c.y - p.y) / (2 * PI) // turns from noon, clockwise
                    return (((a * DAY).roundToInt() + DAY / 2) % DAY + DAY) % DAY
                }
                awaitEachGesture {
                    val down = awaitFirstDown()
                    if (hypot(down.position.x - c.x, down.position.y - c.y) < inner) return@awaitEachGesture // the watch itself
                    down.consume()
                    var was = at(down.position)
                    move(at(down.position))
                    hand.press()
                    drag(down.id) {
                        it.consume()
                        val m = at(it.position)
                        // Small notches, a tick at each hour, and a click where the ring has its long marks.
                        if (m / PART != was / PART) {
                            if (m / 360 != was / 360) hand.step() else if (m / 60 != was / 60) hand.tick() else hand.grain()
                            was = m
                        }
                        move(m)
                    }
                }
            }
            .semantics {
                contentDescription = "Time of day"
                stateDescription = words
                progressBarRangeInfo = ProgressBarRangeInfo(minute().toFloat(), 0f..(DAY - 1f), 23)
                setProgress { move(it.roundToInt().coerceIn(0, DAY - 1)); true }
            }
            .drawBehind { rim(minute()) },
        contentAlignment = Alignment.Center,
    ) { Box(Modifier.fillMaxSize().padding(EDGE), content = watch) }
}

private val EDGE = 30.dp

private fun DrawScope.rim(minute: Int) {
    val r = size.minDimension / 2 - 13.dp.toPx()
    fun at(m: Float, d: Float = r) = ((m - DAY / 2) / DAY * 2 * PI).let { Offset(center.x + d * sin(it).toFloat(), center.y - d * cos(it).toFloat()) }
    // Day in light, night in shadow.
    drawArc(Room.Ink.copy(alpha = 0.20f), 0f, 360f, false, center - Offset(r, r), Size(2 * r, 2 * r), style = Stroke(1.5.dp.toPx()))
    drawArc(Room.Ink.copy(alpha = 0.50f), 180f, 180f, false, center - Offset(r, r), Size(2 * r, 2 * r), style = Stroke(1.5.dp.toPx(), cap = StrokeCap.Round))
    for (h in 0 until 24) {
        val big = h % 6 == 0
        val m = h * 60f
        val day = h in 6..18
        drawLine(Room.Ink.copy(alpha = if (big) 0.85f else if (day) 0.5f else 0.26f), at(m, r + (if (big) 5.5f else 3.5f).dp.toPx()), at(m, r - (if (big) 5.5f else 3.5f).dp.toPx()), (if (big) 1.8f else 1.2f).dp.toPx(), StrokeCap.Round)
    }
    val p = at(minute.toFloat())
    val sun = minute in 6 * 60 until 18 * 60
    drawCircle(Room.Black, 14.dp.toPx(), p)
    if (sun) {
        drawCircle(Brush.radialGradient(0f to SUN.copy(alpha = 0.55f), 1f to Color.Transparent, center = p, radius = 24.dp.toPx()), 24.dp.toPx(), p)
        drawCircle(SUN, 9.5.dp.toPx(), p)
    } else {
        drawCircle(MOON, 9.5.dp.toPx(), p)
        drawCircle(Room.Black, 8.dp.toPx(), p + Offset(4.6.dp.toPx(), -3.dp.toPx()))
    }
}

private val SUN = Color(0xFFFFE3A6)
private val MOON = Color(0xFFE3E8F4)
