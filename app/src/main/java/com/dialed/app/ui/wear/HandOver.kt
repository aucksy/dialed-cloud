package com.dialed.app.ui.wear

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.togetherWith
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.FastOutLinearInEasing
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.foundation.Canvas
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.comes
import com.dialed.app.ui.parts.marks
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.sixty
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.Knock
import com.dialed.app.catalog.Face
import com.dialed.app.transport.PushStatus
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice

/** What to say and offer for each thing that can happen on the way to the watch. */
private class News(val title: String, val text: String, val steps: List<String> = emptyList(), val main: Pair<String, () -> Unit>? = null, val second: Pair<String, () -> Unit>? = null)

/**
 * The face goes to the wrist. The whole screen is for this one moment. Closing it stops nothing: a transfer that has
 * begun ends on the watch.
 */
@Composable
fun HandOver(
    face: Face, look: Map<String, String>, told: PushStatus, watchName: String?, neverAlone: Boolean, lean: Lean?,
    onRetry: () -> Unit, onSetup: () -> Unit, onClose: () -> Unit, knock: Knock = Knock.NONE, onOpenWatch: () -> Unit = {},
    ever: Set<String> = emptySet(), // the faces that were on the wrist before
    won: String? = null, // just bought: stands above the news, so that a problem with the watch does not look like one with the payment
) {
    BackHandler(onBack = onClose)
    // While the screen fades away the app has already forgotten the push: keep the last news.
    var status by remember { mutableStateOf(told) }
    if (told !is PushStatus.Idle) status = told
    val light by lightOf(face, look)
    val still = LocalStill.current
    val watch = watchName ?: "your watch"
    val going = status is PushStatus.Idle || status is PushStatus.Preparing || status is PushStatus.Sending
    val done = (status as? PushStatus.Done)?.needsActivation == false
    val news = when (val status = status) {
        is PushStatus.Done -> if (!status.needsActivation) News(IN, if (FaceCatalog.readsPulse(face)) "${face.name} is on your wrist. If your watch asks about your heart rate, tap Allow." else "${face.name} is on your wrist. Raise your arm and look.", main = "Done" to onClose)
        else News("One more step", if (neverAlone) "The face is on your watch. You choose there which face shows." else "The face is on your watch. Now choose it there.",
            listOf("Press and hold the face on your watch.", "Swipe to ${face.name}.", "Tap it."), main = "Done" to onClose)
        is PushStatus.NeedsWatchSetup -> News(
            "One tap on your watch",
            when (knock) {
                Knock.OPENED -> "Look at your wrist and tap Set up Dialed. ${face.name} then comes by itself."
                Knock.NO_ANSWER -> "Your watch did not open it. Open Dialed there yourself and tap Set up Dialed. ${face.name} then comes by itself."
                else -> "Open Dialed there and tap Set up Dialed. ${face.name} then comes by itself."
            },
            main = (when (knock) { Knock.KNOCKING -> "Opening it"; Knock.NONE -> "Open Dialed on my watch"; else -> "Open it again" }) to onOpenWatch, second = "Not now" to onClose,
        )
        is PushStatus.NoWatch -> News("No watch in reach", "Turn on Bluetooth and keep your watch near the phone.", main = "Try again" to onRetry, second = "Set up my watch" to onSetup)
        is PushStatus.Unsupported -> News("This watch cannot take it", "Dialed needs a watch with Wear OS 6 or newer. ${watch.replaceFirstChar { it.uppercase() }} has an older version.", main = "OK" to onClose)
        is PushStatus.Error -> News("It did not get there", status.message, main = "Try again" to onRetry, second = "Not now" to onClose)
        is PushStatus.Sending -> News("On its way", "${face.name} flies to $watch. It takes a few seconds.", second = "Close" to onClose)
        else -> News("On its way", "The phone packs ${face.name} in the look you chose.", second = "Close" to onClose)
    }

    // The collection as it was before this face, so that the end can add it.
    val before = remember { ever }
    val hand = rememberTouch()
    val phase = when { done -> Phase.DONE; status is PushStatus.Sending -> Phase.SENDS; going -> Phase.PACKS; status is PushStatus.Done -> Phase.WAITS; else -> Phase.STOPS }

    // It rises to the wrist, and lands with a small bounce.
    val rise = remember { Animatable(if (still) 1f else 0f) }
    LaunchedEffect(Unit) { rise.animateTo(1f, spring(0.72f, 180f)) }
    val pop = remember { Animatable(1f) }
    val gold = remember { Animatable(0f) }  // how many of the sixty marks are gold
    val burst = remember { Animatable(0f) } // the marks fly out
    var stamped by remember { mutableStateOf(false) }
    LaunchedEffect(phase) {
        when (phase) {
            // The marks fill as far as the phone knows it: packed, then sent. On the way they grow slower and slower, and only the watch itself closes the ring.
            Phase.PACKS -> { stamped = false; burst.snapTo(0f); gold.animateTo(0.14f, tween(500, easing = Motion.Out)) }
            Phase.SENDS -> { gold.animateTo(0.30f, tween(500, easing = Motion.Out)); gold.animateTo(0.88f, tween(16_000, easing = CubicBezierEasing(0.1f, 0.5f, 0.4f, 1f))) }
            Phase.WAITS -> { hand.press(); gold.animateTo(1f, tween(500, easing = Motion.Out)) }
            Phase.STOPS -> { if (status !is PushStatus.NeedsWatchSetup) hand.no(); gold.animateTo(0f, tween(420, easing = Motion.Out)) }
            Phase.DONE -> {
                if (still) { gold.snapTo(1f); burst.snapTo(1f); hand.land(); stamped = true; return@LaunchedEffect }
                // Four clicks while the ring closes, then it lands.
                launch { repeat(4) { hand.tick(); delay(85) } }
                gold.animateTo(1f, tween(380, easing = FastOutSlowInEasing))
                hand.land()
                launch { burst.animateTo(1f, tween(1_100, easing = Motion.Out)) }
                launch { pop.animateTo(1.07f, tween(110)); pop.animateTo(1f, Motion.bounce()) }
                delay(620)
                stamped = true
            }
        }
    }
    val flew by remember { derivedStateOf { burst.value > 0f } }
    val closed by animateFloatAsState(if (flew) 1f else 0f, tween(500), label = "closed")
    val run = if (still || !going) null else rememberInfiniteTransition(label = "way").animateFloat(0f, 60f, infiniteRepeatable(tween(1900, easing = LinearEasing), RepeatMode.Restart), label = "run")

    val picture: @Composable (Dp) -> Unit = { side ->
        Box(
            Modifier.size(side).aspectRatio(1f).drawBehind {
                val r = size.minDimension / 2 - 8.dp.toPx()
                if (phase != Phase.STOPS || gold.value > 0f) sixty(r, gold.value, run?.value, burst.value)
                if (closed > 0f) drawCircle(Room.Gold.copy(alpha = closed), r, style = Stroke(2.5.dp.toPx()))
            },
            contentAlignment = Alignment.Center,
        ) {
            LiveWatch(face, look, Modifier.fillMaxSize(0.84f).graphicsLayer {
                val k = (0.86f + 0.14f * rise.value) * pop.value; scaleX = k; scaleY = k
            }, lean)
        }
    }
    val end: @Composable () -> Unit = { if (done) Stamp(face, before, stamped) }

    // Nothing behind this can be touched.
    BoxWithConstraints(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { } }.room(if (LocalWide.current) 0.5f else 0.38f) { light }.safeDrawingPadding()) {
        val h = maxHeight; val w = maxWidth
        if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f), contentAlignment = Alignment.Center) { picture(min(w * 0.44f, h * 0.9f)) }
            Told(news, won, end, Modifier.weight(1f).fillMaxHeight())
        } else Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
            Spacer(Modifier.height(h * if (h < 700.dp) 0.05f else 0.10f)) // near the place where the watch stood before
            picture(min(w * 0.84f, h * 0.46f))
            Told(news, won, end, Modifier.weight(1f))
        }
    }
}

