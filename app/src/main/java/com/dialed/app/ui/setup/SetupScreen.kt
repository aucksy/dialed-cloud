package com.dialed.app.ui.setup

import android.content.Context
import android.content.Intent
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.material3.ripple
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.platform.LocalView
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.sixty
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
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
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import com.dialed.app.ui.wear.Steps
import kotlinx.coroutines.delay

/** The first thing a person sees: one watch, and an invitation that proves the point in a second. */
@Composable
fun WelcomeScreen(face: Face, lean: Lean?, onGo: () -> Unit) = Scene(
    face, lean, asleep = { 0f }, breathing = false, back = null,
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
    val stops: List<Stop> = emptyList(), val done: Int = 0, val pick: Boolean = false,
)

/**
 * One screen for the whole setup. With [guide] it is the way in for a new person: it ends with their first face, one of [choice].
 * It reads what the watch says and always shows the one next thing to do, so there are no pages to walk through. The watch in the picture sleeps until the real one is ready.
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
    val wake by animateFloatAsState(if (ready) 0f else 1f, tween(1100), label = "wake")
    val name = setup.watchName ?: "your watch"
    val big = name.replaceFirstChar { it.uppercase() }

    // A step that is done says so for a moment, before the next one asks for something.
    // Only after a real wait: just after the start the phone may not know yet that Dialed is there.
    var before by remember { mutableStateOf(setup.state) }
    var tried by remember { mutableStateOf(false) }
    LaunchedEffect(knock) { if (knock != Knock.NONE && setup.state == WatchSetupState.WATCH_APP_MISSING) tried = true }
    var proud by remember { mutableStateOf(false) }
    val arrived = tried && before == WatchSetupState.WATCH_APP_MISSING && setup.state != before && setup.state != WatchSetupState.NO_WATCH && setup.state != WatchSetupState.UNSUPPORTED
    LaunchedEffect(setup.state) {
        if (arrived) { proud = true; tried = false }
        if (before == WatchSetupState.OPEN_ON_WATCH && ready) hand.land()
        before = setup.state
    }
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

    var picked by rememberSaveable { mutableIntStateOf(0) }
    val first = if (ready && guide && next == null && !cheer) choice.getOrNull(picked) else null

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
            val go = next ?: first
            main = if (go == null) "Choose a face" to onDone else "Put ${go.name} on my watch" to { onNext(go) }
            Say(
                if (first != null) "Choose your first face" else "$big is ready",
                if (declined) "Dialed may not switch the face for you. After you send one, press and hold the face on your watch and choose it." else if (next != null) "${next.name} can come now." else if (first != null) "$big is ready. All of these are free." else "Choose a face. One tap puts it on your wrist.",
                pick = first != null,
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
        ready && first != null -> STEPS
        else -> 0
    }
    val second = when { cheer -> null; first != null -> "Look at all faces first" to onDone; ready || setup.state == WatchSetupState.UNSUPPORTED -> null; else -> "Do this later" to onDone }
    val ring = when { cheer || ready -> Turn.CLOSED; waiting || setup.state == WatchSetupState.CHECKING || (missing && knock == Knock.NO_ANSWER) -> Turn.RUNS; else -> Turn.NONE }
    Scene(first ?: face, lean, { wake }, waits, onBack, say, main, second, step, busy, ring, { wait }) {
        FlowRow(Modifier.padding(top = 10.dp).widthIn(max = 420.dp).selectableGroup(), Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally), Arrangement.spacedBy(8.dp)) {
            choice.forEachIndexed { i, f -> Pill(f.name, i == picked) { if (i != picked) hand.step(); picked = i } }
        }
    }
}

/** The sixty marks round the watch: not there, a light goes round, or all of them gold. */
private enum class Turn { NONE, RUNS, CLOSED }

