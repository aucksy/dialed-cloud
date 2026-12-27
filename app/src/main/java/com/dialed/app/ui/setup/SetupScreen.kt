package com.dialed.app.ui.setup

import android.content.Context
import android.content.Intent
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import com.dialed.app.Knock
import com.dialed.app.catalog.Face
import com.dialed.app.transport.WatchSetup
import com.dialed.app.transport.WatchSetupState
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.parts.sixty
import com.dialed.app.ui.parts.softEnds
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import com.dialed.app.ui.wear.Steps
import kotlin.math.roundToInt
import kotlin.math.sqrt
import kotlinx.coroutines.delay

/** The first thing a person sees: one watch, and an invitation that proves the point in a second. */
@Composable
fun WelcomeScreen(face: Face, lean: Lean?, onGo: () -> Unit) = Scene(
    remember(face) { Reel(face) }, lean, asleep = { 0f }, breathing = false, back = null,
    say = Say("Tilt your phone", "The light on the dial moves with you. On your wrist it does the same."),
    main = "Get started" to onGo,
)

/** The way from nothing to a face on the wrist. */
private const val STEPS = 4

/** After this many seconds the page says what may be wrong. */
private const val LONG = 90

/** What the page says at one moment. When the title changes, all of it goes and the next one comes. */
private data class Say(
    val title: String, val text: String, val steps: List<String> = emptyList(),
    val stops: List<Stop> = emptyList(), val done: Int = 0,
)

/**
 * One screen for the whole setup. With [guide] it is the way in for a new person: it ends with their first face, one of [choice].
 * It reads what the watch says and always shows the one next thing to do, so there are no pages to walk through. The watch in the picture sleeps until there is something to wait for: then it shows our best faces, one after the other.
 * [since] is when the watch opened what we asked for: from then on the page shows that we wait, and for what.
 */
