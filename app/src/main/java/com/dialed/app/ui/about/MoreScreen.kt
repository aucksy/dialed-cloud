package com.dialed.app.ui.about

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.dialed.app.BuildConfig
import com.dialed.app.Knock
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.ui.home.olderSays
import com.dialed.app.model.WatchConnection
import com.dialed.app.shop.Rights
import com.dialed.app.shop.TestMode
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** The face that the watch app brings along. It is there when no other is. */
private const val HOME = "Soleil"
private const val PRIVACY = "Privacy"
private const val TERMS = "Terms"
private const val LICENCES = "Licences"

/** The few things that are not a watch face. */
@Composable
fun MoreScreen(
    wrist: Wrist, wornName: String?, removing: Boolean, problem: String?, rights: Rights, restored: String?,
    onSetup: () -> Unit, onRemove: () -> Unit, onShop: () -> Unit, onRestore: () -> Unit, onBack: () -> Unit,
    test: TestMode = TestMode(), onCode: suspend (String) -> Boolean = { false }, onTest: (TestMode) -> Unit = {}, onAgain: () -> Unit = {},
    opened: Boolean = false, onEnter: suspend (String) -> Boolean = { false }, onEnd: () -> Unit = {},
    feels: Boolean = true, onFeels: (Boolean) -> Unit = {},
    /** May the counting be offered to this person? */ counts: Boolean = true, share: Boolean = false, onShare: (Boolean) -> Unit = {},
    knock: Knock = Knock.NONE, onUpdate: () -> Unit = {},
) {
    var taps by rememberSaveable { mutableIntStateOf(0) }
    var typing by rememberSaveable { mutableStateOf(false) }
    var reading by rememberSaveable { mutableStateOf<String?>(null) } // a page of text: its title
    BackHandler(reading != null) { reading = null }
    val scroll = rememberScrollState()
    LaunchedEffect(reading) { scroll.scrollTo(0) }
    Column(
        Modifier.fillMaxSize().room(0f, 0.35f) { Room.Ink }.safeDrawingPadding().clicks().verticalScroll(scroll).padding(bottom = 24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Column(Modifier.widthIn(max = 560.dp).fillMaxWidth()) {
            Row(Modifier.padding(start = 8.dp, top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                RoundButton(Icons.Back, "Back", { if (reading != null) reading = null else onBack() })
                Text(reading ?: "More", Modifier.padding(start = 8.dp), style = Voice.Title, color = Room.Ink)
            }
            Spacer(Modifier.height(12.dp))
            reading?.let { Pages(when (it) { PRIVACY -> "privacy.txt"; TERMS -> "terms.txt"; else -> "licences.txt" }); return@Column }
            val s = wrist.status
            Line(s.deviceName ?: "Your watch", when (s.connection) {
                WatchConnection.CONNECTED -> "Connected and ready"
                WatchConnection.CONNECTING -> "Looking for it"
                WatchConnection.DISCONNECTED -> "Not in reach. Tap for help."
                WatchConnection.APP_MISSING -> "It needs the Dialed watch app. Tap to set it up."
                WatchConnection.NEEDS_SETUP -> "One step is left. Tap to finish."
                WatchConnection.UNSUPPORTED -> "It is older than Wear OS 6, so it cannot take faces."
            }, onSetup)
            if (s.old) Line("Update Dialed on your watch", olderSays(s.deviceName ?: "your watch", knock), onUpdate)
            if (wornName != null && wornName != HOME) Line(if (removing) "Taking $wornName off" else "Take $wornName off my watch", problem ?: "$HOME comes back in its place.", if (removing) null else onRemove, bad = problem != null)
            if (opened) Line("All faces are open with a code", "This is for people who test Dialed. Tap to end it.", { typing = false; onEnd() })
            else if (rights.everything) Line("Everything is unlocked", "All ${FaceCatalog.faces.size} faces, and each new group. Thank you.", null)
            else if (rights.full) Line("All ${FaceCatalog.faces.size} faces are unlocked", "Thank you.", null)
            else Line("Unlock everything", "All ${FaceCatalog.faces.size} faces, and each new group. You pay one time.", onShop)
            Line("Get back what I bought", restored ?: "For a new phone, with the same Google account.", onRestore)
            if (!rights.full) {
                Line("I have a code", "For people who test Dialed. It opens all faces.", { typing = !typing })
                if (typing) Code("Code", onEnter)
            }
            Flip("Small vibrations", if (feels) "On. You feel each watch that passes, like the crown of a real one." else "Off. The app does not vibrate.", feels, onFeels)
            // The words say what is sent before the finger can say yes (Google's rule for a consent).
            if (counts) Flip("Count my faces", if (share) "On. Dialed tells us the names of the faces you wear and of the faces with your heart, so that we make more like them. Nothing about you or your phone."
                else "Off. If you turn it on, Dialed tells us the names of the faces you wear and of the faces with your heart, so that we make more like them. Nothing about you or your phone.", share, onShare)
            Line("Your privacy", "No account and no ads. Google Play takes the payment, so Dialed never sees your card. Tap to read more.", { reading = PRIVACY })
            Line("Terms", "What you buy, money back, and who to write to.", { reading = TERMS })
            Line("Letters and licences", "The typefaces that Dialed uses, and thanks to the people who drew them.", { reading = LICENCES })
            Line("Dialed", "Version ${BuildConfig.VERSION_NAME}", { taps++ })
            if (test.on) {
                Flip("Test: all faces are free", if (test.free) "On. You can wear each face." else "Off. You see the shop as a buyer does.", test.free) { onTest(test.copy(free = it)) }
                Flip("Test: example prices", "Until Google has the real ones. A purchase is only practice and costs nothing.", test.examples) { onTest(test.copy(examples = it)) }
                Line("Test: see the start again", "The welcome and the setup, as a new person sees them.", onAgain)
                Line("Test: end", "Takes these lines away. The code brings them back.", { taps = 0; onTest(TestMode()) })
            } else if (TestMode.HERE && taps >= 7) Code("Test code", onCode)
        }
    }
}

@Composable
private fun Line(title: String, text: String, onClick: (() -> Unit)?, bad: Boolean = false) {
    val hand = rememberTouch()
    Column(
        Modifier.fillMaxWidth().then(if (onClick != null) Modifier.clickable(role = Role.Button) { hand.tick(); onClick() } else Modifier)
            .heightIn(min = 64.dp).padding(horizontal = 24.dp, vertical = 14.dp),
    ) {
        Text(title, style = Voice.Body, color = Room.Ink)
        Text(text, Modifier.padding(top = 2.dp), style = Voice.Small, color = if (bad) Room.Warn else Room.Soft)
    }
    HorizontalDivider(Modifier.padding(horizontal = 24.dp), color = Room.Line)
}

@Composable
private fun Flip(title: String, text: String, on: Boolean, onChange: (Boolean) -> Unit) {
    val hand = rememberTouch()
    Row(
        Modifier.fillMaxWidth().toggleable(on, role = Role.Switch) { onChange(it); hand.step() }.heightIn(min = 64.dp).padding(horizontal = 24.dp, vertical = 14.dp),
        Arrangement.spacedBy(16.dp), Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(title, style = Voice.Body, color = Room.Ink)
            Text(text, Modifier.padding(top = 2.dp), style = Voice.Small, color = Room.Soft)
        }
        Switch(on, null)
    }
    HorizontalDivider(Modifier.padding(horizontal = 24.dp), color = Room.Line)
}

/** The privacy text, for the page that asks about the counting. */
@Composable
fun Privacy() = Pages("privacy.txt")

/** The terms, for the shop. */
@Composable
fun Terms() = Pages("terms.txt")

/** A field for a code. Without the right one it does nothing. */
@Composable
private fun Code(label: String, onCode: suspend (String) -> Boolean) {
    var code by rememberSaveable { mutableStateOf("") }
    var news by rememberSaveable { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    val go: () -> Unit = { news = "One moment"; scope.launch { news = if (onCode(code)) null else "This is not the code." } }
    Column(Modifier.padding(horizontal = 24.dp, vertical = 14.dp), Arrangement.spacedBy(12.dp)) {
        OutlinedTextField(
            code, { code = it; news = null }, Modifier.fillMaxWidth(), singleLine = true, label = { Text(label) },
            supportingText = news?.let { { Text(it) } },
            keyboardOptions = KeyboardOptions(KeyboardCapitalization.None, false, KeyboardType.Password, ImeAction.Done), keyboardActions = KeyboardActions { go() },
        )
        BigButton("Open", go, tone = Tone.QUIET, enabled = code.isNotBlank())
    }
}

@Composable
private fun Pages(file: String) {
    val context = LocalContext.current
    val text by produceState("", file) { value = withContext(Dispatchers.IO) { runCatching { context.assets.open(file).bufferedReader().readText() }.getOrDefault("") } }
    // Part by part, with real headings: a tool that reads aloud can go from one heading to the next.
    Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp), Arrangement.spacedBy(18.dp)) {
        if (text.isNotEmpty()) text.replace("\r", "").trim().split("\n\n").forEach { part ->
            val first = part.substringBefore('\n')
            val head = first.takeIf { it == it.uppercase() && it.any(Char::isLetter) }
            Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                if (head != null) Text(head, Modifier.semantics { heading() }, style = Voice.Small, color = Room.Ink)
                val rest = if (head != null) part.substringAfter('\n', "") else part
                if (rest.isNotEmpty()) Text(rest, style = Voice.Small, color = Room.Soft)
            }
        }
    }
}