/** A watch above, words and one way forward below. */
@Composable
private fun Scene(
    face: Face, lean: Lean?, asleep: () -> Float, breathing: Boolean, back: (() -> Unit)?,
    say: Say, main: Pair<String, () -> Unit>? = null, second: Pair<String, () -> Unit>? = null,
    step: Int = 0, busy: Boolean = false, ring: Turn = Turn.NONE, wait: () -> Int = { 0 }, more: @Composable () -> Unit = {},
) {
    val light by lightOf(face, emptyMap())
    val still = LocalStill.current
    // Read only while drawing, or the whole page would be built again for each frame.
    val breath = if (still || !breathing) null else rememberInfiniteTransition(label = "wait").animateFloat(0.55f, 1f, infiniteRepeatable(tween(1600, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "breath")
    val seen = animateFloatAsState(if (ring == Turn.NONE) 0f else 1f, tween(500), label = "seen")
    val gold = animateFloatAsState(if (ring == Turn.CLOSED) 1f else 0f, tween(if (ring == Turn.CLOSED) 760 else 300, easing = FastOutSlowInEasing), label = "gold")
    val run = if (still || ring != Turn.RUNS) null else rememberInfiniteTransition(label = "round").animateFloat(0f, 60f, infiniteRepeatable(tween(2600, easing = LinearEasing)), label = "run")
    BoxWithConstraints(Modifier.fillMaxSize().room(if (LocalWide.current) 0.5f else 0.36f, 1f) { light.copy(alpha = (1f - 0.55f * asleep()) * (breath?.value ?: 1f)) }.safeDrawingPadding()) {
        val w = maxWidth; val h = maxHeight
        val watch: @Composable (Dp) -> Unit = { side ->
            Box(Modifier.size(side).drawBehind {
                if (seen.value > 0f) sixty(size.minDimension / 2 * 1.085f, gold.value, run?.value ?: if (ring == Turn.RUNS) 14f else null, quiet = 0.22f * seen.value)
            }) {
                AnimatedContent(face, transitionSpec = {
                    (fadeIn(tween(240)) + scaleIn(Motion.bounce(), 0.86f)) togetherWith (fadeOut(tween(160)) + scaleOut(tween(240), 1.06f)) using null
                }, contentKey = { it.id }, label = "face") { LiveWatch(it, emptyMap(), Modifier.size(side), lean, asleep) }
            }
        }
        val words = say.steps.isNotEmpty() || say.stops.isNotEmpty()
        if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f), contentAlignment = Alignment.Center) { watch(min(w * 0.40f, h * 0.82f)) }
            Below(say, main, second, step, busy, wait, more, Modifier.weight(1f).fillMaxHeight())
        } else Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
            Spacer(Modifier.height(if (back == null) h * 0.10f else 56.dp))
            // A short phone keeps its room for the words: a step that is cut off is a step not taken.
            val side = min(w * 0.84f, h * when { !words && step != STEPS -> 0.44f; h < 700.dp -> if (say.stops.isEmpty()) 0.24f else 0.19f; else -> 0.34f })
            val soft by animateDpAsState(side, Motion.settle(), label = "side")
            watch(soft)
            Below(say, main, second, step, busy, wait, more, Modifier.weight(1f))
        }
        if (back != null) RoundButton(Icons.Back, "Back", back, Modifier.padding(start = 8.dp, top = 4.dp))
    }
}

@Composable
private fun Below(
    say: Say, main: Pair<String, () -> Unit>?, second: Pair<String, () -> Unit>?,
    step: Int, busy: Boolean, wait: () -> Int, more: @Composable () -> Unit, modifier: Modifier,
) {
    Column(modifier.fillMaxWidth().padding(horizontal = 24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(
            Modifier.weight(1f).clicks().verticalScroll(rememberScrollState()).padding(top = if (step == 0) 36.dp else 24.dp, bottom = 20.dp).semantics { liveRegion = LiveRegionMode.Polite },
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
                    if (s.pick) more()
                }
            }
        }
        main?.let { (t, f) -> BigButton(t, f, tone = if (busy) Tone.QUIET else Tone.FULL) }
        second?.let { (t, f) -> BigButton(t, f, Modifier.padding(top = 4.dp), Tone.BARE) }
        Spacer(Modifier.height(16.dp))
    }
}

/** How far they are: "Step 2 of 4", and the same as four short lines that fill up. */
@Composable
private fun Way(step: Int) = Column(Modifier.padding(bottom = 4.dp), Arrangement.spacedBy(8.dp), Alignment.CenterHorizontally) {
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        repeat(STEPS) { i ->
            val full = animateFloatAsState(if (i < step) 1f else 0f, tween(520, easing = Motion.Out), label = "way")
            Box(Modifier.size(28.dp, 4.dp).clip(CircleShape).background(Room.Line).drawBehind { drawRect(Room.Gold, size = Size(size.width * full.value, size.height)) })
        }
    }
    Roll("Step $step of $STEPS", Voice.Small, Room.Soft)
}

@Composable
private fun Pill(name: String, on: Boolean, onPick: () -> Unit) { val touch = remember { MutableInteractionSource() }; Box(
    Modifier.gives(touch, 0.92f).heightIn(min = 48.dp).clip(CircleShape).background(if (on) Room.Gold else Room.Fill).border(1.dp, if (on) Room.Gold else Room.Line, CircleShape)
        .selectable(on, touch, ripple(color = if (on) Room.OnGold else Room.Ink), role = Role.RadioButton, onClick = onPick).padding(horizontal = 18.dp),
    contentAlignment = Alignment.Center,
) { Text(name, style = Voice.Label, color = if (on) Room.OnGold else Room.Ink, maxLines = 1) } }

/** The app that pairs the watch, when there is one. These names must also stand in the manifest's queries. */
private fun partnerApp(context: Context): Intent? =
    listOf("com.google.android.apps.wear.companion", "com.google.android.wearable.app", "com.samsung.android.app.watchmanager", "com.huawei.health")
        .firstNotNullOfOrNull { runCatching { context.packageManager.getLaunchIntentForPackage(it) }.getOrNull() }
