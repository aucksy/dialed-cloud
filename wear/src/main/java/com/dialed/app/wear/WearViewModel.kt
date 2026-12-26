package com.dialed.app.wear

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.dialed.app.wear.common.WatchFaceActivationStrategy
import com.dialed.app.wear.common.WearConstants
import com.dialed.app.wear.wfp.Closet
import com.dialed.app.wear.wfp.DefaultFace
import com.dialed.app.wear.wfp.InstalledState
import com.dialed.app.wear.wfp.ReceiveState
import com.dialed.app.wear.wfp.TransferSession
import com.dialed.app.wear.wfp.WatchFacePushRepository
import com.dialed.app.wear.wfp.WfpStateStore
import com.dialed.app.wear.wfp.faceNameOf
import com.google.android.gms.wearable.CapabilityClient
import com.google.android.gms.wearable.Wearable
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import java.io.File

/** A Dialed face that is on the watch. [file] draws it; [active] = it is the face on show. */
data class OnWatch(val name: String, val file: File?, val active: Boolean)

/** What came of asking for the permission to install faces. */
enum class Answer { NONE, NO_ONCE, NO_FOR_GOOD }

/** What the watch answered about its one place for a pushed face. */
enum class Place { UNKNOWN, SILENT, EMPTY, TAKEN }

/** Everything the one screen needs. ui/Show.kt turns it into a picture, a few words and one button. */
data class WearUiState(
    val supported: Boolean = true,
    /** Dialed may install faces. */
    val granted: Boolean = false,
    val answer: Answer = Answer.NONE,
    val place: Place = Place.UNKNOWN,
    val worn: OnWatch? = null,
    /** The face this app brings along, to draw it before there is another one. */
    val default: File? = null,
    val phoneNear: Boolean = true,
    /** The phone tried to send this face before the watch was set up. */
    val waiting: String? = null,
    /** Setup works. */
    val busy: Boolean = false,
    /** Setup is done, and the phone was told to send this face now. */
    val coming: String? = null,
    /** The phone did not send that face after all. */
    val missed: String? = null,
    /** The worn face has just come on show: let it fill the watch, then go. */
    val landed: Boolean = false,
    /** The watch does not let us switch the face: only the hand of the wearer can. */
    val byHand: Boolean = false,
    val receive: ReceiveState = ReceiveState.Idle,
)

class WearViewModel(app: Application) : AndroidViewModel(app) {
    private val repo = WatchFacePushRepository(app)
    private val store = WfpStateStore(app)
    private val closet = Closet(app)

