package com.dialed.app.ui.setup

import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.animateScrollBy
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
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.pager.PagerState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import androidx.compose.ui.unit.sp
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.ui.home.Watches
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.marks
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.parts.softEnds
import com.dialed.app.ui.parts.softSides
import com.dialed.app.ui.stage.FaceName
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.drop
import kotlin.math.abs
import kotlin.math.roundToInt

/** Below this a watch says nothing any more. Then the page scrolls as one piece, so that no word can go under the watch. */
private val LEAST = 132.dp
private val MOST = 312.dp

/** The free faces for the end of the setup. Soleil is on the watch already then, so it comes last. */
internal fun firstChoice(all: List<Face>) = all.filter { it.free && it != FaceCatalog.first } + FaceCatalog.first

/**
 * The end of the setup: the free faces on a tray that turns, one large living watch in the middle. Everything stands on one page.
 * The words take what they need, and the watch gets the rest.
 */
@Composable
internal fun Choose(choice: List<Face>, watchName: String, declined: Boolean, step: Int, lean: Lean?, onPick: (Face) -> Unit, onAll: () -> Unit, onBack: () -> Unit, start: Int = 0) {
    val pager = rememberPagerState(start) { choice.size }
    val hand = rememberTouch()
    val still = LocalStill.current
    LaunchedEffect(pager) { snapshotFlow { pager.currentPage }.drop(1).collect { hand.tick() } }
    LaunchedEffect(pager) { snapshotFlow { pager.settledPage }.drop(1).collect { hand.step() } }
    // One time the tray turns a little by itself and comes back: so people see that it turns. A finger stops it.
    var shown by rememberSaveable { mutableStateOf(still) }
    val px = LocalDensity.current.density
    LaunchedEffect(Unit) {
        if (shown) return@LaunchedEffect
        delay(900)
        shown = true
        pager.animateScrollBy(74 * px, tween(560))
        pager.animateScrollToPage(pager.currentPage, animationSpec = tween(620))
    }

    val here = choice[pager.currentPage]
    val ahead by remember { derivedStateOf { pager.currentPageOffsetFraction >= 0f } }
    val near = choice[(pager.currentPage + if (ahead) 1 else -1).coerceIn(choice.indices)]
    val light by lightOf(here, emptyMap())
    val next by lightOf(near, emptyMap())

    val news = (if (declined) "Dialed may not switch the face for you. After you send one, press and hold the face on your watch and choose it." else "${whole(watchName)} is\u00A0ready.") + " All\u00A0${count(choice.size)}\u00A0are\u00A0free."
    val head: @Composable () -> Unit = {
        Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp), Arrangement.spacedBy(6.dp), Alignment.CenterHorizontally) {
            // One line on every phone: smaller letters are better than a headline in two pieces above so small a page.
            BasicText(
                "Choose your first face", Modifier.fillMaxWidth().semantics { heading() }, style = Voice.Head.copy(color = Room.Ink, textAlign = TextAlign.Center), maxLines = 1,
                autoSize = TextAutoSize.StepBased(minFontSize = 14.sp, maxFontSize = Voice.Head.fontSize, stepSize = 0.5.sp),
            )
            Text(news, Modifier.widthIn(max = 380.dp), style = Voice.Say, color = Room.Soft)
        }
    }
    val words: @Composable () -> Unit = { About(choice, here, pager) }
    val foot: @Composable () -> Unit = {
        Column(Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, bottom = 12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            BigButton("Put ${here.name} on my watch", { onPick(here) })
            BigButton("Look at all faces first", onAll, Modifier.padding(top = 4.dp), Tone.BARE)
        }
    }
    val tray: @Composable (Dp) -> Unit = { big -> Watches(choice, pager, emptyMap(), Wrist(), Locks(), lean, null, big, part = 0.87f, dark = 0.5f) }

    BoxWithConstraints(Modifier.fillMaxSize().room(0.42f) { lerp(light, next, abs(pager.currentPageOffsetFraction)) }.safeDrawingPadding()) {
        val h = maxHeight; val w = maxWidth
        if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f).fillMaxHeight().softSides(w * 0.09f), contentAlignment = Alignment.Center) { tray(min(w * 0.31f, h * 0.74f)) }
            Column(Modifier.weight(1f).fillMaxHeight(), horizontalAlignment = Alignment.CenterHorizontally) {
                val scroll = rememberScrollState()
                Column(Modifier.weight(1f).clicks().softEnds(scroll).verticalScroll(scroll).padding(vertical = 12.dp), Arrangement.spacedBy(12.dp, Alignment.CenterVertically), Alignment.CenterHorizontally) { Way(step); head(); words() }
                foot()
            }
        } else {
            val scroll = rememberScrollState()
            Fit(h, min(w * 0.76f, MOST), Modifier.fillMaxSize().clicks().softEnds(scroll).verticalScroll(scroll), {
                Column { Box(Modifier.fillMaxWidth().height(56.dp), contentAlignment = Alignment.Center) { Way(step) }; head() }
            }, tray, words, foot)
        }
        RoundButton(Icons.Back, "Back", onBack, Modifier.padding(start = 8.dp, top = 4.dp))
    }
}

