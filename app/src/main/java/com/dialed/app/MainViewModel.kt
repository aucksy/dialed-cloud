package com.dialed.app

import android.app.Activity
import android.app.Application
import android.os.SystemClock
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Group
import com.dialed.app.data.AgeCheck
import com.dialed.app.data.SettingsStore
import com.dialed.app.data.Start
import com.dialed.app.data.Teller
import com.dialed.app.model.WatchConnection
import com.dialed.app.model.WatchStatus
import com.dialed.app.shop.Counter
import com.dialed.app.shop.EVERYTHING
import com.dialed.app.shop.ALL
import com.dialed.app.shop.Payment
import com.dialed.app.shop.PlayShop
import com.dialed.app.shop.Rights
import com.dialed.app.shop.TestMode
import com.dialed.app.shop.TesterCode
import com.dialed.app.transport.ConnectedWatch
import com.dialed.app.transport.PairedProbe
import com.dialed.app.transport.PushStatus
import com.dialed.app.transport.WatchAppInstaller
import com.dialed.app.transport.WatchBridge
import com.dialed.app.transport.WatchSetup
import com.dialed.app.transport.WatchSetupState
import com.dialed.app.ui.live.AssetFaces
import com.dialed.app.ui.live.Shelf
import com.dialed.app.wardrobe.Wardrobe
import com.dialed.app.wardrobe.WornLook
import com.dialed.app.wear.common.QueryStateResult
import com.dialed.app.wear.common.WatchFaceUninstallResult
import com.google.android.play.agesignals.AgeSignalsManagerFactory
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.LocalDate

/** What brought a person to the shop: a [face] they want to wear, a [group], or all the first faces (both null). */
data class Wish(val group: Group?, val face: Face? = null)

/** What the phone said when it opened something on the watch. */
enum class Knock { NONE, KNOCKING, OPENED, NO_ANSWER }

class MainViewModel(app: Application) : AndroidViewModel(app) {

    private val settings = SettingsStore(app)

    val faces: List<Face> = FaceCatalog.faces

    /** The faces, alive. Kept here so that turning the phone does not open them again. */
    val shelf = Shelf(AssetFaces(app), first = app.resources.displayMetrics.run { minOf(widthPixels, heightPixels) * 3 / 4 })

    /** Where to begin. Null = not read yet; the screen stays dark for those few frames instead of guessing. */
    val start: StateFlow<Start?> =
        settings.start.map<Start, Start?> { it }.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    fun welcomed() = viewModelScope.launch { settings.setWelcomed() }

    fun remember(face: Face) = viewModelScope.launch { settings.setLastFace(face.id) }

    /** The first page opens in this view the next time too. */
    fun setWall(on: Boolean) = viewModelScope.launch { settings.setWall(on) }

    private val watchBridge = WatchBridge(app)

    private val shop = PlayShop(app, viewModelScope, settings.owned, settings::setOwned)

    /** The maker's own switches. A practice purchase costs nothing and lives until the app is closed. */
    val test: StateFlow<TestMode> = settings.test.stateIn(viewModelScope, SharingStarted.Eagerly, TestMode())
    private val practice = MutableStateFlow<Payment?>(null)
    private val practised = MutableStateFlow<Set<String>>(emptySet())

    val counter: StateFlow<Counter> =
        combine(shop.counter, test) { real, t -> t.counter(real) }.stateIn(viewModelScope, SharingStarted.Eagerly, Counter())
    val payment: StateFlow<Payment> =
        combine(shop.payment, practice) { real, p -> p ?: real }.stateIn(viewModelScope, SharingStarted.Eagerly, Payment.None)

    /** What this person may wear. Null for the few frames until it is read. */
    val rights: StateFlow<Rights?> = combine<Set<String>, TestMode, Set<String>, Boolean, Rights?>(settings.owned, settings.test, practised, settings.code) { mine, t, p, code ->
        Rights(mine + (if (t.on) p else emptySet()) + if (t.opensAll || code) setOf(EVERYTHING) else emptySet())
    }.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /** The open page of the shop, or null. */
    private val _wish = MutableStateFlow<Wish?>(null)
    val wish: StateFlow<Wish?> = _wish.asStateFlow()

    /** The code of the maker. True when it was right. */
    suspend fun openTest(code: String): Boolean =
        withContext(Dispatchers.Default) { TestMode.opens(code) }.also { if (it) settings.setTest(TestMode(on = true, free = true, examples = true)) }