/** What the marks round the watch show. */
private enum class Phase { PACKS, SENDS, DONE, WAITS, STOPS }

/**
 * The face goes into the collection: its mark falls into the row of its group, and the number of worn faces rolls up by one.
 * A face that was worn before is there already, so nothing moves.
 */
@Composable
private fun Stamp(face: Face, before: Set<String>, now: Boolean) {
    val group = FaceCatalog.groupOf(face)
    val known = FaceCatalog.faces.count { it.id in before }
    val fresh = face.id !in before
    val hand = rememberTouch()
    val fall = remember { Animatable(if (now || !fresh) 1f else 0f) }
    LaunchedEffect(now) { if (now && fall.value < 1f) { fall.animateTo(1f, tween(260, easing = FastOutLinearInEasing)); hand.step() } }
    val fell by remember { derivedStateOf { fall.value >= 1f } }
    val there = known + if (fresh && fell) 1 else 0
    val ofGroup = group.faces.count { it.id in before || it.id == face.id }
    Column(Modifier.padding(top = 14.dp).comes(3), Arrangement.spacedBy(8.dp), Alignment.CenterHorizontally) {
        Canvas(Modifier.size((group.faces.size * 14).dp, 18.dp)) {
            val i = group.faces.indexOf(face)
            marks(group.faces.size, -9f) { it != i && group.faces[it].id in before || it == i && (!fresh || fall.value >= 1f) }
            if (fresh && fall.value < 1f && fall.value > 0f) {
                val x = (i + 0.5f) * size.width / group.faces.size
                val k = 1f + 3f * (1f - fall.value)
                drawLine(Room.Gold.copy(alpha = fall.value), Offset(x, center.y - 3.dp.toPx() * k - 40.dp.toPx() * (1f - fall.value)), Offset(x, center.y + 3.dp.toPx() * k - 40.dp.toPx() * (1f - fall.value)), 2.4.dp.toPx() * k, StrokeCap.Round)
            }
        }
        Roll(if (there == 1) "Your first face of ${FaceCatalog.faces.size}" else "You have worn $there of ${FaceCatalog.faces.size}", Voice.Label, Room.Gold)
        if (fresh && ofGroup == group.faces.size) Text("That was the last one of ${group.name}. You have worn them all.", Modifier.widthIn(max = 320.dp), style = Voice.Small, color = Room.Soft, textAlign = TextAlign.Center)
    }
}

