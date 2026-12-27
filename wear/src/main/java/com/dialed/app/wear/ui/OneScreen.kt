package com.dialed.app.wear.ui

import android.content.Context
import android.graphics.Bitmap
import android.provider.Settings
import android.text.format.DateFormat
import android.util.Log
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.BoxWithConstraintsScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Outline
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.unit.times
import androidx.wear.compose.material3.Text
import com.dialed.player.FacePlayer
import com.dialed.player.FaceSource
import com.dialed.player.FaceState
import com.dialed.player.apkFaceSource
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import java.io.File
import java.util.Calendar
import kotlin.math.atan2
import kotlin.math.sqrt

/** For tests: no movement, a stopped clock, faces from a folder. */
class Stage(val still: Boolean = false, val now: () -> Long = System::currentTimeMillis, val work: CoroutineDispatcher = Dispatchers.Default, val open: (Context, File) -> FaceSource = ::apkFaceSource,
    /** Hears where everything lies, in dots. */ val seen: (Plan) -> Unit = {})
val LocalStage = staticCompositionLocalOf { Stage() }

/** Where the parts of the page lie: the middle [y] and the radius [r] of the face, the top of the [words], and the [ring]: the radius of its inner side. All in dots. */
data class Plan(val y: Float, val r: Float, val words: Float, val ring: Float, val lit: Boolean)

/** Clear air between the face and the light at the edge, as a part of the height. */
const val AIR = 0.055f

/** The ring: how wide it is, and how far it lies from the edge of the glass. */
private val RING = 5.dp
private val EDGE = 2.dp

/** A face that is ready to be drawn. */
@Stable
private class Drawn(val player: FacePlayer)

