package com.dialed.app.ui.live

import android.text.format.DateFormat
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.Find
import com.dialed.player.FaceState
import kotlinx.coroutines.delay

/** True holds everything still: for a phone set to no animations, and for tests. */
val LocalStill = staticCompositionLocalOf { false }

/** What time it is. A test can stop the clock. */
val LocalNow = staticCompositionLocalOf<() -> Long> { { System.currentTimeMillis() } }

/**
 * A real watch face, drawn live from its own file: the hands go, the light follows the phone.
 * [asleep] goes from 0 (awake) to 1 (always-on). [shift] is added to the clock.
 */
@Composable
fun LiveFace(
    face: Face,
    choices: Map<String, String>,
    modifier: Modifier = Modifier,
    lean: Lean? = null,
    asleep: () -> Float = { 0f },
    shift: () -> Long = { 0L },
    running: Boolean = true,
    everyFrames: Int = 1,
) {
    val shelf = LocalShelf.current
    DisposableEffect(shelf, face) { shelf.hold(face); onDispose { shelf.leave(face) } }
    val living = shelf[face]
    val still = LocalStill.current
    val now = LocalNow.current
    val sleep by rememberUpdatedState(asleep)
    val context = LocalContext.current
    val day24 = remember(context) { DateFormat.is24HourFormat(context) }

    val state by rememberUpdatedState { t: Long ->
        val x = (lean?.x ?: 0f) * -WRIST
        val y = (lean?.y ?: 0f) * WRIST
        // Lean counts from the rest position already: all of it is a turn
        FaceState(epochMillis = t + shift(), tiltX = x, tiltY = y, turnX = x, turnY = y, choices = choices, ambient = asleep().coerceIn(0f, 1f), is24h = day24)
    }

    var beat by remember { mutableIntStateOf(0) }
    if (living != null && running && !still) LaunchedEffect(living, everyFrames) {
        // Sixty pictures a second at the most, also on a phone that can show 120: more is only heat.
        val gap = 11_000_000L + (everyFrames - 1) * 16_666_667L
        var last = 0L
        var moved = true
        while (true) {
            val t = now()
            // Fluff blinks for a third of a second and is still for six: between short moves one picture a second is enough. After a move there is one more picture, of its end.
            val moves = sleep() <= 0.99f && living.player.movesSmoothly && living.player.movesNow(state(t))
            val every = moves || moved
            moved = moves
            when {
                sleep() > 0.99f -> { delay(160); if (now() / 60_000 != t / 60_000) beat++ }
                every -> withFrameNanos { if (it - last >= gap || !moves) { last = it; beat++ } }
                else -> { delay((1000 - Math.floorMod(t + shift(), 1000L)).coerceIn(1, 250)); if (Math.floorDiv(now() + shift(), 1000L) != Math.floorDiv(t + shift(), 1000L)) beat++ }
            }
        }
    }

    val shown = remember { Animatable(if (living != null) 1f else 0f) }
    LaunchedEffect(living != null) { if (living != null) shown.animateTo(1f, tween(400)) }

    Box(modifier) {
        if (shown.value < 1f) {
            // Until it lives: a picture of it, in its own colour when the app has one.
            if (Find.picture(face, choices) == null) Image(painterResource(face.previewRes), null, Modifier.fillMaxSize().clip(CircleShape))
            else produceState<ImageBitmap?>(null, face.id, choices) { value = shelf.still(face, context.resources, choices) }.value?.let { Image(it, null, Modifier.fillMaxSize().clip(CircleShape)) }
        }
        if (living != null) Canvas(Modifier.fillMaxSize().graphicsLayer { alpha = shown.value }) {
            beat // drawn again at each beat
            drawIntoCanvas { living.player.draw(it.nativeCanvas, size.minDimension, state(now())) }
        }
    }
}

/** The watch counts about one and a half degrees for each degree of a small turn, and X the other way round (faces/player, tiltAngleX). */
private const val WRIST = 1.5f
