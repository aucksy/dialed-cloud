package com.dialed.app.wear.ui

import com.dialed.app.wear.Answer
import com.dialed.app.wear.OnWatch
import com.dialed.app.wear.Place
import com.dialed.app.wear.WearUiState
import com.dialed.app.wear.common.WatchFaceActivationStrategy
import com.dialed.app.wear.wfp.ReceiveState
import java.io.File

/** The light that runs round the edge of the watch. FILLS: the face is here and goes in, twelve marks light up. */
enum class Ring { NONE, TURNS, FILLS, BROKEN }

/** What a tap on the one button does. */
enum class Act { SET_UP, SETTINGS, WEAR, PHONE, LEAVE, DISMISS, CLOSE }

/** The whole app is one screen: a live face, a few words, one button. [full]: the face fills the watch, then the app goes. */
data class Show(
    val title: String = "",
    val text: String = "",
    val button: String? = null,
    val act: Act? = null,
    val face: File? = null,
    val ring: Ring = Ring.NONE,
    val full: Boolean = false,
    val gold: Boolean = false, // the small words are good news
)

/** What Dialed says when a face is on the wrist. Its full stop is gold. */
const val IN = "Dialed in."

fun showOf(s: WearUiState): Show {
    val r = s.receive
    return when {
        !s.supported -> Show("Your watch is too old", "Dialed needs Wear OS 6 or newer.", "OK", Act.CLOSE)

        r is ReceiveState.Receiving -> coming(r.faceName)
        r is ReceiveState.Installing -> Show(r.faceName, "Almost on.", face = r.face, ring = Ring.FILLS)
        r is ReceiveState.Failed -> Show("It did not arrive", "Keep your phone close. Then send it again.", "OK", Act.DISMISS, ring = Ring.BROKEN)
        r is ReceiveState.Success -> when (r.strategy) {
            WatchFaceActivationStrategy.NO_ACTION_NEEDED -> landed(r.faceName, r.face)
            WatchFaceActivationStrategy.CALL_SET_ACTIVE_NO_USER_ACTION, WatchFaceActivationStrategy.FOLLOW_PROMPT_ON_WATCH ->
                Show(r.faceName, "If your watch asks, tap Allow.", "Wear it", Act.WEAR, r.face)
            WatchFaceActivationStrategy.LONG_PRESS_TO_SET, WatchFaceActivationStrategy.GO_TO_WATCH_SETTINGS -> byHand(r.faceName, r.face)
        }

        s.busy -> Show("One moment", "Your face goes on.", face = s.default, ring = Ring.FILLS)
        s.landed && s.worn != null -> landed(s.worn.name, s.worn.file)
        s.coming != null -> coming(s.coming)
        s.missed != null -> Show("${s.missed} did not come", "Send it again from your phone.", "OK", Act.DISMISS, s.worn?.file)

        s.answer == Answer.NO_FOR_GOOD -> Show("Dialed needs a yes", "In Settings, tap Permissions. Then allow watch faces.", "Open Settings", Act.SETTINGS, s.default)
        s.answer == Answer.NO_ONCE -> Show("Dialed needs a yes", "Without it, no face can come to this watch.", "Ask me again", Act.SET_UP, s.default)
        !s.granted || s.place == Place.EMPTY ->
            Show(if (s.waiting != null) "${s.waiting} is waiting" else "Dress this watch", "Tap Allow each time your watch asks.", "Set up Dialed", Act.SET_UP, s.default)

        s.place == Place.SILENT -> Show("No answer", "Close Dialed and open it again.", "Close", Act.CLOSE, ring = Ring.BROKEN)
        s.worn != null -> home(s.worn, s)
        else -> Show()
    }
}

private fun home(worn: OnWatch, s: WearUiState) = when {
    !worn.active && s.byHand -> byHand(worn.name, worn.file)
    !worn.active -> Show(worn.name, "It waits on this watch.", "Wear it", Act.WEAR, worn.file)
    s.phoneNear -> Show(worn.name, "On your wrist.", "More on phone", Act.PHONE, worn.file, gold = true)
    else -> Show(worn.name, "Your phone is not near.", face = worn.file)
}

private fun coming(name: String) = Show(name, "It is on its way.", ring = Ring.TURNS)

private fun landed(name: String, face: File?) = Show(IN, "$name is on.", face = face, full = true)

private fun byHand(name: String, face: File?) =
    Show("One more step", "Press and hold your watch face. Swipe to $name. Tap it.", "Do it now", Act.LEAVE, face)