    /** "I have a code": all faces open while it is in. */
    val code: StateFlow<Boolean> = settings.code.stateIn(viewModelScope, SharingStarted.Eagerly, false)

    /** True when the code was right. */
    suspend fun enterCode(typed: String): Boolean =
        withContext(Dispatchers.Default) { TesterCode.opens(typed) }.also { if (it) settings.setCode(true) }

    fun endCode() { viewModelScope.launch { settings.setCode(false) } }

    fun setTest(t: TestMode) { practised.value = emptySet(); viewModelScope.launch { settings.setTest(t) } }

    /** True once a watch was ready. Null until it is read. */
    val met: StateFlow<Boolean?> = settings.met.map<Boolean, Boolean?> { it }.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    fun openShop(wish: Wish) {
        read()
        _wish.value = wish
        if (!shop.counter.value.full) refreshShop()
    }

    fun closeShop() { _wish.value = null; read() }

    private fun read() { practice.value = null; shop.read() }

    fun refreshShop() = viewModelScope.launch { shop.refresh() }

    /** The app is in front again: a payment, a refund or a new price may have come. */
    fun backInShop() = shop.back()

    fun buy(activity: Activity, product: String) {
        if (test.value.practises(shop.counter.value)) { practised.value += product; practice.value = Payment.Done(product) }
        else shop.buy(activity, product)
    }

    /** Test versions only: all faces open, as after a purchase, whatever Google says about its prices. */
    fun gift() {
        if (!TestMode.HERE) return
        viewModelScope.launch { settings.setTest(TestMode(on = true, free = true, examples = true)); practice.value = Payment.Done(ALL) }
    }

    /** "Get back what I bought": the words to show, or null while Google is asked. */
    private val _restored = MutableStateFlow<String?>(null)
    val restored: StateFlow<String?> = _restored.asStateFlow()

    fun restore() {
        _restored.value = "Asking Google Play"
        viewModelScope.launch {
            val answered = shop.refresh()
            val owned = settings.owned.first()
            _restored.value = when {
                !answered -> "Google Play did not answer. Check your connection and try again."
                owned.isEmpty() -> "This Google account has not bought anything in Dialed yet."
                else -> (listOfNotNull("Everything".takeIf { ALL in owned }) + FaceCatalog.groups.filter { it.id in owned }.map { it.name }).joinToString(" and ").let { "$it: yours again." }
            }
        }
    }

    fun forgetRestored() { _restored.value = null }

    private val installer = WatchAppInstaller(app)
    private val _knock = MutableStateFlow(Knock.NONE)
    val knock: StateFlow<Knock> = _knock.asStateFlow()

    /**
     * Since when we wait for the watch (SystemClock.elapsedRealtime), or null. It lives here, so that the count goes on when the
     * person looks at other faces in the meantime.
     */
    private val _since = MutableStateFlow<Long?>(null)
    val since: StateFlow<Long?> = _since.asStateFlow()
    private var installing = false

    /** Only ever after a tap on the phone: the Play Store page of Dialed, on the watch. */
    fun installOnWatch() = knockWith(true) { installer.openListingOnWatch() }

    /** Only ever after a tap on the phone: the same page, to update the watch app. */
    fun updateWatch() = knockWith(false) { installer.openListingOnWatch() }

    /** Only ever after a tap on the phone: Dialed itself, on the watch. */
    fun openOnWatch() = knockWith(false) { installer.openDialedOnWatch() }

    private fun knockWith(install: Boolean, what: suspend () -> Boolean) {
        if (_knock.value == Knock.KNOCKING) return
        _knock.value = Knock.KNOCKING
        viewModelScope.launch {
            val opened = what()
            if (opened) { installing = install; if (_since.value == null) _since.value = SystemClock.elapsedRealtime() }
            _knock.value = if (opened) Knock.OPENED else Knock.NO_ANSWER
        }
    }

    /** What was opened on the watch belongs to the step before. Only an install goes on while nobody looks at the page. */
    fun forgetKnock() {
        val began = _since.value
        if (installing && began != null && connectedWatch.value == null && SystemClock.elapsedRealtime() - began < INSTALL_LASTS_MS) { _knock.value = Knock.OPENED; return }
        installing = false
        _since.value = null
        _knock.value = Knock.NONE
    }

