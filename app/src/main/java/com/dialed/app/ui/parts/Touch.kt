package com.dialed.app.ui.parts

import android.annotation.SuppressLint
import android.media.AudioAttributes
import android.os.Build
import android.os.SystemClock
import android.os.VibrationAttributes
import android.os.VibrationEffect
import android.os.VibrationEffect.Composition.PRIMITIVE_CLICK
import android.os.VibrationEffect.Composition.PRIMITIVE_LOW_TICK
import android.os.VibrationEffect.Composition.PRIMITIVE_QUICK_RISE
import android.os.VibrationEffect.Composition.PRIMITIVE_TICK
import android.os.Vibrator
import android.os.VibratorManager
import android.view.HapticFeedbackConstants
import android.view.View
import androidx.annotation.RequiresApi
import androidx.compose.foundation.gestures.Orientation
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Stable
import androidx.compose.runtime.remember
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.nestedscroll.NestedScrollConnection
import androidx.compose.ui.input.nestedscroll.NestedScrollSource
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import java.util.concurrent.Executors
import kotlin.math.abs

/** All that the hand can feel, from the smallest to the largest. [long]: so many milliseconds it needs for itself. */
enum class Feel(val long: Int) { GRAIN(50), TICK(45), END(70), STEP(45), SOFT(140), PRESS(50), HOLD(140), BEAT(230), NO(230), LAND(400) }

/** What plays a [Feel]. */
fun interface Motor { fun play(feel: Feel) }

/**
 * What the hand feels. The same moment always feels the same, as with the crown of a good watch, and it is always short.
 * Google's advice: what comes often is very soft, what is rare may be strong. A small one never cuts a larger one short, and
 * ticks that come too fast are left out: a row of clicks must never become a buzz.
 */
@Stable
class Touch(private val motor: Motor, private val now: () -> Long = SystemClock::uptimeMillis) {
    /** The switch on the page More. */
    var on = true
    private var last: Feel? = null
    private var at = 0L

    /** Between two notches of something that scrolls: almost nothing. */
    fun grain() = play(Feel.GRAIN)

    /** One step of something that turns: a face, an hour, a lock. Also the small buttons. */
    fun tick() = play(Feel.TICK)

    /** Something came to rest in its place, or was chosen. */
    fun step() = play(Feel.STEP)

    /** The list is at its end. */
    fun end() = play(Feel.END)

    /** A button went down and did its work; the finger took hold of something. */
    fun press() = play(Feel.PRESS)

    /** The finger stays, and something else happens. */
    fun hold() = play(Feel.HOLD)

    /** A heart: it beats one time, as a heart does. */
    fun beat() = play(Feel.BEAT)

    /** A heart goes away. */
    fun soft() = play(Feel.SOFT)

    /** It is there: a face on the wrist, a watch that is ready, a group that is open. Rare on purpose. */
    fun land() = play(Feel.LAND)

    /** It did not work. */
    fun no() = play(Feel.NO)

    fun play(feel: Feel) {
        if (!on) return
        val t = now()
        val before = last
        if (before != null && t - at < before.long && feel <= before) return
        last = feel
        at = t
        motor.play(feel)
    }
}

/**
 * The motor of this phone. A good one plays short, clean ticks of any strength. Another plays the clicks that its maker made
 * for it. Both go out as "touch", so the phone's own switch for touch feedback decides before ours.
 */
class PhoneMotor(private val view: View) : Motor {
    private val motor: Vibrator? =
        (if (Build.VERSION.SDK_INT >= 31) view.context.getSystemService(VibratorManager::class.java)?.defaultVibrator else view.context.getSystemService(Vibrator::class.java))?.takeIf { it.hasVibrator() }
    private val fine = Build.VERSION.SDK_INT >= 31 && motor?.areAllPrimitivesSupported(PRIMITIVE_LOW_TICK, PRIMITIVE_TICK, PRIMITIVE_CLICK) == true
    // Without fine ticks a row of grains can feel like a buzz. Then only a phone that has a real tick of its own plays them, and fewer.
    private val grains = Build.VERSION.SDK_INT >= 30 && motor?.areEffectsSupported(VibrationEffect.EFFECT_TICK)?.firstOrNull() == Vibrator.VIBRATION_EFFECT_SUPPORT_YES
    private var grainAt = 0L
    private val made = HashMap<Feel, VibrationEffect>()

    override fun play(feel: Feel) {
        val m = motor ?: return
        if (fine && Build.VERSION.SDK_INT >= 31) return send(m, made.getOrPut(feel) { compose(m, feel) })
        if (feel == Feel.GRAIN) {
            val t = SystemClock.uptimeMillis()
            if (!grains || t - grainAt < 120) return
            grainAt = t
        }
        // Not performHapticFeedback for the small ones: on a phone without a "texture tick" Android then plays nothing at all, and says nothing.
        if (Build.VERSION.SDK_INT >= 29) plain(feel)?.let { return send(m, made.getOrPut(feel) { VibrationEffect.createPredefined(it) }) }
        view.performHapticFeedback(
            when (feel) {
                Feel.GRAIN, Feel.TICK, Feel.END, Feel.SOFT -> if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.SEGMENT_FREQUENT_TICK else HapticFeedbackConstants.CLOCK_TICK
                Feel.STEP -> if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.SEGMENT_TICK else HapticFeedbackConstants.CLOCK_TICK
                Feel.PRESS -> HapticFeedbackConstants.CONTEXT_CLICK
                Feel.HOLD -> HapticFeedbackConstants.LONG_PRESS
                Feel.BEAT, Feel.LAND -> if (Build.VERSION.SDK_INT >= 30) HapticFeedbackConstants.CONFIRM else HapticFeedbackConstants.LONG_PRESS
                Feel.NO -> if (Build.VERSION.SDK_INT >= 30) HapticFeedbackConstants.REJECT else HapticFeedbackConstants.LONG_PRESS
            },
        )
    }