    private val _state = MutableStateFlow(WearUiState(supported = repo.isSupported(), granted = repo.hasPushPermission()))
    val uiState: StateFlow<WearUiState> =
        combine(_state, TransferSession.state) { s, r -> s.copy(receive = r) }
            .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), _state.value.copy(receive = TransferSession.state.value))

    /** Setup must never run twice at the same time: that would install the default face twice. */
    private var settingUp = false
    private var watchdog: Job? = null

    private val capabilities by lazy { Wearable.getCapabilityClient(getApplication<Application>()) }
    private val messages by lazy { Wearable.getMessageClient(getApplication<Application>()) }
    private val phoneListener = CapabilityClient.OnCapabilityChangedListener { safely("phone") { lookForPhone() } }

    init {
        capabilities.addListener(phoneListener, WearConstants.CAPABILITY_PHONE)
        safely("default") { val f = withContext(Dispatchers.IO) { closet.default() }; _state.update { it.copy(default = f) } }
        safely("waiting") { store.pendingFaceName.collect { w -> _state.update { it.copy(waiting = w) } } }
        // A face that arrives takes the stage from everything that setup still had to say.
        safely("arrival") { TransferSession.state.collect { r -> if (r !is ReceiveState.Idle) _state.update { it.copy(coming = null, missed = null, byHand = false) } } }
        // The answer "who is near" is a snapshot and its listener does not always fire, so ask again now and then.
        safely("phone") { while (true) { lookForPhone(); delay(PHONE_AGAIN_MS) } }
    }

    override fun onCleared() {
        capabilities.removeListener(phoneListener)
        TransferSession.asking = false
    }

    /**
     * An error that leaves a coroutine here ends the app, and [refresh] runs each time the screen wakes: one bad file
     * would then lock the wearer out for ever.
     */
    private fun safely(what: String, block: suspend () -> Unit) = viewModelScope.launch {
        try {
            block()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "$what failed", e)
        }
    }

    /** The app comes to the front: look at everything again. */
    fun refresh() {
        val granted = repo.hasPushPermission()
        _state.update { it.copy(granted = granted, answer = if (granted) Answer.NONE else it.answer) }
        safely("look") { look() }
    }

    /** What is on the watch right now, by the watch's own word. */
    private suspend fun look() {
        var slot: InstalledState? = null
        for (i in 1..3) { slot = repo.slot(); if (slot != null) break; delay(400) }
        if (slot == null) {
            _state.update { if (it.place == Place.UNKNOWN) it.copy(place = Place.SILENT) else it }
            return
        }
        var pkg = slot.installedPackages.firstOrNull()
        var active = slot.activePackage == pkg
        // Not while a face comes in: that one takes the place anyway, and this must not land on top of it.
        if (pkg == DefaultFace.OLD_PACKAGE && repo.hasPushPermission() && TransferSession.alone { repo.installDefault() } == true) {
            repo.slot()?.let { pkg = it.installedPackages.firstOrNull(); active = it.activePackage == pkg }
        }
        val here = pkg
        if (here != null && store.pendingFaceName.first() != null) store.setPendingFaceName(null)
        val worn = here?.let {
            val name = store.lastFaceName.first().takeIf { _ -> store.lastFacePackage.first() == here } ?: faceNameOf(here)
            OnWatch(name, withContext(Dispatchers.IO) { closet.find(here) }, active)
        }
        _state.update { it.copy(place = if (worn == null) Place.EMPTY else Place.TAKEN, worn = worn, byHand = it.byHand && worn?.active == false) }
    }

    // ---- Setup: one tap, the watch's own questions, the default face on show ----

    /** The tap. Until the questions are answered, the screen shows that something happens. */
    fun beginSetup() {
        TransferSession.asking = true
        _state.update { it.copy(busy = true) }
        watchdog?.cancel()
        watchdog = viewModelScope.launch {
            delay(SETUP_LIMIT_MS)
            if (!settingUp) _state.update { it.copy(busy = false) }
        }
    }

    /** [canAskAgain]: Android asks a second time after the first no, and never again after that. */
    fun onPushPermissionResult(granted: Boolean, canAskAgain: Boolean) {
        if (!granted) TransferSession.asking = false
        _state.update {
            it.copy(
                granted = granted,
                answer = when { granted -> Answer.NONE; canAskAgain -> Answer.NO_ONCE; else -> Answer.NO_FOR_GOOD },
                busy = granted && it.busy,
            )
        }
    }

    /**
     * Both questions are answered. Install the default face and make it active, so that Dialed owns the place on the
     * watch. A face that is already there stays.
     */
    fun finishSetup(maySetActive: Boolean) {
        if (settingUp) return
        settingUp = true
        _state.update { it.copy(busy = true) }
        safely("setup") {
            var waiting: String? = null
            var onShow = false
            try {
                store.setPermissionDenied(!maySetActive)
                if (repo.hasPushPermission() && repo.slot()?.installedPackages?.isEmpty() == true) {
                    onShow = TransferSession.alone { repo.installDefault() && maySetActive && repo.setActive() } == true
                    if (onShow) store.setActiveApiUsed(true)
                }
                waiting = store.pendingFaceName.first() // late: the phone may have tried again during the questions
                store.setPendingFaceName(null)
                look()
            } finally {
                // The words after setup are chosen before the "busy" ends, or another screen shows for a moment.
                val may = repo.hasPushPermission()
                settingUp = false
                TransferSession.asking = false
                _state.update {
                    it.copy(
                        granted = may,
                        busy = false,
                        coming = waiting.takeIf { may },
                        landed = onShow && waiting == null,
                        byHand = !onShow && waiting == null && it.worn?.active == false,
                    )
                }
            }
            val told = repo.hasPushPermission() && tellPhone(waiting)
            if (waiting != null) {
                if (told) delay(COMING_LIMIT_MS)
                _state.update { if (it.coming == null) it else it.copy(coming = null, missed = waiting) }
            }
        }
    }

    /**
     * Tells the phone that it can send the face it was holding. Only now: a face that arrives while the watch still asks
     * its questions would close them, and the second one can be asked only once, ever. True when a phone was there.
     */
    private suspend fun tellPhone(faceName: String?): Boolean =
        runCatching {
            withTimeoutOrNull(PHONE_LIMIT_MS) {
                val nodes = capabilities.getCapability(WearConstants.CAPABILITY_PHONE, CapabilityClient.FILTER_REACHABLE).await().nodes
                nodes.forEach { messages.sendMessage(it.id, WearConstants.PATH_SETUP_COMPLETE, faceName.orEmpty().toByteArray()).await() }
                nodes.isNotEmpty()
            } == true
        }.onFailure { Log.w(TAG, "could not tell the phone; its own button still works", it) }.getOrDefault(false)

    // ---- Wearing the face that is on the watch ----

    /** The watch answered whether Dialed may switch the face. Try it; if the watch refuses, only the hand is left. */
    fun wear(maySetActive: Boolean) {
        safely("wear") {
            store.setPermissionDenied(!maySetActive)
            val ok = maySetActive && repo.setActive()
            if (ok) store.setActiveApiUsed(true)
            val arrived = TransferSession.state.value as? ReceiveState.Success
            if (arrived != null) {
                TransferSession.update(arrived.copy(strategy = if (ok) WatchFaceActivationStrategy.NO_ACTION_NEEDED else WatchFaceActivationStrategy.LONG_PRESS_TO_SET))
            } else {
                look()
                _state.update { it.copy(landed = ok, byHand = !ok) }
            }
        }
    }

    /** The screen has said what it had to say about a face that came. */
    fun dismissReceive() {
        TransferSession.clear()
        _state.update { it.copy(missed = null) }
        refresh()
    }

    fun left() = _state.update { it.copy(landed = false, byHand = false, missed = null) }

    /**
     * Near means that the Dialed app on the phone answers, not only that a phone is paired. One empty answer says
     * nothing (it comes too early, just after the start), so ask three times before "not near".
     */
    private suspend fun lookForPhone() {
        for (i in 1..3) {
            val near = runCatching {
                capabilities.getCapability(WearConstants.CAPABILITY_PHONE, CapabilityClient.FILTER_REACHABLE).await().nodes.isNotEmpty()
            }.getOrDefault(false)
            if (near) { _state.update { it.copy(phoneNear = true) }; return }
            if (i < 3) delay(1_200)
        }
        _state.update { it.copy(phoneNear = false) }
    }

    private companion object {
        const val TAG = "DialedWearVM"
        const val PHONE_AGAIN_MS = 12_000L
        const val PHONE_LIMIT_MS = 8_000L
        const val SETUP_LIMIT_MS = 45_000L
        const val COMING_LIMIT_MS = 18_000L
    }
}