    /** The faces that were on the wrist at some time. */
    val ever: StateFlow<Set<String>> = settings.worn.stateIn(viewModelScope, SharingStarted.Eagerly, emptySet())

    /** The faces with a heart, the newest first. */
    val hearts: StateFlow<List<String>> = settings.hearts.stateIn(viewModelScope, SharingStarted.Eagerly, emptyList())

    fun heart(face: Face) { viewModelScope.launch { settings.heart(face.id) } }

    /** The card with the offer on the first page was closed. True until the store is read, so that it never flashes. */
    val offerClosed: StateFlow<Boolean> = settings.offerClosed.stateIn(viewModelScope, SharingStarted.Eagerly, true)

    fun closeOffer() { viewModelScope.launch { settings.closeOffer() } }

    /** The switch for the small vibrations. */
    val feels: StateFlow<Boolean> = settings.feels.stateIn(viewModelScope, SharingStarted.Eagerly, true)

    fun setFeels(on: Boolean) { viewModelScope.launch { settings.setFeels(on) } }

    private val teller = Teller(settings)

    /** May we count the faces? Null: not asked yet, or not read yet. */
    val share: StateFlow<Boolean?> = settings.share.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /** The question stands on the screen for this face: the first one that landed. */
    private val _asking = MutableStateFlow<Face?>(null)
    val asking: StateFlow<Face?> = _asking.asStateFlow()

    fun setShare(on: Boolean) {
        _asking.value = null
        viewModelScope.launch { settings.setShare(on); if (on) { activeFaceId.value?.let { noteWorn(it) }; tell() } }
    }

    /** May the app offer the counting to this person? Null: not known yet, and until then nothing goes out. See [AgeCheck]. Never kept. */
    private val _grown = MutableStateFlow<Boolean?>(null)
    val grown: StateFlow<Boolean?> = _grown.asStateFlow()
    private var age: Job? = null

    /** At each start of the app, one time. */
    fun checkAge(activity: Activity) {
        if (_grown.value != null || age?.isActive == true) return
        age = viewModelScope.launch {
            val yes = AgeCheck(AgeSignalsManagerFactory.create(getApplication<Application>())).grown(activity)
            if (!yes && settings.share.first() == true) settings.setShare(false) // an earlier yes does not count
            _grown.value = yes
            tell()
        }
    }

    private suspend fun noteWorn(id: String) = settings.noteWorn(id, LocalDate.now().toString())

    /** The app comes or goes: a good moment to tell what is new. */
    fun tell() { if (_grown.value == true) teller.tellSoon() }

    override fun onCleared() = shop.close()

    /**
     * The reachable Dialed-capable watch, shared once for the ViewModel's life: both [watchStatus]
     * and the init collector below read it, and an Eagerly-shared StateFlow keeps that to ONE
     * CapabilityClient listener (collecting the cold flow twice would register two).
     */
    private val connectedWatch: StateFlow<ConnectedWatch?> =
        watchBridge.connectedWatch.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /**
     * False once a reachable watch tells us it has no Watch Face Push (Wear OS < 6). Optimistic by
     * default and reset on every (re)connect, so swapping to a supported watch never inherits a
     * previous watch's verdict.
     */
    private val watchSupported = MutableStateFlow(true)

    /** The watch app answered, and it is older than this app wants. */
    private val watchOld = MutableStateFlow(false)

    /**
     * ANY paired + reachable watch node (Dialed watch app or not) — NodeClient, not capability.
     * With the capability node this distinguishes "watch there, Dialed watch app missing" (a
     * guided setup step) from "no watch at all" (previously both read "No watch connected").
     */
    private val pairedProbe = MutableStateFlow<PairedProbe>(PairedProbe.Unknown)

    /**
     * The watch app's own one-time setup state (install permission granted), from the query-state
     * reply. Null = this watch hasn't answered a query yet (Setup shows CHECKING, not a false
     * READY); a reply WITHOUT the flag (older wear app) is recorded as true — never nag on unknown.
     */
    private val watchSetupDone = MutableStateFlow<Boolean?>(null)

