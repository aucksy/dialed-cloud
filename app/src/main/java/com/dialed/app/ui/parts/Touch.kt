package com.dialed.app.ui.parts

import android.os.Build
import android.os.SystemClock
import android.view.HapticFeedbackConstants
import android.view.View
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Stable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalView

/**
 * What the hand feels. The same moment always feels the same, as with the crown of a good watch, and it is always short.
 * It goes through the view, so the phone's own switch for touch feedback decides, and no permission is needed.
 */
@Stable
class Touch(private val view: View) {
    private var last = 0L

    /** One step of something that turns. Steps that come too fast are left out: a row of clicks must never become a buzz. */
    fun tick() {
        val now = SystemClock.uptimeMillis()
        if (now - last < 45) return
        last = now
        play(if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.SEGMENT_FREQUENT_TICK else HapticFeedbackConstants.CLOCK_TICK)
    }

    /** One thing was chosen. */
    fun step() = play(if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.SEGMENT_TICK else HapticFeedbackConstants.CLOCK_TICK)

    /** A button went down and did its work; the finger took hold of something. */
    fun press() = play(HapticFeedbackConstants.CONTEXT_CLICK)

    /** The finger stays, and something else happens. */
    fun hold() = play(HapticFeedbackConstants.LONG_PRESS)

    /** It is there: a face on the wrist, a watch that is ready, a group that is open. Rare on purpose. */
    fun land() = play(HapticFeedbackConstants.CONFIRM)

    /** It did not work. */
    fun no() = play(HapticFeedbackConstants.REJECT)

    private fun play(what: Int) { view.performHapticFeedback(what) }
}

@Composable
fun rememberTouch(): Touch {
    val view = LocalView.current
    return remember(view) { Touch(view) }
}

/**
 * A very quick swipe on a slow, busy phone can come as "down here, up there" with nothing between. That is no tap, so nothing
 * under this may open. (Seen on Android 8: a push on the wall opened a watch.)
 */
fun Modifier.onlyRealTaps() = pointerInput(Unit) {
    awaitEachGesture {
        val down = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
        var moved = false
        while (true) {
            val now = awaitPointerEvent(PointerEventPass.Initial).changes.firstOrNull { it.id == down.id } ?: break
            val far = (now.position - down.position).getDistance()
            if (!now.pressed) { if (!moved && far > 2 * viewConfiguration.touchSlop) now.consume(); break }
            if (far > viewConfiguration.touchSlop) moved = true
        }
    }
}
