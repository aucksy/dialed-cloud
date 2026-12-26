package com.dialed.app.ui.studio

import android.text.format.DateFormat
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animate
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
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
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.catalog.Face
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.Living
import com.dialed.app.ui.live.LocalNow
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Prints
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.flies
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.FaceName
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.WearButton
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import java.util.Calendar
import java.util.Date
import java.util.Locale

/** Make it yours: every look as a small picture, the whole day on a ring, and the face asleep. */
@Composable
fun StudioScreen(face: Face, look: Map<String, String>, wrist: Wrist, locks: Locks, lean: Lean?, onLook: (Map<String, String>) -> Unit, onWear: () -> Unit, onBack: () -> Unit) {
    val living = LocalShelf.current[face]
    val light by lightOf(face, look)
    val now = LocalNow.current
    val scope = rememberCoroutineScope()
    var away by rememberSaveable(face.id) { mutableIntStateOf(0) } // minutes from now
    var asleep by rememberSaveable(face.id) { mutableStateOf(false) }
    val nap by animateFloatAsState(if (asleep) 1f else 0f, tween(900), label = "nap")
    var trip by remember { mutableStateOf<Job?>(null) }

    val context = LocalContext.current
    val clock = remember(context) { DateFormat.getTimeFormat(context) }
    val words = if (away == 0) "Now" else clock.format(Date(now() + away * 60_000L))

    val watch: @Composable (Dp) -> Unit = { side ->
        DayRim(
            minute = { ((minuteOf(now()) + away) % DAY + DAY) % DAY },
            onMinute = { trip?.cancel(); away = it - minuteOf(now()) }, // the same day, so the date stays
            words = words,
            modifier = Modifier.size(side),
        ) {
            LiveWatch(face, look, Modifier.fillMaxSize().flies(face).semantics { contentDescription = "${face.name}, ${living?.nameOf(look).orEmpty()}" },
                lean, asleep = { nap }, shift = { away * 60_000L }, crown = false)
        }
    }
    val home = {
        val from = away.toFloat()
        trip?.cancel()
        trip = scope.launch { animate(from, 0f, animationSpec = tween(900, easing = FastOutSlowInEasing)) { v, _ -> away = v.toInt() } }
    }
    val top: @Composable () -> Unit = {
        Row(Modifier.fillMaxWidth().padding(start = 8.dp, end = 12.dp, top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            RoundButton(Icons.Back, "Back", onBack)
            Box(Modifier.weight(1f), contentAlignment = Alignment.Center) { FaceName(face, Modifier.semantics { heading() }, scale = 0.62f) }
            RoundButton(Icons.Moon, if (asleep) "Wake the face" else "See the face asleep", { asleep = !asleep }, filled = true, on = asleep)
        }
    }

    BoxWithConstraints(Modifier.fillMaxSize().room(if (LocalWide.current) 0.5f else 0.30f, 0.9f) { light }.safeDrawingPadding()) {
        val w = maxWidth; val h = maxHeight
        if (w > h) {
            Row(Modifier.fillMaxSize()) {
                Column(Modifier.weight(1f).fillMaxHeight(), Arrangement.Center, Alignment.CenterHorizontally) {
                    watch(min(w * 0.46f, h - 56.dp))
                    TimeWords(words, away != 0, home)
                }
                Column(Modifier.weight(1f).fillMaxHeight()) {
                    top()
                    Looks(living, look, onLook, Modifier.weight(1f))
                    Foot(face, look, wrist, locks, onWear)
                }
            }
        } else {
            Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
                top()
                watch(min(w * 0.90f, h * 0.44f))
                TimeWords(words, away != 0, home)
                Looks(living, look, onLook, Modifier.weight(1f))
                Foot(face, look, wrist, locks, onWear)
            }
        }
    }
}

private fun minuteOf(t: Long): Int = Calendar.getInstance().run { timeInMillis = t; get(Calendar.HOUR_OF_DAY) * 60 + get(Calendar.MINUTE) }

@Composable
private fun TimeWords(words: String, away: Boolean, onHome: () -> Unit) {
    Box(Modifier.heightIn(min = 48.dp), contentAlignment = Alignment.Center) {
        if (away) TextLink("$words. Back to now", onHome)
        else Text("Drag the sun to see the day", style = Voice.Small, color = Room.Soft)
    }
}

@Composable
private fun Looks(living: Living?, look: Map<String, String>, onLook: (Map<String, String>) -> Unit, modifier: Modifier) {
    Column(modifier.fillMaxWidth().clicks().verticalScroll(rememberScrollState()).padding(bottom = 16.dp)) {
        if (living == null) return@Column
        val all = living.full(look)
        for (s in living.sent) {
            Text(s.title, Modifier.padding(start = 24.dp, end = 24.dp, top = 10.dp, bottom = 4.dp).semantics { heading() }, style = Voice.Label, color = Room.Ink)
            Prints(living, s, look, { onLook(all + (s.id to it)) }, each = 62.dp, names = true, edge = 14.dp)
        }
        More(living)
    }
}

/** What the phone cannot send. Better to say it than to let people look for it. */
@Composable
private fun More(living: Living) {
    val extra = living.watchOnly.map { it.title.lowercase(Locale.ROOT) } +
        living.player.slots.count { it.editable }.let { n -> if (n == 0) emptyList() else listOf(if (n == 1) "one small info field" else "$n small info fields") }
    if (extra.isEmpty()) return
    Column(Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, top = 18.dp)) {
        Text("More on the watch", style = Voice.Label, color = Room.Ink)
        Spacer(Modifier.height(4.dp))
        val list = if (extra.size == 1) extra[0] else extra.dropLast(1).joinToString(", ") + " and " + extra.last()
        Text("${list.replaceFirstChar { it.uppercase() }}. Press and hold the face on your watch, then tap the pencil.", style = Voice.Small, color = Room.Soft)
    }
}

@Composable
private fun Foot(face: Face, look: Map<String, String>, wrist: Wrist, locks: Locks, onWear: () -> Unit) {
    Box(Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, top = 8.dp, bottom = 16.dp), contentAlignment = Alignment.Center) {
        WearButton(face, look, wrist, locks, onWear)
    }
}