    /**
     * ⭐ The watch has told us the user REFUSED the once-ever set-active permission.
     *
     * Until this signal existed the phone simply never found out, so onboarding screen 4 went on
     * drawing the system prompt and asking the user to "tap the check" on a dialog they had already
     * dismissed — and which Wear OS will never show again.
     *
     * ⚠ **This is not the install permission.** `PUSH_WATCH_FACES` can be re-requested and is
     * reported separately (`watchSetupDone`, which drives `OPEN_ON_WATCH` and the push sheet's
     * NeedsWatchSetup state — both still ask, correctly). `SET_PUSHED_WATCH_FACE_AS_ACTIVE` cannot:
     * one refusal is permanent by platform rule. Everything downstream of this flag may therefore
     * only *explain* and teach the manual gesture. Nothing may offer to ask again.
     */
    private val setActiveRefused = MutableStateFlow(false)
    val setActiveDeclined: StateFlow<Boolean> = setActiveRefused.asStateFlow()

    /** Real reachable-watch detection via CapabilityClient (dialed_wfp_install) + the node probe. */
    val watchStatus: StateFlow<WatchStatus> =
        combine(connectedWatch, watchSupported, pairedProbe, watchSetupDone, watchOld) { watch, supported, probe, setupDone, old ->
            when {
                watch != null && !supported -> WatchStatus(WatchConnection.UNSUPPORTED, watch.displayName)
                // The watch app is there but its one-time setup was never done, so every push will
                // be refused. Saying "Connected" was true about the link and useless about the
                // outcome — the pill now names the actual blocker, everywhere Home shows it.
                watch != null && setupDone == false -> WatchStatus(WatchConnection.NEEDS_SETUP, watch.displayName)
                watch != null -> WatchStatus(WatchConnection.CONNECTED, watch.displayName, old)
                probe is PairedProbe.Found -> WatchStatus(WatchConnection.APP_MISSING, probe.name)
                probe is PairedProbe.Unknown -> WatchStatus(WatchConnection.CONNECTING)
                else -> WatchStatus(WatchConnection.DISCONNECTED)
            }
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), WatchStatus(WatchConnection.CONNECTING))

    /** The Setup screen's live state (docs/ONBOARDING-REDESIGN.md §5.1). */
    val watchSetup: StateFlow<WatchSetup> =
        combine(connectedWatch, watchSupported, pairedProbe, watchSetupDone) { watch, supported, probe, setupDone ->
            when {
                watch != null && !supported -> WatchSetup(WatchSetupState.UNSUPPORTED, watch.displayName)
                // Capability there but the watch hasn't answered a query yet: keep CHECKING rather
                // than flash a READY that may immediately correct to OPEN_ON_WATCH (the Setup
                // screen's poll re-queries every few seconds, so this can't stick on a live link).
                watch != null && setupDone == null -> WatchSetup(WatchSetupState.CHECKING, watch.displayName)
                watch != null && setupDone == false -> WatchSetup(WatchSetupState.OPEN_ON_WATCH, watch.displayName)
                watch != null -> WatchSetup(WatchSetupState.READY, watch.displayName)
                probe is PairedProbe.Found -> WatchSetup(WatchSetupState.WATCH_APP_MISSING, probe.name)
                probe is PairedProbe.None -> WatchSetup(WatchSetupState.NO_WATCH)
                else -> WatchSetup(WatchSetupState.CHECKING)
            }
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), WatchSetup())

    /** The face whose PushToWatchSheet is open (null = closed), and the transfer's progress. */
    private val _pushingFace = MutableStateFlow<Face?>(null)
    val pushingFace: StateFlow<Face?> = _pushingFace.asStateFlow()

    /** The look being pushed, kept so a retry and the after-setup re-send carry the same one. */
    private val _pushingChoices = MutableStateFlow<Map<String, String>>(emptyMap())
    val pushingChoices: StateFlow<Map<String, String>> = _pushingChoices.asStateFlow()

    private val _pushStatus = MutableStateFlow<PushStatus>(PushStatus.Idle)
    val pushStatus: StateFlow<PushStatus> = _pushStatus.asStateFlow()

    /** WFP package -> catalog id. Each look has its own package, so this goes by the family. */
    private fun pkgToFaceId(pkg: String): String? = Wardrobe.faceOf(pkg)?.id

    private val _installedPackages = MutableStateFlow<List<String>>(emptyList())
    private val _activePackage = MutableStateFlow<String?>(null)

    /** Catalog ids of the Dialed face(s) currently installed on the watch (0..1; slot = 1). */
    val installedFaceIds: StateFlow<Set<String>> = _installedPackages
        .map { pkgs -> pkgs.mapNotNull(::pkgToFaceId).toSet() }
        .stateIn(viewModelScope, SharingStarted.Eagerly, emptySet())

    /** Catalog id of the active Dialed face on the watch, or null. */
    val activeFaceId: StateFlow<String?> = _activePackage
        .map { pkg -> pkg?.let(::pkgToFaceId) }
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /**
     * The face and look the watch wears now, or null when it is not one of ours. This is the look we
     * pushed: a change made on the watch itself cannot be read back.
     */
    val wornLook: StateFlow<WornLook?> = _activePackage
        .map { pkg -> pkg?.let { Wardrobe.lookOf(app.assets, it) } }
        .flowOn(Dispatchers.IO)
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /** The look of each face as the person left it. A face that was never touched here shows the look on the wrist. */
    val looks: StateFlow<Map<String, Map<String, String>>> =
        combine(settings.looks, wornLook) { mine, worn ->
            if (worn == null || worn.choices.isEmpty() || worn.faceId in mine) mine else mine + (worn.faceId to worn.choices)
        }.stateIn(viewModelScope, SharingStarted.Eagerly, emptyMap())

    /** Non-null while a single-tap uninstall is in flight (drives the button spinner). */
    private val _uninstallingFaceId = MutableStateFlow<String?>(null)
    val uninstallingFaceId: StateFlow<String?> = _uninstallingFaceId.asStateFlow()

    /** Set when an uninstall genuinely failed — shown once as a snackbar, then cleared. */
    private val _uninstallError = MutableStateFlow<String?>(null)
    val uninstallError: StateFlow<String?> = _uninstallError.asStateFlow()

    /**
     * Identifies the live push. Incremented by [startPush] and [dismissPush], and captured by each
     * push's status callback, so a superseded transfer's late emission can never write into the
     * sheet that now belongs to another face (or to a sheet the user already dismissed). Plain Long:
     * every read/write happens on the main dispatcher (viewModelScope's default), never concurrently.
     *
     * This token is the WHOLE guard, deliberately. We do NOT cancel an in-flight push: cancelling the
     * phone coroutine cannot stop the Data Layer transfer the watch is already installing, it only
     * blinds us to the result — the face lands on the wrist while the phone still shows "Install to
     * watch". Letting the transfer finish and report is what keeps the badges honest, and it is the
     * contract the push sheet documents ("a mid-flight transfer simply completes on the watch").
     */
    private var pushToken = 0L

    /** The newest push. One that still waits for its turn gives way to a newer one. */
    private var newestPush = 0L

    init {
        // Keep the installed/active snapshot fresh: query when a watch becomes reachable, clear when
        // it drops. Keyed off the connection itself (NOT the derived watchStatus) — an UNSUPPORTED
        // verdict makes isConnected false, and gating the re-query on that would strand a later,
        // genuinely-supported watch with a stale verdict.
        viewModelScope.launch {
            connectedWatch.collect { watch ->
                if (watch != null) {
                    watchSupported.value = true // optimistic until this watch says otherwise
                    watchSetupDone.value = null // this watch will say via the next query
                    watchOld.value = false
                    setActiveRefused.value = false // …nor inherited a previous watch's refusal
                    queryMisses = 0             // a new watch gets a fresh chance to answer
                    refreshInstalledState()
                } else {
                    _installedPackages.value = emptyList()
                    _activePackage.value = null
                    watchOld.value = false
                    watchSupported.value = true
                    watchSetupDone.value = null
                    setActiveRefused.value = false
                    // Capability gone: re-probe raw nodes so APP_MISSING vs NO_WATCH stays honest.
                    probe()
                }
            }
        }

        viewModelScope.launch { wornLook.collect { if (it != null) settings.addWorn(it.faceId) } }

        // The watch finished its setup and told us so. If we are holding a face it refused
        // (RESPONSE_NEEDS_SETUP), send it now — the watch screen promised the user their face would
        // come over, and making them walk back to the phone and press Retry breaks that promise.
        //
        // Only the sheet's OWN face is re-sent, and only while that sheet is still open on the
        // NeedsWatchSetup state, so this can never fire a push the user didn't ask for.
        viewModelScope.launch {
            watchBridge.setupCompleteSignals.collect {
                val face = _pushingFace.value ?: return@collect
                if (_pushStatus.value !is PushStatus.NeedsWatchSetup) return@collect
                watchSetupDone.value = true
                startPush(face, _pushingChoices.value)
            }
        }
    }

    private var probing: Job? = null
    private val createdAt = SystemClock.elapsedRealtime()

    /**
     * Looks for any paired watch, with or without the Dialed app on it. One empty answer means nothing: right after the
     * start the phone does not know its watch yet. So it asks again until it has seen a watch, or has heard "none"
     * [EMPTY_PROBES_BEFORE_NONE] times and the first [PROBE_SETTLE_MS] are over.
     */
    private fun probe() {
        if (probing?.isActive == true) return
        probing = viewModelScope.launch {
            var empty = 0
            while (true) {
                val name = watchBridge.pairedWatchName()
                if (name != null) { pairedProbe.value = PairedProbe.Found(name); return@launch }
                if (++empty >= EMPTY_PROBES_BEFORE_NONE && SystemClock.elapsedRealtime() - createdAt >= PROBE_SETTLE_MS) {
                    pairedProbe.value = PairedProbe.None
                    return@launch
                }
                delay(PROBE_AGAIN_MS)
            }
        }
    }

    /** The Setup screen's poll tick: refresh the node probe, the capability, and the watch's answers. */
    fun refreshWatchSetup() {
        probe()
        // The capability listener does not re-fire for a capability that was already present when
        // we subscribed, so re-ask explicitly or a missed first query never heals.
        watchBridge.requestCapabilityRefresh()
        refreshInstalledState()
    }

    fun setLook(face: Face, choices: Map<String, String>) = viewModelScope.launch { settings.setLook(face.id, choices) }

    /**
     * Open the push sheet for [face] and start streaming it to the watch in the look [choices]
     * (setting id -> option id; what is left out keeps the face's own default). The newest tap owns the
     * sheet (see [pushToken]); an earlier transfer is left to finish rather than cancelled, because
     * only the WATCH can actually stop it, and its outcome is still the truth about what is on the
     * wrist. A second push waits until the first one has ended.
     */
    fun startPush(face: Face, choices: Map<String, String> = emptyMap()) {
        val token = ++pushToken
        val mine = ++newestPush
        _pushingFace.value = face
        _pushingChoices.value = choices
        _pushStatus.value = PushStatus.Preparing
        viewModelScope.launch {
            watchBridge.pushFace(face, choices, wanted = { mine == newestPush }) { status ->
                // Facts about the watch are recorded no matter who is listening: a face that really
                // installed must update the badges even if this sheet was dismissed or superseded,
                // and a watch that can't install anything should say so everywhere.
                if (status is PushStatus.Done) refreshInstalledState()
                if (status is PushStatus.Done && !status.needsActivation) viewModelScope.launch { settings.addWorn(face.id); noteWorn(face.id) }
                if (status is PushStatus.Unsupported) watchSupported.value = false
                if (status is PushStatus.NeedsWatchSetup) watchSetupDone.value = false
                // Only the sheet write is gated — a stale transfer must never repaint a sheet that
                // now belongs to another face.
                if (token != pushToken) return@pushFace
                _pushStatus.value = status
            }
        }
    }

    /**
     * Guards [refreshInstalledState] to ONE in-flight query. The Setup screen polls every 3 s while
     * a query may take up to 12 s, so without this up to four overlapped RPCs raced each other and
     * a stale reply landing last could revert a fresh answer — the setup card flapped between
     * "open Dialed on your watch" and "ready".
     */
    private var queryInFlight = false

    /** A refresh asked for while one was already running — run exactly one more when it lands. */
    private var queryQueued = false

    /** Consecutive query-state RPCs the watch didn't answer (resets on any reply / reconnect). */
    private var queryMisses = 0

    /** Re-read the watch's installed/active snapshot. No-op (keeps prior state) if unreachable. */
    fun refreshInstalledState() {
        if (queryInFlight) {
            queryQueued = true
            return
        }
        queryInFlight = true
        viewModelScope.launch {
            var state: QueryStateResult? = null
            try {
                state = watchBridge.queryInstalledState()
            } finally {
                queryInFlight = false
                if (queryQueued) {
                    queryQueued = false
                    refreshInstalledState()
                }
            }
            if (state == null) {
                // The watch didn't answer. With a live capability that leaves watchSetupDone at
                // null, which the Setup screen renders as CHECKING — so a watch whose listener is
                // slow to wake stranded the screen on "Looking for your watch…" with a disabled CTA
                // and no way forward. After a couple of misses, assume it's fine and let the user
                // move on: pushing is the real test, and the push sheet is honest about NEEDS_SETUP.
                queryMisses++
                if (queryMisses >= QUERY_MISSES_BEFORE_ASSUME_OK && watchSetupDone.value == null) {
                    watchSetupDone.value = true
                }
                return@launch
            }
            queryMisses = 0
            watchSupported.value = state.supported
            watchOld.value = state.old
            // A reply WITHOUT the setup flag (older wear app) counts as done — never nag on unknown.
            watchSetupDone.value = state.pushGranted ?: true
            if (state.supported && watchSetupDone.value == true && met.value == false) settings.setMet()
            // Read live, not latched: the watch reports "declined" only while the permission is
            // genuinely still missing, so granting it later in the watch's Settings clears this on
            // the very next poll instead of leaving the phone apologising forever.
            setActiveRefused.value = state.setActiveDeclined
            if (!state.supported) {
                _installedPackages.value = emptyList()
                _activePackage.value = null
                return@launch
            }
            _installedPackages.value = state.installedPackages
            _activePackage.value = state.activePackage
            state.activePackage?.let(::pkgToFaceId)?.let { noteWorn(it) }
        }
    }

    /**
     * Single-tap uninstall of [face] from the watch, then reconcile the badge state with truth.
     * A genuine failure (unreachable watch, WFP error) surfaces in [uninstallError] — it used to
     * end silently, so the spinner just stopped and the badge stayed with no explanation.
     */
    fun uninstallFace(face: Face) {
        if (_uninstallingFaceId.value != null) return // one uninstall at a time
        // The package that is really on the watch: each look has its own.
        val installed = _installedPackages.value.firstOrNull { pkgToFaceId(it) == face.id } ?: face.packageName
        _uninstallingFaceId.value = face.id
        _uninstallError.value = null
        viewModelScope.launch {
            try {
                when (watchBridge.uninstallFace(installed)) {
                    WatchFaceUninstallResult.REMOVED -> {
                        // Optimistic clear for instant feedback; refreshInstalledState() reconciles below.
                        _installedPackages.value = _installedPackages.value - installed
                        if (_activePackage.value == installed) _activePackage.value = null
                    }
                    // Already gone (removed on the watch): not an error — the refresh below is truth.
                    WatchFaceUninstallResult.NOT_FOUND -> Unit
                    WatchFaceUninstallResult.FAILED ->
                        _uninstallError.value =
                            "It did not work. Keep your watch near and try again."
                }
            } finally {
                _uninstallingFaceId.value = null
                refreshInstalledState()
            }
        }
    }

    /** The snackbar has been shown — don't repeat it on the next recomposition. */
    fun clearUninstallError() {
        _uninstallError.value = null
    }

    fun retryPush() {
        _pushingFace.value?.let { startPush(it, _pushingChoices.value) }
    }

    /**
     * Close the sheet. The transfer itself is deliberately NOT cancelled — it completes on the watch
     * (the phone cannot stop it) and its result still reconciles the badges; bumping the token is
     * enough to stop it repainting a sheet the user has dismissed.
     */
    fun dismissPush() {
        pushToken++
        // The first face is on the wrist: now, and only one time, the question about the counting.
        if ((_pushStatus.value as? PushStatus.Done)?.needsActivation == false && share.value == null && _grown.value == true) _asking.value = _pushingFace.value
        _pushingFace.value = null
        _pushStatus.value = PushStatus.Idle
    }

    private companion object {
        const val EMPTY_PROBES_BEFORE_NONE = 2

        /** After this long nobody waits for the Play Store of the watch any more: the page begins again. */
        const val INSTALL_LASTS_MS = 20 * 60_000L

        const val PROBE_SETTLE_MS = 2_500L
        const val PROBE_AGAIN_MS = 1_500L

        /** Unanswered query-state RPCs before the Setup screen stops waiting and lets the user on. */
        const val QUERY_MISSES_BEFORE_ASSUME_OK = 2
    }
}
