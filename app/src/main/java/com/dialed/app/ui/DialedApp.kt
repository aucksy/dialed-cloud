@file:OptIn(ExperimentalSharedTransitionApi::class)

package com.dialed.app.ui

import android.provider.Settings
import androidx.activity.compose.BackHandler
import androidx.activity.compose.LocalActivity
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.ExperimentalSharedTransitionApi
import androidx.compose.animation.SharedTransitionLayout
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialed.app.MainViewModel
import com.dialed.app.Wish
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Find
import com.dialed.app.model.WatchConnection
import com.dialed.app.shop.Payment
import com.dialed.app.shop.TestMode
import com.dialed.app.shop.Rights
import com.dialed.app.transport.WatchSetupState
import com.dialed.app.ui.about.MoreScreen
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.live.rememberLean
import com.dialed.app.ui.parts.Flight
import com.dialed.app.ui.parts.LocalFlight
import com.dialed.app.ui.home.FindSheet
import com.dialed.app.ui.home.HomeScreen
import com.dialed.app.data.Start
import com.dialed.app.ui.home.WallScreen
import com.dialed.app.ui.home.traysOf
import com.dialed.app.ui.parts.Hearts
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.LocalTouch
import com.dialed.app.ui.parts.PhoneMotor
import com.dialed.app.ui.parts.Touch
import com.dialed.app.ui.parts.onlyRealTaps
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.setup.SetupScreen
import com.dialed.app.ui.share.AskScreen
import com.dialed.app.ui.setup.WelcomeScreen
import com.dialed.app.ui.setup.firstChoice
import com.dialed.app.ui.shop.ShopScreen
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.StageScreen
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.studio.StudioScreen
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.wear.HandOver

/** [depth]: a page that lies deeper comes up from below, and going back lets it sink again. */
private enum class Place(val depth: Int) { WELCOME(0), HOME(1), WALL(2), STAGE(3), STUDIO(4), SETUP(5), MORE(5) }

@Composable
fun DialedApp(model: MainViewModel) {
    val start = model.start.collectAsStateWithLifecycle().value
    if (start == null) { Box(Modifier.fillMaxSize().background(Room.Black)); return }
    val context = LocalContext.current
    val calm = remember { Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f }
    val window = LocalWindowInfo.current.containerSize
    val view = LocalView.current
    val hand = remember(view) { Touch(PhoneMotor(view)) }
    val feels by model.feels.collectAsStateWithLifecycle()
    SideEffect { hand.on = feels }
    CompositionLocalProvider(LocalTouch provides hand, LocalShelf provides model.shelf, LocalStill provides calm, LocalWide provides (window.width > window.height)) {
        Rooms(model, start)
    }
}