    /** The clicks that each maker has made for his own motor. Android plays something like them where one is missing. */
    @RequiresApi(29)
    private fun plain(feel: Feel): Int? = when (feel) {
        Feel.GRAIN, Feel.TICK, Feel.SOFT -> VibrationEffect.EFFECT_TICK
        Feel.STEP, Feel.END, Feel.PRESS -> VibrationEffect.EFFECT_CLICK
        Feel.BEAT -> VibrationEffect.EFFECT_DOUBLE_CLICK
        else -> null
    }

    @RequiresApi(31)
    private fun compose(m: Vibrator, feel: Feel): VibrationEffect = VibrationEffect.startComposition().apply {
        when (feel) {
            Feel.GRAIN -> addPrimitive(PRIMITIVE_LOW_TICK, 0.55f)
            Feel.TICK -> addPrimitive(PRIMITIVE_TICK, 1f)
            Feel.END -> { addPrimitive(PRIMITIVE_CLICK, 0.4f); addPrimitive(PRIMITIVE_LOW_TICK, 0.4f, 50) }
            Feel.STEP -> addPrimitive(PRIMITIVE_CLICK, 0.65f)
            Feel.SOFT -> { addPrimitive(PRIMITIVE_TICK, 0.6f); addPrimitive(PRIMITIVE_LOW_TICK, 0.4f, 80) }
            Feel.PRESS -> addPrimitive(PRIMITIVE_CLICK, 0.8f)
            Feel.HOLD -> { addPrimitive(PRIMITIVE_TICK, 0.5f); addPrimitive(PRIMITIVE_CLICK, 1f, 60) }
            Feel.BEAT -> { addPrimitive(PRIMITIVE_CLICK, 0.65f); addPrimitive(PRIMITIVE_CLICK, 1f, 120) }
            Feel.NO -> { addPrimitive(PRIMITIVE_CLICK, 0.8f); addPrimitive(PRIMITIVE_CLICK, 0.8f, 90) }
            Feel.LAND -> {
                if (m.areAllPrimitivesSupported(PRIMITIVE_QUICK_RISE)) addPrimitive(PRIMITIVE_QUICK_RISE, 0.6f)
                addPrimitive(PRIMITIVE_CLICK, 1f)
                addPrimitive(PRIMITIVE_TICK, 0.6f, 90)
            }
        }
    }.compose()

    /** On a thread of its own: a page that scrolls must not wait for the motor. */
    @SuppressLint("MissingPermission") // VIBRATE is in the manifest
    private fun send(m: Vibrator, effect: VibrationEffect) = LINE.execute {
        runCatching { if (Build.VERSION.SDK_INT >= 33) m.vibrate(effect, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_TOUCH)) else m.vibrate(effect, SOUND) }
    }

    private companion object {
        val LINE = Executors.newSingleThreadExecutor { r -> Thread(r, "hand").apply { isDaemon = true } }
        /** Before Android 13 this is the word for "touch". */
        val SOUND: AudioAttributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
    }
}

/** One hand for the whole app, so that two parts never play over each other. */
val LocalTouch = staticCompositionLocalOf<Touch?> { null }

@Composable
fun rememberTouch(): Touch {
    val view = LocalView.current
    return LocalTouch.current ?: remember(view) { Touch(PhoneMotor(view)) }
}

/**
 * Something that a finger scrolls: it runs over small notches, one each [every], and at its end there is one soft bump.
 * This stands before `verticalScroll`, `horizontalScroll`, or on the list. What the app scrolls by itself stays silent.
 */
@Composable
fun Modifier.clicks(along: Orientation = Orientation.Vertical, every: Dp = 52.dp, feel: Feel = Feel.GRAIN): Modifier {
    val hand = rememberTouch()
    val step = with(LocalDensity.current) { every.toPx() }
    return nestedScroll(remember(hand, along, step, feel) { Notches(hand, along, step, feel) })
}

internal class Notches(private val hand: Touch, private val along: Orientation, private val step: Float, private val feel: Feel) : NestedScrollConnection {
    private var way = 0f
    private var moved = false

    override fun onPostScroll(consumed: Offset, available: Offset, source: NestedScrollSource): Offset {
        val went = if (along == Orientation.Vertical) consumed.y else consumed.x
        val left = if (along == Orientation.Vertical) available.y else available.x
        if (went != 0f) {
            moved = true
            way += went
            if (abs(way) >= step) { way %= step; hand.play(feel) }
        }
        // It wants to go on and cannot: the end. One time only, until it moves again.
        if (abs(left) > 0.5f && moved) { moved = false; way = 0f; hand.end() }
        return Offset.Zero
    }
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