/** One below the other: [head], the tray, [words], and [foot] at the very bottom. The tray gets what the others leave, from [LEAST] up to [most]. */
@Composable
private fun Fit(high: Dp, most: Dp, modifier: Modifier, head: @Composable () -> Unit, tray: @Composable (Dp) -> Unit, words: @Composable () -> Unit, foot: @Composable () -> Unit) = Layout(
    listOf(head, { BoxWithConstraints { tray(maxHeight - 10.dp) } }, words, foot), modifier,
) { (a, b, c, d), room ->
    val free = Constraints(minWidth = room.maxWidth, maxWidth = room.maxWidth)
    val top = a.first().measure(free); val low = c.first().measure(free); val end = d.first().measure(free)
    val gap = 8.dp.roundToPx()
    val left = high.roundToPx() - top.height - low.height - end.height - 3 * gap
    val side = left.coerceIn((LEAST + 10.dp).roundToPx(), maxOf((most + 10.dp).roundToPx(), (LEAST + 10.dp).roundToPx()))
    val middle = b.first().measure(Constraints(room.maxWidth, room.maxWidth, side, side))
    val spare = (left - side).coerceAtLeast(0)
    val all = maxOf(high.roundToPx(), top.height + low.height + end.height + side + 3 * gap)
    layout(room.maxWidth, all) {
        val y = top.height + gap + (spare * 0.5f).roundToInt()
        top.place(0, (spare * 0.10f).roundToInt()); middle.place(0, y); low.place(0, y + side + gap); end.place(0, all - end.height)
    }
}

/** The name of the watch in the middle, one line about it, and which one of them it is. */
@Composable
private fun About(choice: List<Face>, here: Face, pager: PagerState) = Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
    val fade = Modifier.graphicsLayer { val f = pager.currentPageOffsetFraction; alpha = (1f - abs(f) * 2.2f).coerceIn(0f, 1f); translationX = -f * size.width * 0.28f }
    Column(fade.semantics(mergeDescendants = true) { liveRegion = LiveRegionMode.Polite }, horizontalAlignment = Alignment.CenterHorizontally) {
        // One height for all the names and for all the lines: when the tray turns, nothing below it jumps.
        Box(Modifier.height(52.dp * minOf(LocalDensity.current.fontScale, 1.15f)), contentAlignment = Alignment.Center) { FaceName(here, Modifier.wrapContentHeight(unbounded = true), scale = 0.74f) }
        Box(Modifier.widthIn(max = 380.dp), contentAlignment = Alignment.TopCenter) {
            choice.forEach { Text(it.line, Modifier.graphicsLayer { alpha = 0f }.clearAndSetSemantics { }, style = Voice.Say) }
            Text(here.line, style = Voice.Say, color = Room.Ink)
        }
    }
    Row(Modifier.padding(top = 10.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
        Canvas(Modifier.size((choice.size * 11).dp, 16.dp)) { marks(choice.size, pager.currentPage + pager.currentPageOffsetFraction) { false } }
        Roll("${pager.currentPage + 1} of ${choice.size}", Voice.Small, Room.Soft)
    }
}

/** "Pixel Watch 4": the number stays with its word when the line ends. */
internal fun whole(name: String) = name.substringBeforeLast(' ') + if (' ' in name) "\u00A0" + name.substringAfterLast(' ') else ""

private fun count(n: Int) = listOf("none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen").getOrElse(n) { "$n" }
