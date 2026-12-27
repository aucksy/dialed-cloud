package com.dialed.app.ui.share

import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.Animatable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.catalog.Face
import com.dialed.app.ui.about.Privacy
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.comes
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.parts.softEnds
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.delay

/**
 * "May we count?" Asked one time, after the first face has landed on the wrist. Google's rules for this page (tools/rules.json, "privacy"):
 * it says what is sent and why, it stands alone, only a tap on Yes is a yes, and leaving the page in any other way is a no.
 */
@Composable
fun AskScreen(face: Face, look: Map<String, String>, lean: Lean?, onYes: () -> Unit, onNo: () -> Unit) {
    var reading by rememberSaveable { mutableStateOf(false) }
    // The first answer counts. A second tap, or "back" while the page goes away, changes nothing any more.
    var answered by remember { mutableStateOf(false) }
    val answer = { yes: Boolean -> if (!answered) { answered = true; if (yes) onYes() else onNo() } }
    BackHandler { if (reading) reading = false else answer(false) }
    val light by lightOf(face, look)
    val picture: @Composable (Dp) -> Unit = { side ->
        Box(Modifier.size(side)) {
            LiveWatch(face, look, Modifier.fillMaxSize(), lean)
            Mark(side * 0.27f, Modifier.align(Alignment.BottomEnd))
        }
    }
    // Nothing behind this can be touched.
    BoxWithConstraints(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { } }.room(if (LocalWide.current) 0.5f else 0.26f) { light }.safeDrawingPadding()) {
        val h = maxHeight; val w = maxWidth
        if (reading) Column(Modifier.fillMaxSize().clicks().verticalScroll(rememberScrollState()).padding(bottom = 24.dp)) {
            RoundButton(Icons.Back, "Back", { reading = false }, Modifier.padding(start = 8.dp, top = 4.dp, bottom = 12.dp))
            Privacy()
        }
        else if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(0.8f), contentAlignment = Alignment.Center) { picture(min(w * 0.30f, h * 0.70f)) }
            Words({ answer(true) }, { answer(false) }, { reading = true }, Modifier.weight(1.2f).fillMaxHeight())
        } else Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
            // What is sent must be read before the answer. So the words win, and the picture gets smaller, or goes.
            var need by remember { mutableStateOf(0.dp) }
            val top = h * if (h < 700.dp) 0.03f else 0.07f
            val side = min(min(w * 0.56f, h * 0.27f), h - top - need)
            if (side >= 84.dp) { Spacer(Modifier.height(top)); picture(side) }
            Words({ answer(true) }, { answer(false) }, { reading = true }, Modifier.weight(1f)) { need = it }
        }
    }
}

/** The gold heart on the watch: it says what is counted before the words do. */
@Composable
private fun Mark(side: Dp, modifier: Modifier) {
    val still = LocalStill.current
    val pop = remember { Animatable(if (still) 1f else 0f) }
    LaunchedEffect(Unit) { if (!still) { delay(420); pop.animateTo(1f, Motion.bounce()) } }
    Box(
        modifier.size(side).graphicsLayer { scaleX = pop.value; scaleY = pop.value }.background(Room.Sheet, CircleShape).border(1.dp, Room.Line, CircleShape),
        contentAlignment = Alignment.Center,
    ) { Icon(Icons.HeartFull, null, Modifier.size(side * 0.56f), tint = Room.Gold) }
}

@Composable
private fun Words(onYes: () -> Unit, onNo: () -> Unit, onRead: () -> Unit, modifier: Modifier, /** Hears how high all of it is. */ onNeed: (Dp) -> Unit = {}) {
    var words by remember { mutableIntStateOf(0) }
    var foot by remember { mutableIntStateOf(0) }
    val dots = LocalDensity.current
    LaunchedEffect(words, foot) { onNeed(with(dots) { (words + foot).toDp() }) }
    val scroll = rememberScrollState()
    Column(modifier.fillMaxWidth().padding(horizontal = 24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(
            Modifier.weight(1f).clicks().softEnds(scroll).verticalScroll(scroll).onSizeChanged { words = it.height }.padding(top = 16.dp, bottom = 12.dp),
            Arrangement.spacedBy(12.dp, if (LocalWide.current) Alignment.CenterVertically else Alignment.Top), Alignment.CenterHorizontally,
        ) {
            BasicText(
                "Which faces do you love?", Modifier.comes(0).fillMaxWidth().semantics { heading() }, style = Voice.Head.copy(color = Room.Ink, textAlign = TextAlign.Center), maxLines = 1,
                autoSize = TextAutoSize.StepBased(minFontSize = 14.sp, maxFontSize = Voice.Head.fontSize, stepSize = 0.5.sp),
            )
            Text("Dialed can tell us, so that we make more faces like them. May it?", Modifier.comes(1).widthIn(max = 360.dp), style = Voice.Say, color = Room.Soft)
            Column(Modifier.comes(2).widthIn(max = 380.dp), Arrangement.spacedBy(12.dp)) {
                Fact(Icons.Check, true, "It sends us the names of the faces you wear, and of the faces with your heart. We only count them.")
                Fact(Icons.Close, false, "It never sends your name, an account, your place or which phone you have.")
            }
            TextLink("Read more about your privacy", onRead, Modifier.comes(3), color = Room.Soft)
        }
        // Both answers are as large and as near as each other.
        Column(Modifier.onSizeChanged { foot = it.height }, horizontalAlignment = Alignment.CenterHorizontally) {
        if (LocalWide.current) Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp)) { BigButton("No, thanks", onNo, Modifier.weight(1f), Tone.QUIET); BigButton("Yes, share", onYes, Modifier.weight(1f)) }
        else { BigButton("Yes, share", onYes); BigButton("No, thanks", onNo, Modifier.padding(top = 10.dp), Tone.QUIET) }
        Text("You can change this at any time on the page More.", Modifier.padding(top = 10.dp, bottom = 14.dp), style = Voice.Small, color = Room.Soft, textAlign = TextAlign.Center)
        }
    }
}

@Composable
private fun Fact(icon: ImageVector, good: Boolean, text: String) {
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Icon(icon, null, Modifier.size(22.dp), tint = if (good) Room.Gold else Room.Faint)
        Text(text, style = Voice.Body.copy(lineBreak = LineBreak.Heading), color = Room.Ink)
    }
}
