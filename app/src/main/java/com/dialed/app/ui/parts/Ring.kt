package com.dialed.app.ui.parts

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.theme.Room
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin

/**
 * Sixty marks round a watch, as on a dial: the sign of Dialed for "it is busy" and "it is done".
 * [gold] of them (0 to 1) are gold. [run] is a light that goes round, 0 to 60, or null. With [burst] from 0 to 1 all of them
 * fly out and are gone.
 */
fun DrawScope.sixty(radius: Float, gold: Float, run: Float? = null, burst: Float = 0f, quiet: Float = 0.22f) {
    if (burst >= 1f) return
    val gone = (1f - burst).pow(1.3f)
    for (i in 0 until 60) {
        val on = (gold * 60 - i).coerceIn(0f, 1f)
        val glow = if (run == null) 0f else (1f - ((run - i + 120f) % 60f) / 18f).coerceAtLeast(0f).pow(1.6f)
        val g = maxOf(on, glow)
        val far = radius * (1f + burst * (0.34f + 0.26f * ((i * 37) % 11) / 10f))
        val big = i % 5 == 0
        val long = (if (big) 4.5f else 2.75f).dp.toPx() * (1f + 0.5f * glow) * (1f + 0.8f * burst)
        val a = i / 60f * 2 * PI
        val s = sin(a).toFloat(); val c = -cos(a).toFloat()
        drawLine(
            lerp(Room.Ink, Room.Gold, g).copy(alpha = (quiet + (1f - quiet) * g) * gone),
            Offset(center.x + (far - long) * s, center.y + (far - long) * c), Offset(center.x + (far + long) * s, center.y + (far + long) * c),
            (if (big) 2.4f else 1.6f).dp.toPx(), StrokeCap.Round,
        )
    }
}

/** The marks of one group: where you are, and which of its faces were on your wrist (gold). [at] can lie between two. */
fun DrawScope.marks(count: Int, at: Float, worn: (Int) -> Boolean) {
    for (i in 0 until count) {
        val on = (1f - kotlin.math.abs(at - i)).coerceIn(0f, 1f)
        val was = worn(i)
        val h = (6 + 10 * on).dp.toPx(); val w = ((if (was) 2.4f else 1.6f) + 0.9f * on).dp.toPx()
        drawLine(
            (if (was) Room.Gold else Room.Ink).copy(alpha = if (was) 0.85f + 0.15f * on else 0.34f + 0.66f * on),
            Offset((i + 0.5f) * size.width / count, (size.height - h) / 2 + w / 2), Offset((i + 0.5f) * size.width / count, (size.height + h) / 2 - w / 2), w, StrokeCap.Round,
        )
    }
}