@Composable
fun SetupScreen(
    face: Face, setup: WatchSetup, declined: Boolean, lean: Lean?,
    onRefresh: () -> Unit, onDone: () -> Unit, onBack: () -> Unit, knock: Knock = Knock.NONE, onInstall: () -> Unit = {}, onOpenWatch: () -> Unit = {},
    next: Face? = null, onNext: (Face) -> Unit = {}, guide: Boolean = false, choice: List<Face> = emptyList(), since: Long? = null,
) {
    // Only while the page is on a lit screen: it costs the battery of the watch too.
    val owner = LocalLifecycleOwner.current
    LaunchedEffect(owner) { owner.repeatOnLifecycle(Lifecycle.State.STARTED) { while (true) { onRefresh(); delay(3_000) } } }
    val context = LocalContext.current
    val partner = remember(context) { partnerApp(context) }
    val hand = rememberTouch()
    val ready = setup.state == WatchSetupState.READY
    val name = setup.watchName ?: "your watch"
    val big = name.replaceFirstChar { it.uppercase() }

    // A step that is done says so for a moment, before the next one asks for something.
    // Only after a real wait: just after the start the phone may not know yet that Dialed is there.
    var before by remember { mutableStateOf(setup.state) }
    var tried by remember { mutableStateOf(false) }
    LaunchedEffect(knock) { if (knock != Knock.NONE && setup.state == WatchSetupState.WATCH_APP_MISSING) tried = true }
    var proud by remember { mutableStateOf(false) }
    var greets by remember { mutableStateOf(false) }
    val arrived = tried && before == WatchSetupState.WATCH_APP_MISSING && setup.state != before && setup.state != WatchSetupState.NO_WATCH && setup.state != WatchSetupState.UNSUPPORTED
    LaunchedEffect(setup.state) {
        if (arrived) { proud = true; tried = false }
        if (before == WatchSetupState.OPEN_ON_WATCH && ready) { hand.land(); greets = guide && next == null && choice.isNotEmpty() }
        before = setup.state
    }
    // The watch said yes: the ring closes, and only then the page with the faces comes.
    LaunchedEffect(greets) { if (greets) { delay(1_700); greets = false } }
    val greet = greets || (before == WatchSetupState.OPEN_ON_WATCH && ready && guide && next == null && choice.isNotEmpty())
    LaunchedEffect(proud) { if (proud) { hand.land(); delay(1_900); proud = false } }
    val cheer = proud || arrived
    val missing = setup.state == WatchSetupState.WATCH_APP_MISSING || cheer

    val wait by rememberWait(since)
    val long by remember { derivedStateOf { wait >= LONG } }
    val asked = knock == Knock.KNOCKING || knock == Knock.OPENED
    val waiting = asked && (missing || setup.state == WatchSetupState.OPEN_ON_WATCH)
    // The phone stays awake while they look at the watch: a dark phone looks as if it had given up.
    val view = LocalView.current
    val tired by remember { derivedStateOf { wait >= 600 } }
    if (waiting && !tired) DisposableEffect(view) { view.keepScreenOn = true; onDispose { view.keepScreenOn = false } }

    // The show: from the first moment that they wait for the watch, until it is there.
    var began by remember { mutableStateOf(false) }
    if (waiting) SideEffect { began = true }
    val show = !cheer && (waiting || setup.state == WatchSetupState.OPEN_ON_WATCH || (began && setup.state == WatchSetupState.CHECKING))
    val reel = rememberReel(face, show, if (ready && !cheer) next else null)
    val wake by animateFloatAsState(if (ready || show || cheer) 0f else 1f, tween(900), label = "wake")

    val picks = ready && guide && next == null && !cheer && choice.isNotEmpty()

    var main: Pair<String, () -> Unit>? = null
    var busy = false // the page is already on its way: the button is only a second try
    val say = when {
        missing -> {
            main = if (cheer) null else when (knock) { Knock.KNOCKING -> "Opening it"; Knock.NONE -> "Get it on my watch"; else -> "Open it again" } to onInstall
            busy = asked
            when {
                asked || cheer -> Say(
                    if (cheer) "Dialed is on your watch" else "Look at your watch",
                    when {
                        cheer -> "That was the longest part."
                        knock == Knock.KNOCKING -> "Asking $name to open its Play Store."
                        long -> "Still waiting. Wake the watch and look: is there an Install button, or a question?"
                        else -> "Stay on this page. It goes on by itself."
                    },
                    stops = listOf(
                        Stop(if (knock == Knock.KNOCKING && !cheer) "Open the Play Store on $name" else "The Play Store is open on $name"),
                        Stop("Tap Install on the watch", "Then the watch loads Dialed. That can take a few minutes."),
                        Stop("Dialed is on the watch"),
                    ),
                    done = if (cheer) 3 else if (knock == Knock.KNOCKING) 0 else 1,
                )
                knock == Knock.NO_ANSWER -> Say(
                    "Add Dialed to your watch", "Your watch did not open the Play Store. You can also do it by hand.",
                    listOf("Open the Play Store on your watch.", "Look for Dialed and tap Install.", "Come back here. This page sees it by itself."),
                )
                else -> Say("Add Dialed to your watch", "A small app on $name receives the faces. One tap here opens it in the watch's Play Store.")
            }
        }
        setup.state == WatchSetupState.CHECKING -> Say("Looking for your watch", "This takes a moment.")
        setup.state == WatchSetupState.NO_WATCH -> {
            if (partner != null) main = "Open the watch app" to { runCatching { context.startActivity(partner) } }
            Say("No watch in reach", "Turn on Bluetooth and keep your watch near the phone. A new watch must first be paired in its own app.")
        }
        setup.state == WatchSetupState.OPEN_ON_WATCH -> {
            main = when (knock) { Knock.KNOCKING -> "Opening it"; Knock.NONE -> "Open Dialed on my watch"; else -> "Open it again" } to onOpenWatch
            busy = asked
            if (asked) Say(
                "Now look at your wrist", if (long) "Still waiting. Wake the watch: it asks you something." else "You do this one time. This page goes on by itself.",
                stops = listOf(
                    Stop(if (knock == Knock.KNOCKING) "Open Dialed on $name" else "Dialed is open on $name"),
                    Stop("Tap Set up Dialed", "Then tap Allow each time it asks."),
                    Stop("Your watch is ready"),
                ),
                done = if (knock == Knock.KNOCKING) 0 else 1,
            ) else Say("Now look at your wrist", "Dialed on $name asks for a yes. You do this one time.", listOf("Open Dialed on the watch.", "Tap Set up Dialed.", "Tap Allow each time it asks."))
        }
        ready -> {
            main = if (picks) null else if (next == null) "Choose a face" to onDone else "Put ${next.name} on my watch" to { onNext(next) }
            Say(
                "${whole(big)} is\u00A0ready",
                if (picks) "Now it gets its first face." else if (declined) "Dialed may not switch the face for you. After you send one, press and hold the face on your watch and choose it." else if (next != null) "${next.name} can come now." else "Choose a face. One tap puts it on your wrist.",
            )
        }
        else -> {
            main = "Look at the faces" to onDone
            Say("This watch is too old", "Dialed needs Wear OS 6 or newer. $big has an older version. You can still look at all faces here.")
        }
    }
    val waits = waiting || cheer || setup.state == WatchSetupState.CHECKING || setup.state == WatchSetupState.OPEN_ON_WATCH || missing
    val step = when {
        missing -> 2
        setup.state == WatchSetupState.CHECKING || setup.state == WatchSetupState.NO_WATCH -> 1
        setup.state == WatchSetupState.OPEN_ON_WATCH -> 3
        picks -> STEPS
        else -> 0
    }
    val second = when { cheer -> null; ready || setup.state == WatchSetupState.UNSUPPORTED -> null; else -> "Do this later" to onDone }
    val ring = when { cheer || ready -> Turn.CLOSED; waiting || setup.state == WatchSetupState.CHECKING || (missing && knock == Knock.NO_ANSWER) -> Turn.RUNS; else -> Turn.NONE }
    // Not a hard cut: the ring is closed, and out of this page comes the next one.
    AnimatedContent(picks && !greet, transitionSpec = { (fadeIn(tween(420, 80)) + scaleIn(tween(560, 60, Motion.Out), 0.95f)) togetherWith fadeOut(tween(240)) using null }, label = "choose") { chooses ->
        if (chooses) Choose(choice, big, declined, STEPS, lean, onNext, onDone, onBack)
        else Scene(reel, lean, { wake }, waits && !show, onBack, say, main, second, step, busy, ring, { wait }, named = show)
    }
}