@Composable
private fun Rooms(model: MainViewModel, start: Start) {
    val faces = model.faces
    val lean = rememberLean()
    val hand = rememberTouch()
    val looks by model.looks.collectAsStateWithLifecycle()
    val worn by model.wornLook.collectAsStateWithLifecycle()
    val status by model.watchStatus.collectAsStateWithLifecycle()
    val declined by model.setActiveDeclined.collectAsStateWithLifecycle()
    val ever by model.ever.collectAsStateWithLifecycle()
    val wrist = remember(status, worn, ever) { Wrist(status, worn, ever) }
    val rights by model.rights.collectAsStateWithLifecycle()
    val counter by model.counter.collectAsStateWithLifecycle()
    val locks = remember(rights, counter) { Locks(rights ?: Rights(), counter) }
    val wish by model.wish.collectAsStateWithLifecycle()
    val payment by model.payment.collectAsStateWithLifecycle()
    val knock by model.knock.collectAsStateWithLifecycle()
    val since by model.since.collectAsStateWithLifecycle()
    val activity = LocalActivity.current
    val met by model.met.collectAsStateWithLifecycle()
    val unfinished = when (status.connection) {
        WatchConnection.APP_MISSING, WatchConnection.NEEDS_SETUP -> true
        WatchConnection.DISCONNECTED -> met == false // a watch that was ready before is only away
        else -> false
    }

    val given by model.hearts.collectAsStateWithLifecycle()
    val hearts = remember(given) { Hearts(given, model::heart) }

    // The first page has two views: the wall of all faces, and the collections. The app keeps the one that was used last.
    var wall by rememberSaveable { mutableStateOf(start.wall) }
    var place by rememberSaveable { mutableStateOf(if (!start.welcomed) Place.WELCOME else if (start.wall) Place.WALL else Place.HOME) }
    // What the person looks for: a colour, or only the free faces. Both views show only what fits, and the stage goes through it too.
    var find by rememberSaveable(stateSaver = Saver<Find, String>({ it.save() }, { Find.read(it) })) { mutableStateOf(Find()) }
    var finding by rememberSaveable { mutableStateOf(false) }
    val shown = find.faces
    val first = if (wall && (!find.on || find.wall)) Place.WALL else Place.HOME
    val last = remember { arrayOf(start.faceId) }
    // For each search its own pager: the same number is another face then. It begins at the face they saw last, when that one fits.
    val pager = key(find) { rememberPagerState(shown.indexOfFirst { it.id == last[0] }.coerceAtLeast(0)) { shown.size } }
    val face = shown[pager.currentPage.coerceIn(shown.indices)]
    SideEffect { last[0] = face.id }
    // A colour that the person looks for dresses the faces in it, until they pick another look themselves.
    var picked by remember(find) { mutableStateOf(emptyMap<String, Map<String, String>>()) }
    val dressed = remember(looks, find, picked) { looks + find.looks + picked }
    val lookOf = { f: Face -> dressed[f.id].orEmpty() }
    val setLook = { f: Face, l: Map<String, String> -> if (find.on) picked = picked + (f.id to l); model.setLook(f, l); Unit }

    // The person may have changed the face, or the watch itself, while the app was away.
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { model.refreshWatchSetup(); model.backInShop(); model.tell() }
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) { model.tell() }
    LaunchedEffect(activity) { activity?.let(model::checkAge) }
    LaunchedEffect(pager) { snapshotFlow { pager.settledPage }.collect { if (place != Place.WELCOME) shown.getOrNull(it)?.let(model::remember) } }

    // Setup and "More" are reached from more than one page, and go back to where the person was.
    var behind by rememberSaveable { mutableStateOf(first) }
    val visit = { to: Place -> if (place != to) { if (place != Place.SETUP && place != Place.MORE) behind = place; model.forgetKnock(); model.forgetRestored(); place = to } }
    // The face that waits for the watch app: it can go as soon as the watch is ready.
    var next by rememberSaveable { mutableStateOf<String?>(null) }
    // A new person is led to their first face; so is one who comes to a setup that has not ended.
    var guide by rememberSaveable { mutableStateOf(false) }
    val list = rememberLazyListState()
    // Which watch each tray of the first page shows.
    val spots = remember(find) { HashMap<String, Int>() }
    var fromHearts by rememberSaveable { mutableStateOf(false) }
    // The first page turns to the face they come back from, so that the watch can fly home.
    val turnHome = { f: Face ->
        val trays = traysOf(hearts, find)
        val g = trays[0].takeIf { fromHearts && f in it.faces } ?: trays.first { it.group.id == FaceCatalog.groupOf(f).id }
        spots[g.group.id] = g.faces.indexOf(f)
        val seen = list.layoutInfo.run { visibleItemsInfo.any { it.key == g.group.id && it.offset >= viewportStartOffset && it.offset + it.size <= viewportEndOffset } }
        if (!seen) list.requestScrollToItem(trays.indexOf(g) + if (unfinished || status.old) 1 else 0)
    }
    val back = {
        if (place == Place.SETUP) { guide = false; model.welcomed() }
        place = when (place) {
            Place.STUDIO -> Place.STAGE
            Place.SETUP, Place.MORE -> behind
            Place.STAGE -> { if (first == Place.HOME) turnHome(face); first }
            else -> first
        }
    }
    BackHandler(place != first && place != Place.WELCOME) { back() }
    val open = { f: Face -> pager.requestScrollToPage(shown.indexOf(f)); fromHearts = false; place = Place.STAGE }
    val show = { all: Boolean -> if (!all) turnHome(face) else if (find.on && !find.wall) find = Find() /* too few for a wall: then really all */; wall = all; model.setWall(all); place = if (all) Place.WALL else Place.HOME }

    val search = { f: Find -> if (f != find) { if (f.on) last[0] = f.faces[0].id /* a new colour begins with its star */
        find = f; list.requestScrollToItem(0)
        if (place == Place.WALL || place == Place.HOME) place = if (wall && (!f.on || f.wall)) Place.WALL else Place.HOME // two faces are no wall
    } }
    BackHandler(find.on && !finding && place == first) { search(Find()) }

    val wear = { f: Face ->
        when {
            locks.rights.has(f).not() -> model.openShop(Wish(FaceCatalog.groupOf(f), f))
            status.connection == WatchConnection.APP_MISSING -> { next = f.id; visit(Place.SETUP) }
            else -> { model.forgetKnock(); model.startPush(f, lookOf(f)) }
        }
    }
    // Paid for a face they wanted to wear: it goes to the watch now. When the watch is not ready, the shop says "unlocked" and
    // nothing else happens: a page about the watch looked as if the payment had failed.
    var won by rememberSaveable { mutableStateOf<String?>(null) }
    LaunchedEffect(payment, rights) {
        val f = wish?.face
        val done = payment as? Payment.Done ?: return@LaunchedEffect
        if (f != null && rights?.has(f) == true && status.connection == WatchConnection.CONNECTED) {
            won = FaceCatalog.groups.firstOrNull { it.id == done.product }?.let { "${it.name}: unlocked" } ?: "Everything is unlocked"
            model.closeShop(); wear(f)
        }
    }

    val still = LocalStill.current
    val going by model.pushingFace.collectAsStateWithLifecycle()
    val asking by model.asking.collectAsStateWithLifecycle()
    // While a face goes to the watch, a screen reader must not find the rooms behind that page.
    SharedTransitionLayout(Modifier.background(Room.Black).onlyRealTaps().then(if (going != null || wish != null || asking != null || finding) Modifier.clearAndSetSemantics { } else Modifier)) {
        AnimatedContent(place, transitionSpec = {
            val on = targetState.depth > initialState.depth
            (fadeIn(tween(380)) + scaleIn(tween(520, easing = Motion.Out), if (on) 0.94f else 1.05f)) togetherWith (fadeOut(tween(220)) + scaleOut(tween(320, easing = Motion.Out), if (on) 1.05f else 0.95f))
        }, label = "place") { here ->
            val flight = if (still) null else Flight(this@SharedTransitionLayout, this)
            CompositionLocalProvider(LocalFlight provides flight) {
                when (here) {
                    Place.WELCOME -> WelcomeScreen(FaceCatalog.first, lean) { model.forgetKnock(); guide = true; behind = first; place = Place.SETUP }
                    Place.STAGE -> StageScreen(
                        shown, pager, dressed, wrist, locks, lean,
                        onLook = setLook,
                        onWear = wear,
                        onStudio = { place = Place.STUDIO },
                        onBack = back,
                        onMore = { visit(Place.MORE) },
                        onSetup = { visit(Place.SETUP) },
                        hearts = hearts,
                    )
                    Place.HOME -> HomeScreen(
                        dressed, wrist, locks, lean, list = list,
                        onFace = open,
                        onGroup = { model.openShop(Wish(it)) },
                        onEverything = { model.openShop(Wish(null)) },
                        onMore = { visit(Place.MORE) },
                        onSetup = { visit(Place.SETUP) }, unfinished = unfinished, since = since,
                        spots = spots, onWall = { show(true) }, hearts = hearts, onHeartFace = { open(it); fromHearts = true },
                        knock = knock, onUpdate = { model.updateWatch() },
                        offer = !model.offerClosed.collectAsStateWithLifecycle().value, onOfferClosed = model::closeOffer,
                        find = find, onFind = { finding = true }, onClear = { search(Find()) },
                    )
                    // It opens on the face they looked at last, and rests on the one they come back from.
                    Place.WALL -> WallScreen(
                        shown, dressed, wrist, locks, lean, start = face,
                        onRest = { if (place == Place.WALL) { pager.requestScrollToPage(shown.indexOf(it)); model.remember(it) } },
                        onFace = open,
                        onGroups = { show(false) },
                        onMore = { visit(Place.MORE) },
                        onSetup = { visit(Place.SETUP) }, unfinished = unfinished, since = since, knock = knock, onUpdate = { model.updateWatch() },
                        find = find, onFind = { finding = true }, onClear = { search(Find()) },
                    )
                    Place.STUDIO -> StudioScreen(face, lookOf(face), wrist, locks, lean, { setLook(face, it) }, { wear(face) }, back)
                    Place.SETUP -> {
                        val setup by model.watchSetup.collectAsStateWithLifecycle()
                        // What was opened on the watch belongs to the step before.
                        LaunchedEffect(setup.state) {
                            model.forgetKnock()
                            if (setup.state == WatchSetupState.WATCH_APP_MISSING || setup.state == WatchSetupState.OPEN_ON_WATCH) guide = true
                        }
                        SetupScreen(
                            FaceCatalog.first, setup, declined, lean,
                            onRefresh = model::refreshWatchSetup, onDone = { next = null; back() }, onBack = { next = null; back() },
                            knock = knock, onInstall = { model.installOnWatch() }, onOpenWatch = { model.openOnWatch() },
                            next = faces.firstOrNull { it.id == next }, onNext = { next = null; back(); wear(it) },
                            guide = guide, choice = firstChoice(faces), since = since,
                        )
                    }
                    Place.MORE -> MoreScreen(
                        wrist, FaceCatalog.every.firstOrNull { it.id == worn?.faceId }?.name,
                        removing = model.uninstallingFaceId.collectAsStateWithLifecycle().value != null,
                        problem = model.uninstallError.collectAsStateWithLifecycle().value,
                        rights = locks.rights, restored = model.restored.collectAsStateWithLifecycle().value,
                        onSetup = { visit(Place.SETUP) }, knock = knock, onUpdate = { model.updateWatch() },
                        onShop = { model.openShop(Wish(null)) },
                        onRestore = model::restore,
                        onRemove = { FaceCatalog.every.firstOrNull { it.id == worn?.faceId }?.let(model::uninstallFace) },
                        onBack = { model.clearUninstallError(); back() },
                        test = model.test.collectAsStateWithLifecycle().value, onCode = model::openTest, onTest = model::setTest,
                        onAgain = { place = Place.WELCOME },
                        opened = model.code.collectAsStateWithLifecycle().value, onEnter = model::enterCode, onEnd = model::endCode,
                        feels = model.feels.collectAsStateWithLifecycle().value, onFeels = { hand.on = it; model.setFeels(it) },
                        share = model.share.collectAsStateWithLifecycle().value == true, onShare = model::setShare,
                        counts = model.grown.collectAsStateWithLifecycle().value != false,
                    )
                }
            }
        }
    }

    AnimatedVisibility(finding, enter = fadeIn(tween(220)) + slideInVertically(tween(380, easing = Motion.Out)) { it / 6 }, exit = fadeOut(tween(200)) + slideOutVertically(tween(240)) { it / 8 }) {
        FindSheet(find, search) { finding = false }
    }

    AnimatedContent(wish, transitionSpec = { (fadeIn(tween(320)) + scaleIn(tween(420), 0.96f)) togetherWith fadeOut(tween(240)) using null }, label = "shop") { w ->
        if (w != null) ShopScreen(
            w, looks, wrist, locks, payment, lean,
            onBuy = { product -> activity?.let { model.buy(it, product) } },
            onAgain = { model.refreshShop() },
            onClose = model::closeShop,
            onGift = if (TestMode.HERE) model::gift else null,
        )
    }

    AnimatedContent(asking, transitionSpec = { fadeIn(tween(320)) togetherWith fadeOut(tween(240)) using null }, label = "ask") { f ->
        if (f != null) AskScreen(f, lookOf(f), lean, onYes = { model.setShare(true) }, onNo = { model.setShare(false) })
    }

    val look by model.pushingChoices.collectAsStateWithLifecycle()
    val news by model.pushStatus.collectAsStateWithLifecycle()
    // It fades and does not grow: a page that grows shows a strip of the page behind it at the edges. The watch on it rises by itself.
    AnimatedContent(going, transitionSpec = { fadeIn(tween(320)) togetherWith fadeOut(tween(240)) using null }, label = "handover") { it ->
        if (it != null) HandOver(
            it, look, news, status.deviceName, declined, lean,
            onRetry = model::retryPush,
            onSetup = { won = null; model.dismissPush(); visit(Place.SETUP) },
            onClose = { won = null; model.dismissPush() },
            knock = knock, onOpenWatch = { model.openOnWatch() }, ever = ever, won = won,
        )
    }
}