/** What Dialed says when a face is on the wrist. Its full stop is gold. */
private const val IN = "Dialed in."
private fun signed(title: String) = buildAnnotatedString {
    if (title != IN) append(title) else { append(title.dropLast(1)); withStyle(SpanStyle(color = Room.Gold)) { append('.') } }
}

@Composable
private fun Told(news: News, won: String?, end: @Composable () -> Unit, modifier: Modifier) {
    Column(modifier.fillMaxWidth().padding(horizontal = 24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(
            Modifier.weight(1f).clicks().verticalScroll(rememberScrollState()).padding(vertical = 20.dp).semantics { liveRegion = LiveRegionMode.Polite },
            Arrangement.spacedBy(10.dp, if (LocalWide.current) Alignment.CenterVertically else Alignment.Top), Alignment.CenterHorizontally,
        ) {
            if (won != null) Text(won, style = Voice.Button, color = Room.Ink, textAlign = TextAlign.Center)
            AnimatedContent(Triple(news.title, news.text, news.steps), Modifier.fillMaxWidth(), transitionSpec = {
                (fadeIn(tween(260, 60)) + scaleIn(Motion.bounce(), 0.90f)) togetherWith fadeOut(tween(120)) using SizeTransform(clip = false)
            }, contentKey = { it.first }, label = "news") { (title, text, steps) ->
                Column(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterHorizontally) {
                    Text(signed(title), Modifier.semantics { heading() }, style = Voice.Head, color = Room.Ink, textAlign = TextAlign.Center)
                    Text(text, Modifier.widthIn(max = 340.dp), style = Voice.Say, color = Room.Soft)
                    if (steps.isNotEmpty()) Steps(steps, Modifier.padding(top = 8.dp))
                }
            }
            end()
        }
        news.main?.let { (t, f) -> BigButton(t, f) }
        news.second?.let { (t, f) -> BigButton(t, f, Modifier.padding(top = 4.dp), if (news.main == null) Tone.QUIET else Tone.BARE) }
        Spacer(Modifier.height(16.dp))
    }
}

/** Things to do, in their order. */
@Composable
fun Steps(steps: List<String>, modifier: Modifier = Modifier) {
    Column(modifier.widthIn(max = 340.dp), Arrangement.spacedBy(12.dp)) {
        steps.forEachIndexed { i, s ->
            Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                Text("${i + 1}", style = Voice.Body, color = Room.Faint)
                Text(s, style = Voice.Body, color = Room.Ink)
            }
        }
    }
}