/** The sixty marks round the watch: not there, a light goes round, or all of them gold. */
private enum class Turn { NONE, RUNS, CLOSED }

/** How much of its place the watch takes: round it there is always room for the ring, so no word can come near it. */
private const val IN_RING = 0.82f

/** A watch above, words and one way forward below. [named]: under the watch stands the name of the face, when there is room. */
@Composable
private fun Scene(
    reel: Reel, lean: Lean?, asleep: () -> Float, breathing: Boolean, back: (() -> Unit)?,
    say: Say, main: Pair<String, () -> Unit>? = null, second: Pair<String, () -> Unit>? = null,
    step: Int = 0, busy: Boolean = false, ring: Turn = Turn.NONE, wait: () -> Int = { 0 }, named: Boolean = false,
) {
    val light by lightOf(reel.here, emptyMap())
    val next by lightOf(reel.comes ?: reel.here, emptyMap())
    val still = LocalStill.current
    // Read only while drawing, or the whole page would be built again for each frame.
    val breath = if (still || !breathing) null else rememberInfiniteTransition(label = "wait").animateFloat(0.55f, 1f, infiniteRepeatable(tween(1600, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "breath")
    val seen = animateFloatAsState(if (ring == Turn.NONE) 0f else 1f, tween(500), label = "seen")
    val gold = animateFloatAsState(if (ring == Turn.CLOSED) 1f else 0f, tween(if (ring == Turn.CLOSED) 760 else 300, easing = FastOutSlowInEasing), label = "gold")
    val run = if (still || ring != Turn.RUNS) null else rememberInfiniteTransition(label = "round").animateFloat(0f, 60f, infiniteRepeatable(tween(2600, easing = LinearEasing)), label = "run")
    val shown = animateFloatAsState(if (named) 1f else 0f, tween(400), label = "named")
    val watch: @Composable () -> Unit = {
        Box(Modifier.drawBehind {
            if (seen.value > 0f) sixty(size.minDimension / 2 * 0.94f, gold.value, run?.value ?: if (ring == Turn.RUNS) 14f else null, quiet = 0.22f * seen.value)
        }, contentAlignment = Alignment.Center) { ReelWatch(reel, Modifier.fillMaxSize(IN_RING), lean, asleep) }
    }
    val name: @Composable () -> Unit = { ReelName(reel, Modifier.fillMaxWidth().height(26.dp).graphicsLayer { alpha = shown.value }) }
    BoxWithConstraints(Modifier.fillMaxSize().room(if (LocalWide.current) 0.5f else 0.36f, 1f) { lerp(light, next, reel.way.value).copy(alpha = (1f - 0.55f * asleep()) * (breath?.value ?: 1f)) }.safeDrawingPadding()) {
        val w = maxWidth; val h = maxHeight
        if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                Box(Modifier.size(min(w * 0.44f, h * 0.84f)), propagateMinConstraints = true) { watch() }
                name()
            }
            Column(Modifier.weight(1f).fillMaxHeight()) { Words(say, step, wait, Modifier.weight(1f)); Ways(main, second, busy) }
        } else {
            var tall by remember { mutableIntStateOf(0) }
            Upright(h * 0.48f, w * 0.96f, back != null, { tall }, watch, name, { Words(say, step, wait, Modifier) { tall = it } }, { Ways(main, second, busy) })
        }
        if (back != null) RoundButton(Icons.Back, "Back", back, Modifier.padding(start = 8.dp, top = 4.dp))
    }
}