@Composable
private fun rememberDrawn(file: File?): Drawn? {
    val stage = LocalStage.current
    val context = LocalContext.current
    var drawn by remember { mutableStateOf<Drawn?>(null) }
    LaunchedEffect(file) {
        // The face that is leaving stays until the next one is ready.
        drawn = if (file == null) null else try {
            withContext(stage.work) {
                val player = FacePlayer(stage.open(context, file)).also { it.blackCorners = false }
                // The first drawing reads all pictures: do it here, not in a frame.
                val b = Bitmap.createBitmap(480, 480, Bitmap.Config.ARGB_8888)
                player.draw(android.graphics.Canvas(b), 480f, FaceState(epochMillis = TEN_PAST_TEN))
                Drawn(player)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w("OneScreen", "cannot draw ${file.name}", e)
            null
        }
    }
    return drawn
}

/**
 * The face hangs in the top of the round glass, in gold light. When it is on the wrist, a gold ring closes round the
 * watch and it says "Dialed in."; then the face comes down and fills the watch, the app goes, and behind it is the real
 * face, at the same second.
 */
@Composable
fun OneScreen(show: Show, onAct: (Act) -> Unit) {
    val stage = LocalStage.current
    val context = LocalContext.current
    val haptic = LocalHapticFeedback.current
    val still = stage.still || remember { Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f }
    val day24 = remember { DateFormat.is24HourFormat(context) }

    val ready = rememberDrawn(show.face)
    var drawn by remember { mutableStateOf<Drawn?>(null) } // also while it goes away
    val hung = remember { Animatable(0f) }  // 0: above the glass, 1: in it
    val full = remember { Animatable(0f) }  // 1: the face is the whole watch
    val closed = remember { Animatable(0f) } // 1: the gold ring is closed
    LaunchedEffect(ready) {
        if (ready != null) drawn = ready
        val to = if (ready != null) 1f else 0f
        if (still) hung.snapTo(to) else if (to != hung.value) hung.animateTo(to, spring(if (ready != null) 0.78f else 1f, if (ready != null) 110f else 260f))
        if (ready == null) drawn = null
    }
    LaunchedEffect(show.full, ready == null) {
        when {
            !show.full -> { closed.snapTo(0f); if (still) full.snapTo(0f) else full.animateTo(0f, spring(0.9f, 200f)) }
            ready != null -> {
                haptic.performHapticFeedback(HapticFeedbackType.Confirm)
                if (still) closed.snapTo(1f) else closed.animateTo(1f, tween(700, easing = FastOutSlowInEasing))
                delay(1_000) // time to read it
                if (still) full.snapTo(1f) else full.animateTo(1f, spring(0.86f, 60f))
                delay(900)
                onAct(Act.LEAVE)
            }
            else -> { delay(if (show.face == null) 1_800 else 5_000); onAct(Act.LEAVE) } // it cannot be drawn: the words must do
        }
    }
    LaunchedEffect(show.ring) { if (show.ring == Ring.BROKEN) haptic.performHapticFeedback(HapticFeedbackType.Reject) }

    val view = LocalView.current
    val awake = show.ring == Ring.TURNS || show.ring == Ring.FILLS || show.full
    DisposableEffect(awake) { view.keepScreenOn = awake; onDispose { view.keepScreenOn = false } }

    // The words go out, change, and come back.
    var words by remember { mutableStateOf(show) }
    val ink = remember { Animatable(1f) }
    LaunchedEffect(show) {
        val same = words.title == show.title && words.text == show.text && words.button == show.button
        if (!same && !still) ink.animateTo(0f, tween(130))
        words = show
        if (!same && !still) ink.animateTo(1f, tween(260))
    }

    // A small clock for the picture: 30 pictures a second are enough here.
    var beat by remember { mutableIntStateOf(0) }
    val moves = drawn != null || show.ring == Ring.TURNS || show.ring == Ring.FILLS
    if (moves && !still) LaunchedEffect(Unit) { var n = 0; while (true) withFrameNanos { if (++n % 2 == 0) beat++ } }

    BoxWithConstraints(
        Modifier.fillMaxSize().background(Room.Black),
        contentAlignment = Alignment.BottomCenter,
    ) {
        val h = maxHeight
        val bare = words.face == null || (words.full && ready == null) // only words: they take the middle of the free glass
        val foot = h * 0.225f * LocalDensity.current.fontScale.coerceIn(1f, 1.15f)
        val lit = words.full || words.ring != Ring.NONE // light runs round the edge: the words stay inside it
        val low = when { words.button != null -> foot + 8.dp; bare -> 0.dp; lit -> h * 0.17f; else -> h * 0.20f }
        // Few words may lie lower than many: in a round glass a short last line fits nearer to the edge. So the block stands in the middle, and not at the top.
        var last by remember { mutableFloatStateOf(0f) } // how wide the last line is
        val inside = if (bare) null else chord(h, low, if (lit) 13.dp else if (words.button != null) 7.dp else 5.dp) // the free glass at the last line
        // The title stands higher, where the glass is wider: "One moment" stays on one line, also in large letters.
        val above = if (inside == null) null else chord(h, minOf(low + with(LocalDensity.current) { Voice.Text.lineHeight.toDp() }, h / 2), if (lit) 13.dp else 7.dp)
        val high = if (bare) h * (if (words.button != null) 0.12f else 0.06f) else 8.dp

        var tall by remember { mutableFloatStateOf(0f) }
        val space = remember { Animatable(0f) }
        LaunchedEffect(tall) { if (still || space.value == 0f) space.snapTo(tall) else space.animateTo(tall, spring(1f, 300f)) }
        val brim by animateFloatAsState(if (show.full || show.ring != Ring.NONE) (RING + EDGE).value else 0f, tween(if (still) 0 else 400), label = "brim")
        val sunk = if (bare || words.button != null || last == 0f) low else with(LocalDensity.current) { lowest(h.toPx(), last, (if (lit) RING + EDGE + 3.dp else 5.dp).toPx(), h.toPx() * 0.095f, low.toPx()).toDp() }
        val ring by animateFloatAsState(if (show.ring == Ring.NONE || show.full) 0f else 1f, tween(if (still) 0 else 400), label = "ring")

        Canvas(Modifier.fillMaxSize().semantics { if (show.face != null) contentDescription = "Your watch face" }) {
            beat
            val t = stage.now()
            val d = drawn
            if (d != null && space.value > 0f) {
                // The face takes the room that the words leave, so the two never touch.
                val bottom = size.height - sunk.toPx() - space.value - 8.dp.toPx()
                val top = size.height * AIR + brim.dp.toPx()
                val r0 = ((bottom - top) / 2).coerceIn(0f, size.height * 0.29f)
                val y0 = (top + bottom) / 2 - (1 - hung.value) * (bottom + r0)
                val r = lerp(r0, size.height / 2, full.value)
                val y = lerp(y0, size.height / 2, full.value)
                stage.seen(Plan(y0, r0, size.height - sunk.toPx() - tall, size.height / 2 - (RING + EDGE).toPx(), lit))
                if (r0 > 14.dp.toPx()) hang(d, Offset(size.width / 2, y), r, FaceState(epochMillis = t, is24h = day24))
            }
            if (ring > 0f) edge(show.ring, ring, if (still) 0.6f else (t % 1_600) / 1_600f)
            if (closed.value > 0f && full.value < 1f) close(closed.value, 1f - full.value.coerceIn(0f, 1f))
        }

        val shown = { ink.value * (1f - 4 * full.value).coerceIn(0f, 1f) }
        Column(
            Modifier.semantics { liveRegion = LiveRegionMode.Polite }.graphicsLayer { alpha = shown() }
                .padding(bottom = if (bare && words.button == null) high else sunk)
                .onSizeChanged { tall = it.height.toFloat() }
                .then(if (above != null) Modifier.width(above) else Modifier.fillMaxWidth(if (bare) 0.84f else 0.88f))
                .then(if (bare) Modifier.height(h - high - if (words.button == null) high else low) else Modifier.heightIn(max = h - low - high))
                .verticalScroll(rememberScrollState()),
            horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(if (bare) 4.dp else 1.dp, Alignment.CenterVertically),
        ) {
            Text(signed(words.title), style = if (!bare) Voice.Title else if (words.button == null) Voice.Head else if (h < 210.dp) Voice.Title else Voice.News, color = Room.Ink)
            if (words.text.isNotEmpty()) Text(words.text, if (inside != null) Modifier.width(inside) else Modifier, onTextLayout = { t -> (t.lineCount - 1).let { last = t.getLineRight(it) - t.getLineLeft(it) } }, style = Voice.Text, color = if (words.ring == Ring.BROKEN) Room.Warn else if (words.gold) Room.Gold else Room.Soft)
        }

        val act = words.act
        val label = words.button
        if (label != null && act != null) FootButton(label, foot, { if (words == show) onAct(act) }, Modifier.graphicsLayer { alpha = shown() })
    }
}

/** The lit bottom of the round glass. It follows the edge of the watch, so it is as wide as a button here can be. */
@Composable
private fun BoxWithConstraintsScope.FootButton(label: String, tall: Dp, onClick: () -> Unit, modifier: Modifier) {
    val source = remember { MutableInteractionSource() }
    val pressed by source.collectIsPressedAsState()
    val press by animateFloatAsState(if (pressed) 1f else 0f, tween(if (pressed) 60 else 220), label = "press")
    val grow = LocalDensity.current.fontScale
    Box(
        modifier.fillMaxWidth().height(tall)
            .graphicsLayer { val k = 1f - 0.035f * press; scaleX = k; scaleY = k; transformOrigin = TransformOrigin(0.5f, 1f) }
            .clip(remember(maxHeight) { Foot(maxHeight) })
            .drawBehind { drawRect(Brush.verticalGradient(listOf(Color(0xFFF0DCA6), Room.Gold, Color(0xFFBF9F5B)))); drawRect(Room.Black.copy(alpha = 0.18f * press)) }
            .clickable(source, null, role = Role.Button, onClick = onClick),
        contentAlignment = Alignment.TopCenter,
    ) {
        // The text sits high, where the glass is still wide. It is large already, so it grows only a little.
        val size = Voice.Button.fontSize * (grow.coerceAtMost(1.15f) / grow)
        BasicText(
            label, Modifier.padding(top = tall * 0.20f).fillMaxWidth(0.53f), style = Voice.Button.copy(color = Room.OnGold), maxLines = 1,
            autoSize = TextAutoSize.StepBased(minFontSize = size * 0.7f, maxFontSize = size, stepSize = 0.25.sp),
        )
    }
}

/** The part of a round glass of height [glass] that lies below a straight line, with soft corners. */
private class Foot(private val glass: Dp) : Shape {
    override fun createOutline(size: Size, layoutDirection: LayoutDirection, density: Density): Outline = with(density) {
        val whole = glass.toPx() / 2
        val r = whole - 3.dp.toPx()
        val c = Offset(size.width / 2, size.height - whole)
        val f = 13.dp.toPx() // the corner: a small circle that touches the line and the edge
        val dy = f - c.y
        val dx = sqrt((r - f) * (r - f) - dy * dy)
        val turn = Math.toDegrees(atan2(dy, dx).toDouble()).toFloat()
        Outline.Generic(Path().apply {
            moveTo(c.x - dx, 0f)
            lineTo(c.x + dx, 0f)
            arcTo(Rect(Offset(c.x + dx, f), f), -90f, 90f + turn, false)
            arcTo(Rect(c, r), turn, 180f - 2 * turn, false)
            arcTo(Rect(Offset(c.x - dx, f), f), 180f - turn, 90f + turn, false)
            close()
        })
    }
}

/** The title. "Dialed in." ends in gold. */
private fun signed(title: String) = buildAnnotatedString {
    if (title != IN) append(title) else { append(title.dropLast(1)); withStyle(SpanStyle(color = Room.Gold)) { append('.') } }
}

/** The face at [at], with gold light on the black glass behind it. */
private fun DrawScope.hang(drawn: Drawn, at: Offset, r: Float, state: FaceState) {
    val far = r * 1.95f
    drawCircle(Brush.radialGradient(0.45f to Room.Gold.copy(alpha = 0.40f), 0.70f to Room.Gold.copy(alpha = 0.13f), 1f to Color.Transparent, center = at, radius = far), far, at)
    translate(at.x - r, at.y - r) { drawIntoCanvas { drawn.player.draw(it.nativeCanvas, r * 2, state) } }
}

/** The edge of the watch, where the light runs. */
private fun DrawScope.rim(w: Float): Pair<Offset, Size> {
    val box = Size(size.width - w - 2 * EDGE.toPx(), size.height - w - 2 * EDGE.toPx())
    return Offset((size.width - box.width) / 2, (size.height - box.height) / 2) to box
}

/** On its way: a gold comet. Going in: twelve gold marks that light up one after the other. Broken: a piece that stands still. */
private fun DrawScope.edge(ring: Ring, alpha: Float, turn: Float) {
    val w = RING.toPx()
    val (at, box) = rim(w)
    if (ring == Ring.FILLS) {
        for (i in 0 until 12) {
            val on = (turn * 14 - i).coerceIn(0f, 1f) * ((1f - turn) * 7).coerceIn(0f, 1f) // all go out together, and it starts again
            drawArc(Room.Gold.copy(alpha = (0.16f + 0.84f * on) * alpha), i * 30f - 86f, 22f, false, at, box, style = Stroke(w, cap = StrokeCap.Round))
        }
        return
    }
    drawArc(Room.Gold.copy(alpha = 0.16f * alpha), 0f, 360f, false, at, box, style = Stroke(w))
    if (ring == Ring.BROKEN) {
        drawArc(Room.Warn.copy(alpha = alpha), -90f, 42f, false, at, box, style = Stroke(w, cap = StrokeCap.Round))
    } else rotate(turn * 360f) {
        val gold = Room.Gold.copy(alpha = alpha)
        drawArc(Brush.sweepGradient(0f to Color.Transparent, 0.42f to gold, 0.43f to gold, 0.44f to Color.Transparent), 4f, 149f, false, at, box, style = Stroke(w, cap = StrokeCap.Round))
    }
}

/** It is on: the gold ring closes from the top, with a bright head. */
private fun DrawScope.close(k: Float, alpha: Float) {
    val w = RING.toPx()
    val (at, box) = rim(w)
    drawArc(Room.Gold.copy(alpha = alpha), -90f, 360f * k, false, at, box, style = Stroke(w, cap = StrokeCap.Round))
    val head = (1f - k) * 4 // it cools down when the ring is closed
    drawArc(Color(0xFFFFF3D2).copy(alpha = alpha * head.coerceIn(0f, 1f)), -90f + 360f * k - 26f, 26f, false, at, box, style = Stroke(w, cap = StrokeCap.Round))
}

/** How wide the glass is, [up] from its bottom, without [free] at each side. */
private fun chord(glass: Dp, up: Dp, free: Dp): Dp = (2 * sqrt(up.value * (glass.value - up.value))).dp - free * 2

/** How far from the bottom of a round glass a last line of this [width] can stand, and be [rim] away from the edge: between [least] and [most]. */
internal fun lowest(glass: Float, width: Float, rim: Float, least: Float, most: Float): Float {
    val r = glass / 2 - rim
    if (width / 2 >= r) return most
    return (glass / 2 - sqrt(r * r - width * width / 4)).coerceIn(minOf(least, most), most)
}

private fun lerp(a: Float, b: Float, k: Float) = a + (b - a) * k

private val TEN_PAST_TEN: Long = Calendar.getInstance().apply { set(Calendar.HOUR_OF_DAY, 10); set(Calendar.MINUTE, 9) }.timeInMillis
