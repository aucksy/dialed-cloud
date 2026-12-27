package com.dialed.app.ui.setup

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.unit.dp
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LiveFace
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.live.Shelf
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.WatchCase
import com.dialed.app.ui.stage.FaceName
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withTimeoutOrNull
import kotlin.math.PI
import kotlin.math.sin

/** What the watch shows while a person waits: our best faces, the moving ones first. Two that follow each other are never of one group. */
internal val BEST: List<Face> = listOf("swirl", "nightwatch", "canyon", "blacktie", "butterfly", "zip", "horizon", "bubble", "duck", "magnolia", "theatre", "iris", "kaleido", "garden", "medusa", "midnight", "record")
    .map { key -> FaceCatalog.faces.first { it.id == "lucent_$key" } }

/** The first change comes soon, so that people see that it is a show. Then each face has about five seconds. */
internal const val SOON = 2_000L
internal const val REST = 3_900L
internal const val SLIDE = 1_100

/** The faces in the glass of one watch: the one that is there, and for a moment the one that comes. */
@Stable
internal class Reel(first: Face) {
    var here by mutableStateOf(first)
        private set
    var comes by mutableStateOf<Face?>(null)
        private set
    /** From 0 to 1 while [comes] takes the place of [here]. */
    val way = Animatable(0f)
    /** How many came so far: the crown turns one click for each. */
    var turns by mutableIntStateOf(0)
        private set

    private suspend fun change(to: Face, still: Boolean) {
        comes = to
        way.animateTo(1f, tween(SLIDE, easing = if (still) LinearEasing else Motion.Push))
        here = to; comes = null; turns++
        way.snapTo(0f)
    }

    /** Runs as long as the page is there. [on]: the show goes on. [aim]: this face must stand there, and then nothing moves any more. */
    suspend fun run(shelf: Shelf, still: Boolean, on: () -> Boolean, aim: () -> Face?) {
        var at = BEST.indexOfFirst { it.id == here.id }
        var rest = SOON
        while (true) {
            snapshotFlow { on() || aim().let { it != null && it.id != here.id } }.first { it }
            val goal = aim()?.takeIf { it.id != here.id }
            val next = goal ?: BEST[(at + 1) % BEST.size]
            shelf.want(next) // it is open before anyone sees it, so nothing stutters
            // Somebody arrives in the middle of the rest: then this face stays.
            if (goal == null && withTimeoutOrNull(rest) { snapshotFlow { on() }.first { !it } } != null) continue
            val there = withTimeoutOrNull(6_000) { snapshotFlow { shelf[next] != null }.first { it } } != null
            if (goal == null) { at = (at + 1) % BEST.size; rest = REST; if (!on()) continue }
            if (!there && goal == null) continue
            change(next, still)
        }
    }
}

@Composable
internal fun rememberReel(first: Face, on: Boolean, aim: Face?): Reel {
    val shelf = LocalShelf.current
    val still = LocalStill.current
    val go by rememberUpdatedState(on)
    val goal by rememberUpdatedState(aim)
    val reel = remember { Reel(first) }
    LaunchedEffect(reel, shelf, still) { reel.run(shelf, still, { go }, { goal }) }
    return reel
}

/**
 * The watch that shows the [reel]. The case stands still. The next face comes in over the old one from the side, as when a finger
 * pushes it: the old one gives way more slowly and gets dark, a shadow goes before the new one and light runs over the glass.
 */
@Composable
internal fun ReelWatch(reel: Reel, modifier: Modifier, lean: Lean?, asleep: () -> Float) {
    val still = LocalStill.current
    WatchCase(modifier.clearAndSetSemantics { }, lean, wind = { reel.turns + if (still) 0f else reel.way.value }) {
        Box(Modifier.fillMaxSize().clip(CircleShape)) {
            for (f in listOfNotNull(reel.here, reel.comes)) key(f.id) {
                val new = f.id == reel.comes?.id
                LiveFace(
                    f, emptyMap(),
                    Modifier.fillMaxSize().graphicsLayer {
                        val t = reel.way.value
                        if (still) { if (new) alpha = t }
                        else if (new) translationX = (1f - t) * size.width * 1.04f
                        else { translationX = -t * size.width * 0.30f; val k = 1f - 0.07f * t; scaleX = k; scaleY = k }
                    }.drawWithContent {
                        val t = reel.way.value
                        if (!still && new && t > 0f) {
                            // The shadow that it throws on the one below.
                            val r = size.minDimension / 2; val far = r * 1.22f
                            drawCircle(Brush.radialGradient(0.80f to Color.Black.copy(alpha = 0.60f * (1f - t * t)), 1f to Color.Transparent, center = center, radius = far), far)
                        }
                        drawContent()
                        if (!still && !new && t > 0f) drawCircle(Color.Black.copy(alpha = 0.62f * t))
                        if (!still && new && t > 0f) {
                            // Its edge catches the light, and the light goes away when it lies flat.
                            val k = (1f - t).coerceIn(0f, 1f)
                            drawCircle(Brush.horizontalGradient(0f to Color.White.copy(alpha = 0.55f * k), 0.16f to Color.White.copy(alpha = 0.10f * k), 0.45f to Color.Transparent))
                        }
                    },
                    lean, asleep, running = new || reel.comes == null,
                )
            }
            if (!still) Box(Modifier.fillMaxSize().drawWithContent {
                val t = reel.way.value
                if (t <= 0f || t >= 1f) return@drawWithContent
                val x = size.width * (1.5f - 2.1f * t); val half = size.width * 0.30f
                drawRect(Brush.linearGradient(listOf(Color.Transparent, Color.White.copy(alpha = 0.16f * sin(PI.toFloat() * t)), Color.Transparent), Offset(x - half, 0f), Offset(x + half, half)))
            })
        }
    }
}

/** The name of the face, small, in the letters of its own dial. It goes and comes with the face. No voice reads it: it changes all the time. */
@Composable
internal fun ReelName(reel: Reel, modifier: Modifier = Modifier) = Box(modifier.clearAndSetSemantics { }, contentAlignment = Alignment.Center) {
    for (f in listOfNotNull(reel.here, reel.comes)) key(f.id) {
        val new = f.id == reel.comes?.id
        // The outer one fades and is wide, the inner one moves: so no letter is cut on the way.
        Box(Modifier.fillMaxSize().graphicsLayer { val t = reel.way.value; alpha = 0.82f * if (new) ((t - 0.45f) / 0.55f).coerceIn(0f, 1f) else (1f - t * 2.2f).coerceIn(0f, 1f) }, contentAlignment = Alignment.Center) { FaceName(f, Modifier.graphicsLayer {
            val t = reel.way.value
            if (new) translationX = (1f - t) * 26.dp.toPx() else translationX = -t * 26.dp.toPx()
        }, scale = 0.44f) }
    }
}