/** On a small phone the watch gets smaller down to this, ring and all. Then the words scroll below it. */
private val SMALLEST = 116.dp

/**
 * A page that stands: a watch, its name, words, buttons. The words win: the watch gets what they leave, up to [most] ([broad] at the sides).
 * [tall] is the height of the words when nothing holds them; 0: not known yet. The name of the face is there only when the watch is large as well.
 */
@Composable
private fun Upright(most: Dp, broad: Dp, back: Boolean, tall: () -> Int, watch: @Composable () -> Unit, name: @Composable () -> Unit, words: @Composable () -> Unit, ways: @Composable () -> Unit) = Layout(
    listOf(watch, name, words, ways), Modifier.fillMaxSize(),
) { (a, b, c, d), room ->
    val foot = d.first().measure(Constraints(maxWidth = room.maxWidth))
    val need = tall().takeIf { it > 0 } ?: c.first().maxIntrinsicHeight(room.maxWidth)
    val head = b.first().measure(Constraints(maxWidth = room.maxWidth))
    val edge = 8.dp.toPx()
    // Beside the button "Back" there is room for a small watch; a large one hangs lower, so that its ring never touches the button.
    fun top(side: Int): Int {
        if (!back) return (room.maxHeight * 0.07f).roundToInt()
        val r = side / 2f; val x = room.maxWidth / 2f - 62.dp.toPx(); val y = 54.dp.toPx()
        return maxOf(edge, if (r <= x) edge else y + sqrt(r * r - x * x) - r).roundToInt()
    }
    val free = room.maxHeight - foot.height - need
    val wide = minOf(most.roundToPx(), broad.roundToPx())
    fun fits(extra: Int): Int { var s = minOf(wide, free - extra - edge.roundToInt()); while (s > 0 && s + top(s) + extra > free) s -= 2; return s }
    val with = fits(head.height)
    val named = with >= 190.dp.roundToPx()
    val side = (if (named) with else fits(0)).coerceIn(minOf(SMALLEST.roundToPx(), wide), wide)
    val low = top(side) + side + if (named) head.height else 0
    // What is left over goes above and below the watch, not into one hole before the buttons.
    val spare = (room.maxHeight - low - foot.height - need).coerceAtLeast(0)
    val down = (spare * 0.36f).roundToInt()
    val body = c.first().measure(Constraints(room.maxWidth, room.maxWidth, 0, (room.maxHeight - low - down - foot.height).coerceAtLeast(0)))
    val face = a.first().measure(Constraints.fixed(side, side))
    layout(room.maxWidth, room.maxHeight) {
        face.place((room.maxWidth - side) / 2, top(side) + down)
        if (named) head.place((room.maxWidth - head.width) / 2, top(side) + down + side)
        body.place(0, low + down)
        foot.place(0, room.maxHeight - foot.height)
    }
}

/** The step, the headline and what to do. [onTall] hears how high all of it is, also when only a part of it can be seen. */
@Composable
private fun Words(say: Say, step: Int, wait: () -> Int, modifier: Modifier, onTall: (Int) -> Unit = {}) {
    val scroll = rememberScrollState()
    Column(
        modifier.fillMaxWidth().clicks().softEnds(scroll).verticalScroll(scroll).onSizeChanged { onTall(it.height) }.padding(start = 24.dp, end = 24.dp, top = 12.dp, bottom = 18.dp).semantics { liveRegion = LiveRegionMode.Polite },
        Arrangement.spacedBy(10.dp, if (LocalWide.current) Alignment.CenterVertically else Alignment.Top), Alignment.CenterHorizontally,
    ) {
        if (step > 0) Way(step)
        AnimatedContent(say, Modifier.fillMaxWidth(), transitionSpec = {
            (fadeIn(tween(300, 90)) + slideInVertically(tween(460, 60, Motion.Out)) { it / 6 }) togetherWith fadeOut(tween(140)) using SizeTransform(clip = false)
        }, contentKey = { it.title }, label = "say") { s ->
            Column(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterHorizontally) {
                Text(s.title, Modifier.semantics { heading() }, style = Voice.Head, color = Room.Ink, textAlign = TextAlign.Center)
                Text(s.text, Modifier.widthIn(max = 340.dp), style = Voice.Say, color = Room.Soft)
                if (s.steps.isNotEmpty()) Steps(s.steps, Modifier.padding(top = 8.dp))
                if (s.stops.isNotEmpty()) Journey(s.stops, s.done, wait, Modifier.padding(top = 12.dp))
            }
        }
    }
}

@Composable
private fun Ways(main: Pair<String, () -> Unit>?, second: Pair<String, () -> Unit>?, busy: Boolean) = Column(Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, bottom = 16.dp), horizontalAlignment = Alignment.CenterHorizontally) {
    val tone = if (busy) Tone.QUIET else Tone.FULL
    // A page that lies on its side is low: there the two stand side by side, and the words get the room.
    if (LocalWide.current && main != null && second != null) Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
        BigButton(main.first, main.second, Modifier.weight(1.6f), tone); BigButton(second.first, second.second, Modifier.weight(1f), Tone.BARE)
    } else {
        main?.let { (t, f) -> BigButton(t, f, tone = tone) }
        second?.let { (t, f) -> BigButton(t, f, Modifier.padding(top = 4.dp), Tone.BARE) }
    }
}

/** How far they are: "Step 2 of 4", and the same as four short lines that fill up. */
@Composable
internal fun Way(step: Int) = Column(Modifier.padding(bottom = 4.dp), Arrangement.spacedBy(8.dp), Alignment.CenterHorizontally) {
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        repeat(STEPS) { i ->
            val full = animateFloatAsState(if (i < step) 1f else 0f, tween(520, easing = Motion.Out), label = "way")
            Box(Modifier.size(28.dp, 4.dp).clip(CircleShape).background(Room.Line).drawBehind { drawRect(Room.Gold, size = Size(size.width * full.value, size.height)) })
        }
    }
    Roll("Step $step of $STEPS", Voice.Small, Room.Soft)
}

/** The app that pairs the watch, when there is one. These names must also stand in the manifest's queries. */
private fun partnerApp(context: Context): Intent? =
    listOf("com.google.android.apps.wear.companion", "com.google.android.wearable.app", "com.samsung.android.app.watchmanager", "com.huawei.health")
        .firstNotNullOfOrNull { runCatching { context.packageManager.getLaunchIntentForPackage(it) }.getOrNull() }
