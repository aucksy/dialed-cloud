package com.dialed.app.ui

import android.app.Application
import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.pager.PagerState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshots.Snapshot
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.click
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onLast
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.platform.ViewRootForTest
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipe
import androidx.compose.ui.test.swipeLeft
import androidx.compose.ui.test.swipeUp
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import com.dialed.app.Knock
import com.dialed.app.Wish
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.model.WatchConnection
import com.dialed.app.model.WatchStatus
import com.dialed.app.shop.ALL
import com.dialed.app.shop.Counter
import com.dialed.app.shop.EVERYTHING
import com.dialed.app.shop.Payment
import com.dialed.app.shop.Rights
import com.dialed.app.shop.TestMode
import com.dialed.app.transport.PushStatus
import com.dialed.app.transport.WatchSetup
import com.dialed.app.transport.WatchSetupState
import com.dialed.app.ui.about.MoreScreen
import com.dialed.app.ui.live.FaceBox
import com.dialed.app.ui.live.LocalNow
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.live.Shelf
import com.dialed.app.catalog.Find
import com.dialed.app.catalog.Shade
import com.dialed.app.ui.home.FindSheet
import com.dialed.app.ui.home.HomeScreen
import com.dialed.app.ui.home.WallScreen
import com.dialed.app.ui.home.Tiles
import com.dialed.app.ui.parts.onlyRealTaps
import com.dialed.app.ui.setup.BEST
import com.dialed.app.ui.setup.Choose
import com.dialed.app.ui.setup.SetupScreen
import com.dialed.app.ui.setup.WelcomeScreen
import com.dialed.app.ui.setup.firstChoice
import com.dialed.app.ui.share.AskScreen
import com.dialed.app.ui.shop.ShopScreen
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.StageScreen
import com.dialed.app.ui.stage.WearButton
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.studio.StudioScreen
import com.dialed.app.ui.theme.RoomTheme
import com.dialed.app.ui.wear.HandOver
import com.dialed.app.wardrobe.WornLook
import com.dialed.player.FolderFaceSource
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import com.dialed.app.ui.live.LiveFace
import com.dialed.app.shop.GOODS
import com.dialed.app.ui.parts.Feel
import com.dialed.app.ui.parts.Hearts
import com.dialed.app.ui.parts.LocalTouch
import com.dialed.app.ui.parts.Touch
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.Calendar
import kotlin.math.sqrt

/** Draws every screen of the app with the real faces, and keeps the pictures in build/screens for people to look at. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = Application::class, qualifiers = PHONE)
class ScreensTest {
    @get:Rule val rule = createComposeRule()

    private val faces = FaceCatalog.faces
    private val out = File(System.getProperty("screens.out")!!).apply { mkdirs() }
    private val pixel = Wrist(WatchStatus(WatchConnection.CONNECTED, "Pixel Watch 4"), WornLook("lucent_abyss", mapOf("tone" to "0", "lume" to "0")), setOf("lucent_abyss", "lucent_soleil", "lucent_selene", "lucent_zip", "lucent_swirl"))
    private val looks = mapOf("lucent_gt" to mapOf("tone" to "2"), "lucent_pulse" to mapOf("effort" to "FALSE", "look" to "1"))

    private val groups = FaceCatalog.groups
    private val prices = TestMode.EXAMPLES
    private val rupees = Counter(Counter.State.OPEN, GOODS.associateWith { if (it == ALL) "₹1,349.00" else "₹1,149.00" })
    private val india = Counter(Counter.State.OPEN, GOODS.associateWith { if (it == ALL) "₹299.00" else "₹79.00" }, sums = GOODS.associateWith { if (it == ALL) 299_000_000L else 79_000_000L })
    private val given = Hearts(listOf("lucent_gt", "lucent_abyss", "lucent_zip", "lucent_swirl", "lucent_garden"))
    private val shut = Locks(Rights(), prices)
    private val all = Locks(Rights(setOf(EVERYTHING)), prices)
    private fun the(key: String) = faces.first { it.id == "lucent_$key" }

    /** [key], or [instead] when the app hides the faces that wait (HIDE_WAITING). */
    private fun or(key: String, instead: String) = if (faces.any { it.id == "lucent_$key" }) key else instead

    private object Folders : FaceBox {
        private val root = File(System.getProperty("faces.root")!!)
        private val line = File(System.getProperty("line.json")!!).readText()
        private fun key(face: Face) = face.id.substringAfter('_')
        private val folders = root.list()!!.associateBy { it.lowercase() }
        override fun source(face: Face) = FolderFaceSource(File(root, "${folders.getValue("lucent-${key(face)}")}/app/src/main/res"))
        override fun travels(face: Face): Set<String> =
            Regex("\"(\\w+)\"").findAll(Regex("\"${key(face)}\":\\s*\\[([^]]*)]").find(line)!!.groupValues[1]).map { it.groupValues[1] }.toSet()
    }

    private val shelf = Shelf(Folders, CoroutineScope(Dispatchers.Unconfined), Dispatchers.Unconfined, Dispatchers.Unconfined)
    private val noon = Calendar.getInstance().apply { set(2026, Calendar.JUNE, 17, 10, 8, 36); set(Calendar.MILLISECOND, 0) }.timeInMillis

    /** Shows [count] pages one after the other and takes a picture of each. */
    private fun shots(names: List<String>, font: Float = 1f, page: @Composable (Int) -> Unit) {
        var at by mutableIntStateOf(0)
        lateinit var view: View
        rule.setContent {
            view = LocalView.current
            val c = LocalConfiguration.current
            CompositionLocalProvider(
                LocalShelf provides shelf, LocalStill provides true, LocalNow provides { noon },
                LocalWide provides (c.screenWidthDp > c.screenHeightDp), LocalDensity provides Density(LocalDensity.current.density, font),
            ) { RoomTheme { key(at) { page(at) } } }
        }
        names.forEachIndexed { i, n ->
            rule.runOnIdle { at = i }
            rule.mainClock.advanceTimeBy(2_000)
            rule.waitForIdle()
            keep(view, n)
        }
    }

    private fun keep(view: View, name: String) {
        // Not captureToImage: that waits for a real screen to draw, and there is none.
        val b = rule.runOnIdle { Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888).also { view.draw(Canvas(it)) } }
        File(out, "$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }

    @Composable private fun Stage(i: Int, wrist: Wrist = pixel, locks: Locks = all) =
        StageScreen(faces, rememberPagerState(i) { faces.size }, looks, wrist, locks, null, { _, _ -> }, {}, {}, {}, {}, {})

    @Composable private fun Studio(key: String, locks: Locks = all) = StudioScreen(the(key), looks[the(key).id].orEmpty(), pixel, locks, null, {}, {}, {})

    @Test fun stage() = shots(faces.map { "stage-${it.id.substringAfter('_')}" }) { Stage(it) }
    @Test fun studio() = listOf("soleil", or("overprint", "paper"), "gt", or("pulse", "pebbles"), "garden", "theatre", "cablecar", "zip", "swirl").let { l -> shots(l.map { "studio-$it" }) { Studio(l[it], if (it == 1) shut else all) } }
    /** For the pictures of the store page (docs/store): the first page with only the faces that the owner loves or likes (docs/VERDICTS.md), and one face with its colours. Sharper than the other pictures. */
    @Test @Config(qualifiers = "w412dp-h892dp-480dpi") fun store() {
        val away = "sextant sector dome openwork holo fluff duck bubble eclipse iris giant plasma medusa marble disco sequin columns loop firstsnow beach city planets dominoes wheels hourglass radio mixer pulse pace meter orbit cockpit kintsugi shutter water overprint".split(' ').map { "lucent_$it" }
        val shown = faces.filter { it.id !in away }; check(FaceCatalog.every.count { it.id in away } == away.size) { "a name in the list is wrong" } // some of them may be hidden already
        val inTheMiddle = listOf("aperture" to 7, "aperture" to 11, "aperture" to 23, "soleil" to 7, "soleil" to 11, "tourbillon" to 7)
        shots(inTheMiddle.map { "store-wall-${it.first}-${it.second}" } + "store-studio-gt-3") {
            if (it < inTheMiddle.size) WallScreen(shown, looks, pixel, all, null, the(inTheMiddle[it].first), {}, {}, {}, kotlin.random.Random(inTheMiddle[it].second)) else StudioScreen(the("gt"), mapOf("tone" to "3"), pixel, all, null, {}, {}, {})
        }
    }
    @Test fun locked() = shots(listOf("stage-locked", "stage-free", "stage-locked-noprice", "stage-heart-india")) {
        if (it == 3) StageScreen(faces, rememberPagerState(faces.indexOf(the("tourbillon"))) { faces.size }, looks, pixel, Locks(Rights(), india), null, { _, _ -> }, {}, {}, {}, {}, {}, hearts = given)
        else Stage(if (it == 1) faces.indexOf(the("harbor")) else faces.indexOf(the("selene")), locks = if (it == 2) Locks() else shut)
    }

    @Composable private fun Home(locks: Locks, wrist: Wrist = pixel, down: Int = 0, hearts: Hearts = Hearts()) =
        HomeScreen(looks, wrist, locks, null, {}, {}, {}, {}, {}, rememberLazyListState(down), hearts = hearts)

    /** A new person: the face of the setup and one more. */
    private val early = pixel.copy(ever = setOf("lucent_soleil", "lucent_abyss"))

    private val behind = Wrist(WatchStatus(WatchConnection.CONNECTED, "Pixel Watch 4", old = true))

    /** A watch with an older Dialed: one card, one tap, and it opens nothing by itself. */
    @Test fun touchOnTheUpdate() {
        var taps = 0
        alone { HomeScreen(looks, behind, shut, null, {}, {}, {}, {}, {}, onUpdate = { taps++ }) }
        rule.waitForIdle()
        assertEquals(0, taps)
        rule.onNodeWithText("Open it on my watch").performClick()
        assertEquals(1, taps)
    }

    @Test fun home() = shots(listOf("home-1", "home-2", "home-3", "home-closed", "home-yours", "home-yours-end", "home-4", "home-5", "home-turned", "home-hearts", "home-hearts-india", "home-hearts-yours", "home-old-watch", "home-update", "home-update-opened", "home-update-no", "more-update", "home-early", "home-early-india", "home-offer-closed")) {  // [down] is a place on the page, the groups follow the news
        when (it) {
            0 -> Home(shut); 1 -> Home(shut, down = 2); 2 -> Home(shut, down = 4); 3 -> Home(Locks(), Wrist())
            4 -> Home(Locks(Rights(setOf("group_flowers")), prices)); 5 -> Home(all, down = 14); 6 -> Home(shut, down = 6); 7 -> Home(shut, down = 9)
            9 -> Home(shut, hearts = given); 10 -> Home(Locks(Rights(), india), down = 1, hearts = given); 11 -> Home(all, hearts = Hearts(listOf("lucent_abyss")))
            12 -> Home(shut, Wrist(WatchStatus(WatchConnection.UNSUPPORTED, "Pixel Watch")))
            13, 14, 15 -> HomeScreen(looks, behind, shut, null, {}, {}, {}, {}, {}, knock = listOf(Knock.NONE, Knock.OPENED, Knock.NO_ANSWER)[it - 13])
            17 -> Home(shut, early); 18 -> Home(Locks(Rights(), india), early, hearts = given); 19 -> HomeScreen(looks, pixel, shut, null, {}, {}, {}, {}, {}, offer = false)
            16 -> MoreScreen(behind, "Soleil", false, null, Rights(), null, {}, {}, {}, {}, {})
            else -> HomeScreen(looks, pixel, shut, null, {}, {}, {}, {}, {}, spots = hashMapOf("group_classics" to 3, "group_dark" to 7))
        }
    }

    /** Parts for the film on the store page: the first page as one long picture, one face in its four colours, and that face on its way to the watch. */
    @Test @Config(qualifiers = "w412dp-h2600dp-port-xhdpi") fun filmHome() = shots(listOf("film-home")) { Home(all, film) }
    @Test fun filmLooks() = shots(List(4) { "film-look-$it" } + listOf("film-send", "film-done")) {
        val look = mapOf("tone" to "${listOf(0, 2, 3, 0).getOrElse(it) { 0 }}") // it ends with the look that the watch in the film wears
        if (it < 4) StudioScreen(the("gt"), look, film, all, null, {}, {}, {})
        else HandOver(the("gt"), look, news.first { n -> n.first == if (it == 4) "sending" else "done" }.second, null, false, null, {}, {}, {}, ever = setOf("lucent_gt"))
    }

    /** For films: no maker's name, no numbers of faces. */
    private val film = Wrist(WatchStatus(WatchConnection.CONNECTED, "Your watch"))

    /** The way in for a new person ends with a free face; until it has ended, the first page says what is left. */
    @Test fun firstSetup() = shots(listOf("setup-first", "setup-first-horizon", "home-unfinished", "home-unfinished-watch", "more-code", "shop-empty", "home-waiting")) {
        when (it) {
            0 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.READY, "Pixel Watch 4"), false, null, {}, {}, {}, guide = true, choice = free)
            1 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.READY, "Pixel Watch 4"), false, null, {}, {}, {}, guide = true, choice = free.drop(1))
            2 -> HomeScreen(looks, Wrist(WatchStatus(WatchConnection.APP_MISSING, "Pixel Watch 4")), shut, null, {}, {}, {}, {}, {}, unfinished = true)
            3 -> HomeScreen(looks, Wrist(), shut, null, {}, {}, {}, {}, {}, unfinished = true)
            4 -> MoreScreen(pixel, "Soleil", false, null, Rights(setOf(EVERYTHING)), null, {}, {}, {}, {}, {}, opened = true)
            5 -> Shop(Wish(groups[1], the("gt")), locks = Locks(Rights(), Counter(Counter.State.EMPTY)))
            else -> HomeScreen(looks, Wrist(WatchStatus(WatchConnection.APP_MISSING, "Pixel Watch 4")), shut, null, {}, {}, {}, {}, {}, unfinished = true, since = SystemClock.elapsedRealtime() - 42_000)
        }
    }

    /** The last step sends the face that was picked, and not another one. */
    @Test fun touchOnTheFirstFace() {
        free.forEach(shelf::put)
        val sent = mutableListOf<String>()
        alone { SetupScreen(faces[0], WatchSetup(WatchSetupState.READY, "Pixel Watch 4"), false, null, {}, {}, {}, onNext = { sent += it.name }, guide = true, choice = free) }
        rule.onNodeWithText("Put Night Watch on my watch").assertExists()
        rule.onNodeWithText("All\u00A0sixteen\u00A0are\u00A0free", substring = true).assertExists()
        rule.onNodeWithText("Look at all faces first").assertExists()
        rule.onNodeWithText("1 of 16").assertDoesNotExist() // it is one word for a voice, not a row of letters
        rule.onNodeWithContentDescription("1 of 16").assertExists()
        rule.onNodeWithContentDescription("${free[1].name}, ", substring = true).performClick() // the one at the side comes to the middle
        rule.waitForIdle()
        rule.onNodeWithText("Put ${free[1].name} on my watch").assertExists()
        repeat(15) { rule.onRoot().performTouchInput { swipe(Offset(right * 0.7f, bottom * 0.45f), Offset(right * 0.3f, bottom * 0.45f), 200) }; rule.waitForIdle() }
        rule.onNodeWithText("Put Soleil on my watch").performClick() // on the watch already since the setup, so it comes last
        assertEquals(listOf("Soleil"), sent)
    }

    private val free = firstChoice(faces)

    /** The page with the free faces. */
    @Composable private fun Pick(at: Int, declined: Boolean = false) = Choose(free, "Pixel Watch 4", declined, 4, null, {}, {}, {}, start = at)

    @Test fun choose() = shots(listOf("choose-first", "choose-middle", "choose-last", "choose-declined")) { Pick(listOf(0, 5, 15, 2)[it], it == 3) }
    @Test @Config(qualifiers = SMALL) fun chooseSmall() = shots(listOf("small-choose", "small-choose-last", "small-choose-declined")) { Pick(listOf(1, 15, 2)[it], it == 2) }
    @Test @Config(qualifiers = LAND) fun chooseWide() = shots(listOf("land-choose", "land-choose-last", "land-choose-declined")) { Pick(listOf(1, 15, 2)[it], it == 2) }
    @Test fun chooseLarge() = shots(listOf("text-choose", "text-choose-last", "text-choose-declined"), 1.5f) { Pick(listOf(1, 15, 2)[it], it == 2) }
    @Test @Config(qualifiers = SMALL) fun chooseSmallLarge() = shots(listOf("small-text-choose", "small-text-wait", "small-text-ask"), 1.5f) { when (it) { 0 -> Pick(5); 1 -> Waits(); else -> Ask() } }

    @Composable private fun Waits(state: WatchSetupState = WatchSetupState.WATCH_APP_MISSING, knock: Knock = Knock.OPENED, name: String = "Pixel Watch 4") =
        SetupScreen(faces[0], WatchSetup(state, name), false, null, {}, {}, {}, knock, since = SystemClock.elapsedRealtime() - 12_000)

    @Composable private fun Ask(onYes: () -> Unit = {}, onNo: () -> Unit = {}) = AskScreen(the("swirl"), emptyMap(), null, onYes, onNo)

    /** The app as it moves: the clock of the test runs, and pictures are taken on the way. */
    private fun film(page: @Composable () -> Unit): (Long, String?) -> Unit {
        lateinit var view: View
        rule.mainClock.autoAdvance = false
        rule.setContent {
            view = LocalView.current
            val c = LocalConfiguration.current
            CompositionLocalProvider(
                LocalShelf provides shelf, LocalStill provides false, LocalNow provides { noon + rule.mainClock.currentTime }, LocalWide provides (c.screenWidthDp > c.screenHeightDp),
            ) { RoomTheme { page() } }
        }
        rule.mainClock.advanceTimeByFrame()
        return { ms, name -> rule.mainClock.advanceTimeBy(ms); rule.waitForIdle(); if (name != null) keep(view, name) }
    }

    /** The show while they wait: the first face, the next one on its way, later ones, and the end of it. */
    @Test fun theShow() {
        var state by mutableStateOf(WatchSetupState.WATCH_APP_MISSING)
        val go = film { Waits(state) }
        go(1_500, "wait-1-first")
        go(560, null)
        for (i in 1..6) go(110, "wait-2-comes-$i")
        go(1_600, "wait-3-second")
        go(5_000, "wait-4-third"); go(5_000, "wait-5-fourth")
        rule.runOnUiThread { state = WatchSetupState.CHECKING; Snapshot.sendApplyNotifications() }
        go(1_300, "wait-6-cheer")
    }

    /** From the yes on the watch to the page with the faces: the ring closes, the page comes, the tray turns a little and comes back. */
    @Test fun theYes() {
        var state by mutableStateOf(WatchSetupState.OPEN_ON_WATCH)
        val go = film { SetupScreen(faces[0], WatchSetup(state, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED, guide = true, choice = free, since = SystemClock.elapsedRealtime() - 9_000) }
        go(3_600, "yes-1-asks")
        rule.runOnUiThread { state = WatchSetupState.READY; Snapshot.sendApplyNotifications() }
        go(1_200, "yes-2-ready"); go(750, "yes-3-changes"); go(500, "yes-4-tray"); go(1_000, "yes-5-turns"); go(1_800, "yes-6-rests")
        rule.onNodeWithText("Put Night Watch on my watch").assertExists()
    }

    private fun feeling(page: @Composable () -> Unit): Pair<ArrayList<Feel>, (Long, String?) -> Unit> {
        val felt = ArrayList<Feel>()
        val hand = Touch({ felt += it }) { rule.mainClock.currentTime }
        return felt to film { CompositionLocalProvider(LocalTouch provides hand) { page() } }
    }

    /** The wall: grains in any direction, a tick for each watch, a click when it stands, no end, and nothing while it stands. */
    @Test fun feelOfTheWall() {
        val (felt, go) = feeling { Wall("soleil") }
        go(1_500, null)
        assertEquals("a wall that stands is silent", emptyList<Feel>(), felt)
        val root = rule.onRoot()
        fun push(x: Float, y: Float) {
            root.performTouchInput { down(center) }
            repeat(24) { root.performTouchInput { moveBy(Offset(x * right / 24, y * bottom / 24)) }; go(32, null) }
        }
        push(-0.42f, 0f)
        assertTrue("under the finger: $felt", felt.count { it == Feel.GRAIN } >= 2 && Feel.TICK in felt)
        assertTrue("no click while the finger holds it: $felt", Feel.STEP !in felt)
        root.performTouchInput { up() }; go(3_000, null)
        assertEquals("a click when it stands: $felt", 1, felt.count { it == Feel.STEP })
        assertEquals(Feel.STEP, felt.last())
        felt.clear(); push(0f, 0.2f); root.performTouchInput { up() }; go(3_000, null)
        assertTrue("up and down as well: $felt", Feel.GRAIN in felt && felt.last() == Feel.STEP)
        // The wall has no end: after many pushes to one side there are still watches, and never a bump.
        repeat(14) { push(-0.45f, 0f); root.performTouchInput { up() }; go(1_500, null) }
        felt.clear(); push(-0.45f, 0f)
        assertTrue("there are always more: $felt", felt.count { it == Feel.GRAIN } >= 2 && Feel.TICK in felt)
        root.performTouchInput { up() }; go(3_000, null)
        assertEquals("and it comes to rest on a watch: $felt", Feel.STEP, felt.last())
        assertTrue("no bump: $felt", Feel.END !in felt)
    }

    /** The tray of the first face: it turns a little by itself without a sound, and then ticks and clicks under the finger. */
    @Test fun feelOfTheTray() {
        val (felt, go) = feeling { Pick(0) }
        go(4_000, null)
        assertEquals("by itself it is silent", emptyList<Feel>(), felt)
        val root = rule.onRoot()
        root.performTouchInput { down(Offset(right * 0.7f, bottom * 0.45f)) }
        repeat(12) { root.performTouchInput { moveBy(Offset(-right * 0.05f, 0f)) }; go(32, null) }
        root.performTouchInput { up() }; go(2_500, null)
        assertTrue("a watch that passes ticks and comes to rest: $felt", Feel.TICK in felt && felt.last() == Feel.STEP)
    }

    /** The question about the counting. */
    @Test fun ask() = shots(listOf("ask")) { Ask() }
    @Test @Config(qualifiers = SMALL) fun askSmall() = shots(listOf("small-ask", "small-setup-ready")) { if (it == 0) Ask() else Waits(WatchSetupState.READY, Knock.NONE) }
    @Test @Config(qualifiers = LAND) fun askWide() = shots(listOf("land-ask", "land-open")) { if (it == 0) Ask() else Waits(WatchSetupState.OPEN_ON_WATCH) }
    @Test fun askLarge() = shots(listOf("text-ask", "text-open"), 1.5f) { if (it == 0) Ask() else Waits(WatchSetupState.OPEN_ON_WATCH) }

    @Test @Config(qualifiers = "w412dp-h1500dp-port-xhdpi") fun moreWhole() = shots(listOf("more-share-off", "more-share-on")) {
        MoreScreen(pixel, "Soleil", false, null, Rights(), null, {}, {}, {}, {}, {}, share = it == 1)
    }

    /** Yes is yes, no is no, "back" is no, reading more is neither, and only the first answer counts. */
    @Test fun touchOnTheQuestion() {
        shelf.put(the("swirl"))
        val said = mutableListOf<String>()
        var turn by mutableIntStateOf(0)
        var back: androidx.activity.OnBackPressedDispatcher? = null
        lateinit var view: View
        alone { view = LocalView.current; back = androidx.activity.compose.LocalOnBackPressedDispatcherOwner.current?.onBackPressedDispatcher; key(turn) { Ask({ said += "yes" }, { said += "no" }) } }
        rule.onNodeWithText("Which faces do you love?").assertExists()
        assertEquals("nothing before a tap", emptyList<String>(), said)
        rule.onNodeWithText("Yes, share").performClick(); rule.onNodeWithText("No, thanks").performClick(); rule.runOnUiThread { back!!.onBackPressed() }
        rule.waitForIdle()
        assertEquals(listOf("yes"), said)
        rule.runOnIdle { turn = 1; said.clear() }
        rule.onNodeWithText("No, thanks").performClick(); rule.onNodeWithText("Yes, share").performClick()
        assertEquals(listOf("no"), said)
        rule.runOnIdle { turn = 2; said.clear() }
        rule.onNodeWithText("Read more about your privacy").performScrollTo().performClick(); rule.waitForIdle()
        rule.onNodeWithText("Yes, share").assertDoesNotExist()
        rule.waitUntil(10_000) { rule.onAllNodesWithText(" ", substring = true).fetchSemanticsNodes().isNotEmpty() } // the text comes from a file
        keep(view, "ask-privacy")
        rule.runOnUiThread { back!!.onBackPressed() }; rule.waitForIdle()
        assertEquals("from the text back to the question", emptyList<String>(), said)
        rule.onNodeWithText("Yes, share").assertExists()
        rule.runOnUiThread { back!!.onBackPressed() }; rule.waitForIdle()
        assertEquals(listOf("no"), said)
    }

    /** The show knows no two faces of one group after each other, and only faces that are there. */
    @Test fun theShowIsMixed() {
        assertTrue(BEST.size in 12..16)
        BEST.indices.forEach { i -> assertTrue(BEST[i].name, FaceCatalog.groupOf(BEST[i]) != FaceCatalog.groupOf(BEST[(i + 1) % BEST.size])) }
    }

    /** The line for testers is easy to see. A wrong code says so and opens nothing; seven taps on the version open nothing. */
    @Test fun touchOnTheTestCode() {
        val typed = mutableListOf<String>()
        alone { MoreScreen(pixel, null, false, null, Rights(), null, {}, {}, {}, {}, {}, onEnter = { typed += it; false }) }
        repeat(7) { rule.onNodeWithText("Dialed").performScrollTo().performClick() }
        rule.onNodeWithText("Test code").assertDoesNotExist()
        rule.onNodeWithText("Code").assertDoesNotExist()
        rule.onNodeWithText("I have a code").performScrollTo().performClick()
        rule.onNodeWithText("Code").performScrollTo().performTextInput("abc")
        rule.onNodeWithText("Open").performScrollTo().performClick()
        rule.onNodeWithText("This is not the code.").assertExists()
        assertEquals(listOf("abc"), typed)
    }

    /** A page of text can be read aloud: the part of Android that reads the screen gets the parts that show. */
    @Test fun theTermsCanBeReadAloud() {
        alone { MoreScreen(pixel, null, false, null, Rights(), null, {}, {}, {}, {}, {}) }
        rule.onNodeWithText("Terms").performScrollTo().performClick()
        rule.waitUntil(5_000) { rule.onAllNodesWithText("THE SHORT VERSION").fetchSemanticsNodes().isNotEmpty() }
        rule.waitForIdle()
        for (words in listOf("Terms", "These are the terms of Dialed", "THE SHORT VERSION", "You pay one time, and you may wear", "WHO SELLS")) {
            val node = rule.onNodeWithText(words, substring = true).fetchSemanticsNode()
            val reader = (node.root as ViewRootForTest).view.accessibilityNodeProvider
            val said = rule.runOnUiThread { reader.createAccessibilityNodeInfo(node.id) }
            assertTrue("$words: ${said?.text}", said?.text.toString().startsWith(words))
        }
    }

    @Composable private fun Wall(key: String, wrist: Wrist = pixel, onRest: (Face) -> Unit = {}, onFace: (Face) -> Unit = {}, random: kotlin.random.Random = kotlin.random.Random(7), unfinished: Boolean = false, onGroups: () -> Unit = {}, onSetup: () -> Unit = {}) =
        WallScreen(faces, looks, wrist, shut, null, the(key), onRest, onFace, onGroups, random, onSetup = onSetup, unfinished = unfinished)

    /** The newest faces where people meet them: on the wall, in their groups, on the stage, and in all their colours. */
    private val young = listOf("topplate", "seawindow", "silk", "library")
    @Composable private fun Newest(it: Int) = young.size.let { n -> the(young[if (it < 3 * n) it % n else it / 4 - 3 * n / 4]).let { f ->
        when (it / n) {
            0 -> Wall(f.id.substringAfter('_'))
            1 -> FaceCatalog.groupOf(f).let { g -> HomeScreen(looks, pixel, shut, null, {}, {}, {}, {}, {}, rememberLazyListState(groups.indexOf(g)), spots = hashMapOf(g.id to g.faces.indexOf(f))) }
            2 -> Stage(faces.indexOf(f))
            else -> StudioScreen(f, mapOf("look" to "${it % 4}"), pixel, all, null, {}, {}, {})
        }
    } }
    private val newest = young.map { "wall-$it" } + young.map { "group-$it" } + young.map { "stage-$it" } + young.flatMap { k -> List(4) { "studio-$k-$it" } }

    /** The whole first page with all sixteen groups, and the shop page of each group. */
    @Test @Config(qualifiers = "w412dp-h7200dp-port-hdpi") fun homeWhole() = shots(listOf("whole-home", "whole-home-mine")) { Home(if (it == 0) shut else all) }
    @Test fun everyShop() = shots(groups.map { "shop-of-${it.id.substringAfter('_')}" }) { Shop(Wish(groups[it])) }
    @Test fun newest() = shots(newest.map { "newest-$it" }) { Newest(it) }
    @Test @Config(qualifiers = SMALL) fun newestSmall() = shots(newest.map { "small-newest-$it" }) { Newest(it) }
    @Test @Config(qualifiers = LAND) fun newestWide() = shots(newest.map { "land-newest-$it" }) { Newest(it) }
    @Test fun newestLarge() = shots(newest.take(3 * young.size + 1).map { "text-newest-$it" }, 1.5f) { Newest(it) }

    @Test fun wall() = shots(listOf("wall-soleil", "wall-new", "wall-fresh", "wall-setup", "wall-old", "wall-edge")) { when (it) { 0 -> Wall("soleil"); 1 -> Wall("zip", Wrist()); 2 -> Wall("pleat"); 3 -> Wall("soleil", Wrist(WatchStatus(WatchConnection.APP_MISSING, "Pixel Watch 4")), unfinished = true); 4 -> Wall("soleil", behind); else -> Wall(faces.last().id.substringAfter('_')) } }

    /** Find a face: the palette, and the wall, the collections and the stage with only what fits, in the colour that was asked for. */
    @Composable private fun Wall(find: Find) = WallScreen(find.faces, looks + find.looks, pixel, shut, null, find.faces[0], {}, {}, {}, kotlin.random.Random(7), find = find)
    @Composable private fun Home(find: Find) = HomeScreen(looks + find.looks, pixel, shut, null, {}, {}, {}, {}, {}, find = find)
    @Composable private fun Stage(find: Find, at: Int) = StageScreen(find.faces, rememberPagerState(at) { find.faces.size }, looks + find.looks, pixel, all, null, { _, _ -> }, {}, {}, {}, {}, {})
    @Composable private fun Sheet(find: Find) = Box { Wall(find); FindSheet(find, {}, {}) }
    private val blue = Find(Shade.BLUE); private val gratis = Find(free = true)
    @Test fun find() = shots(Shade.entries.map { "find-wall-${it.name.lowercase()}" } + listOf("find-wall-free", "find-home-few", "find-home-blue", "find-home-free", "find-home-red-free", "find-sheet", "find-sheet-blue", "find-sheet-free", "find-stage-blue", "find-stage-pink", "find-stage-few")) {
        when (it - Shade.entries.size) {
            0 -> Wall(gratis); 1 -> Home(Find(Shade.BLUE, true)); 2 -> Home(blue); 3 -> Home(gratis); 4 -> Home(Find(Shade.RED, true)); 5 -> Sheet(Find()); 6 -> Sheet(blue); 7 -> Sheet(gratis); 8 -> Stage(blue, 3); 9 -> Stage(Find(Shade.PINK), Find(Shade.PINK).faces.lastIndex); 10 -> Stage(Find(Shade.BLUE, true), Find(Shade.BLUE, true).faces.lastIndex)
            else -> Wall(Find(Shade.entries[it]))
        }
    }
    @Test @Config(qualifiers = "w360dp-h800dp-xhdpi") fun bar() = shots(listOf("bar-wall", "bar-wall-free", "bar-wall-navy", "bar-home", "bar-home-free", "bar-home-free-2", "bar-home-navy", "bar-end", "bar-end-all", "bar-sheet", "bar-sheet-free")) {
        when (it) {
            0 -> Wall("soleil"); 1 -> Wall(gratis); 2 -> Wall(Find(Shade.NAVY)); 3 -> Home(shut); 4 -> Home(gratis); 5 -> HomeScreen(looks, pixel, shut, null, {}, {}, {}, {}, {}, rememberLazyListState(3), find = gratis)
            6 -> Home(Find(Shade.NAVY)); 7 -> Home(all, down = groups.size); 8 -> Home(all, pixel.copy(ever = faces.map { f -> f.id }.toSet()), down = groups.size); 9 -> Sheet(Find()); else -> Sheet(gratis)
        }
    }
    @Test @Config(qualifiers = LAND) fun barWide() = shots(listOf("land-bar-wall", "land-bar-home", "land-bar-end")) { when (it) { 0 -> Wall(gratis); 1 -> Home(gratis); else -> Home(all, down = groups.size) } }
    @Test fun barLarge() = shots(listOf("text-bar-wall", "text-bar-home", "text-bar-end"), 1.5f) { when (it) { 0 -> Wall(gratis); 1 -> Home(gratis); else -> Home(all, down = groups.size) } }
    @Test @Config(qualifiers = SMALL) fun findSmall() = shots(listOf("small-find-wall", "small-find-home", "small-find-sheet")) { when (it) { 0 -> Wall(Find(Shade.NAVY)); 1 -> Home(blue); else -> Sheet(blue) } }
    @Test @Config(qualifiers = LAND) fun findWide() = shots(listOf("land-find-wall", "land-find-home", "land-find-sheet")) { when (it) { 0 -> Wall(blue); 1 -> Home(blue); else -> Sheet(blue) } }
    @Test fun findLarge() = shots(listOf("text-find-wall", "text-find-home", "text-find-sheet"), 1.5f) { when (it) { 0 -> Wall(Find(Shade.NAVY)); 1 -> Home(blue); else -> Sheet(Find(Shade.NAVY, true)) } }

    /** A tap on a colour shows its faces at once, a second tap takes it off, and the two filters work together. */
    @Test fun touchOnThePalette() {
        var find by mutableStateOf(Find()); var closed = 0
        alone { FindSheet(find, { find = it }, { closed++ }) }
        rule.onNodeWithText("Show all ${faces.size} faces").assertExists()
        rule.onNodeWithContentDescription("Blue, ", substring = true).performClick()
        rule.waitForIdle()
        assertEquals(blue, find)
        rule.onNodeWithText("Show ${blue.title}").performClick()
        assertEquals(1, closed)
        rule.onNodeWithText("Clear").performClick()
        rule.waitForIdle()
        assertEquals(Find(), find)
        // With only the free faces on, a colour comes to them and goes again, and they stay.
        rule.runOnIdle { find = gratis }
        rule.onNodeWithContentDescription("Blue, ", substring = true).performClick()
        rule.waitForIdle()
        assertEquals(Find(Shade.BLUE, true), find)
        rule.onNodeWithText("Show ${find.title}").assertExists()
        rule.onNodeWithContentDescription("Blue, ", substring = true).performClick()
        rule.waitForIdle()
        assertEquals(gratis, find)
    }

    /** The bar is the same on both first pages: one tap shows only the free faces, one all of them, and one opens the palette. */
    @Test fun touchOnTheBar() {
        faces.take(1).forEach(shelf::put)
        var opened = 0; var find by mutableStateOf(Find()); var wall by mutableStateOf(true)
        alone {
            if (wall) key(find) { WallScreen(find.faces, looks + find.looks, pixel, shut, null, find.faces[0], {}, {}, {}, kotlin.random.Random(7), find = find, onFind = { find = it }, onColour = { opened++ }) }
            else HomeScreen(looks + find.looks, pixel, shut, null, {}, {}, {}, {}, {}, find = find, onFind = { find = it }, onColour = { opened++ })
        }
        for (w in listOf(true, false)) {
            rule.runOnIdle { wall = w; find = Find() }
            rule.waitForIdle()
            rule.onNodeWithText("Free").performClick()
            rule.waitForIdle()
            assertEquals(gratis, find)
            rule.onNodeWithText("16 free faces").assertExists()
            rule.onNodeWithText("All").performClick()
            rule.waitForIdle()
            assertEquals(Find(), find)
            rule.onNodeWithContentDescription("Choose a colour").performClick()
            rule.runOnIdle { find = blue }
            rule.waitForIdle()
            rule.onNodeWithContentDescription("Choose a colour, now blue").performClick()
            rule.onNodeWithText("All ${faces.size} faces").performClick()
            rule.waitForIdle()
            assertEquals(Find(), find)
        }
        assertEquals(4, opened)
    }

    /** A colour that no free face wears: "Free" is dim and does nothing. */
    @Test fun noFreeFaceInThisColour() {
        val none = Shade.entries.map { Find(it) }.firstOrNull { it.copy(free = true).faces.isEmpty() } ?: return
        faces.take(1).forEach(shelf::put)
        var find by mutableStateOf(none)
        alone { HomeScreen(looks + none.looks, pixel, shut, null, {}, {}, {}, {}, {}, find = find, onFind = { find = it }) }
        rule.waitForIdle()
        rule.onNodeWithText("Free").assertIsNotEnabled()
    }

    /** The end of the collections leads to a face that was not worn yet. */
    @Test fun touchOnTheEnd() {
        faces.take(1).forEach(shelf::put)
        val opened = mutableListOf<Face>()
        alone { HomeScreen(looks, pixel, all, null, { opened += it }, {}, {}, {}, {}, rememberLazyListState(groups.size)) }
        rule.waitForIdle()
        rule.onNodeWithText("5 of ${faces.size} worn").assertExists()
        rule.onNodeWithText("Look at ", substring = true).performClick()
        assertTrue(opened.single().id !in pixel.ever)
    }

    /** The wall is a first page: from it one tap goes to the collections, and one to the setup that has not ended. */
    @Test fun theWallLeadsOn() {
        faces.take(1).forEach(shelf::put)
        var groups = 0; var setups = 0
        alone { Wall("soleil", Wrist(WatchStatus(WatchConnection.APP_MISSING, "Pixel Watch 4")), unfinished = true, onGroups = { groups++ }, onSetup = { setups++ }) }
        rule.waitForIdle()
        rule.onNodeWithContentDescription("Show the collections").performClick()
        rule.onNodeWithText("Finish the setup").performClick()
        rule.waitForIdle()
        assertEquals(1 to 1, groups to setups)
        rule.onNodeWithContentDescription("Back").assertDoesNotExist()
    }

    /** On the wall: a watch at the side comes to the middle, one in the middle opens, a push ends on a watch, and a throw lands on another one. */
    @Test fun touchOnTheWall() {
        faces.take(1).forEach(shelf::put)
        val rests = mutableListOf<String>(); val opened = mutableListOf<String>()
        alone { Wall("soleil", onRest = { rests += it.name }, onFace = { opened += it.name }) }
        rule.waitForIdle()
        rule.onNodeWithContentDescription("${faces[1].name}, ", substring = true).performClick()
        rule.waitForIdle()
        assertEquals(listOf("Soleil", faces[1].name), rests)
        rule.onNodeWithContentDescription("Look at ${faces[1].name}").performClick()
        assertEquals(listOf(faces[1].name), opened)
        rule.onNodeWithContentDescription("Surprise me").performClick()
        rule.waitForIdle()
        assertEquals(3, rests.size)
        assertTrue(rests[2] != rests[1])
    }

    /** On a slow phone a quick push can come as "down here, up there" with nothing between. It must not open the watch in the middle. A real push still turns the wall. */
    @Test fun aQuickPushIsNoTap() {
        faces.take(1).forEach(shelf::put)
        lateinit var view: View
        val rests = mutableListOf<String>(); val opened = mutableListOf<String>()
        alone { view = LocalView.current; Box(Modifier.onlyRealTaps()) { Wall("soleil", onRest = { rests += it.name }, onFace = { opened += it.name }) } }
        rule.waitForIdle()
        val soleil = rule.onNodeWithContentDescription("Soleil, ", substring = true)
        val t = SystemClock.uptimeMillis()
        fun touch(what: Int, x: Float, at: Long) = rule.runOnIdle {
            MotionEvent.obtain(t, t + at, what, view.width * x, view.height * 0.42f, 0).let { view.dispatchTouchEvent(it); it.recycle() }
        }
        touch(MotionEvent.ACTION_DOWN, 0.62f, 0); touch(MotionEvent.ACTION_UP, 0.40f, 120)
        rule.waitForIdle()
        assertEquals("a quick push", emptyList<String>(), opened)
        soleil.performTouchInput { click() }
        rule.waitForIdle()
        assertEquals("a tap", listOf("Soleil"), opened)
        soleil.performTouchInput { swipeLeft(durationMillis = 200) }
        rule.waitForIdle()
        assertTrue("a push turns the wall: $rests", rests.last() != "Soleil")
        assertEquals(1, opened.size)
    }

    /** Every watch has its own place, and all of them lie close together. */
    @Test fun theWallHasNoHoles() {
        // Upright, sideways and almost square; all faces, and some fewer.
        for (shape in listOf(0.55f, 0.65f, 1.2f, 1.9f)) for (n in setOf(faces.size, 173, 141, 120, 118, 87)) {
            val tiles = Tiles(n, shape)
            val spots = tiles.spots
            assertEquals(n, spots.toSet().size)
            for (a in spots) for (b in listOf(Offset(1f, 0f), Offset(0.5f, 0.8660254f), Offset(-0.5f, 0.8660254f), Offset(-1f, 0f), Offset(-0.5f, -0.8660254f), Offset(0.5f, -0.8660254f)))
                assertEquals("each watch has six neighbours, also the last one", 1, spots.count { tiles.near(it - a - b).getDistance() < 0.01f })
            // The same watch comes again only far away.
            assertTrue("$n $shape ${tiles.round(shape, 1f)}", tiles.round(shape, 1f) * sqrt(shape) > 0.8f * sqrt(n.toFloat()))
        }
    }

    /** Sideways the words and the buttons have their own side, and no watch comes there, wherever the wall stands. */
    @Test @Config(qualifiers = LAND) fun noWatchUnderTheDice() {
        alone(wide = true) { Wall("soleil") }
        for (turn in 0..6) {
            rule.waitForIdle()
            val dice = rule.onNodeWithContentDescription("Surprise me").fetchSemanticsNode().boundsInRoot
            for (f in faces) {
                val b = rule.onNodeWithContentDescription("${f.name}, ${f.kind}", substring = true).fetchSemanticsNode().boundsInRoot
                assertTrue("${f.name} $b is under the dice $dice", b.width < 1f || b.right <= dice.left)
            }
            rule.onNodeWithContentDescription("Surprise me").performClick()
        }
    }

    /** The install page: first what to do, then the wait with its places, then "it is there" for a moment, then the next step. */
    @Test fun touchOnTheInstall() {
        shelf.put(faces[0])
        var state by mutableStateOf(WatchSetupState.WATCH_APP_MISSING)
        var knock by mutableStateOf(Knock.NONE)
        var asked = 0
        lateinit var view: View
        alone { view = LocalView.current; SetupScreen(faces[0], WatchSetup(state, "Pixel Watch 4"), false, null, {}, {}, {}, knock, onInstall = { asked++ }) }
        rule.onNodeWithText("Get it on my watch").performClick()
        assertEquals(1, asked)
        rule.runOnIdle { knock = Knock.OPENED }
        rule.onNodeWithText("Tap Install on the watch", substring = true).assertExists()
        rule.onNodeWithContentDescription("Step 2 of 4").assertExists()
        rule.mainClock.autoAdvance = false
        rule.runOnUiThread { state = WatchSetupState.CHECKING; Snapshot.sendApplyNotifications() }
        rule.mainClock.advanceTimeByFrame()
        rule.waitForIdle()
        rule.mainClock.advanceTimeBy(600)
        rule.onNodeWithText("Dialed is on your watch").assertExists()
        rule.mainClock.advanceTimeBy(700)
        keep(view, "setup-there")
        rule.runOnUiThread { state = WatchSetupState.OPEN_ON_WATCH; knock = Knock.NONE; Snapshot.sendApplyNotifications() }
        rule.mainClock.advanceTimeByFrame()
        rule.waitForIdle()
        rule.mainClock.advanceTimeBy(3_000)
        rule.mainClock.autoAdvance = true
        rule.onNodeWithText("Now look at your wrist").assertExists()
        rule.onNodeWithContentDescription("Step 3 of 4").assertExists()
    }

    @Composable private fun Shop(wish: Wish, payment: Payment = Payment.None, locks: Locks = shut, wrist: Wrist = pixel) = ShopScreen(wish, looks, wrist, locks, payment, null, {}, {}, {})

    /** Google has the prices of the groups, and not yet that of everything. */
    private val late = Counter(Counter.State.OPEN, shut.counter.prices - ALL, "not for sale: first_80 3")

    /** The shop as the owner's test version shows it. */
    @Composable private fun Tester(counter: Counter, payment: Payment = Payment.None, onBuy: (String) -> Unit = {}, onAgain: () -> Unit = {}, onGift: () -> Unit = {}) =
        ShopScreen(Wish(null), looks, pixel, Locks(Rights(), counter), payment, null, onBuy, onAgain, {}, onGift)

    @Test fun shop() {
        val gt = Wish(groups[1], the("gt"))
        shots(listOf("face", "group", "everything", "opening", "closed", "failed", "waits", "going", "done-group", "done-all", "old", "gift", "missing", "gift-closed", "gift-missing", "gift-price", "gift-failed", "india", "india-everything").map { "shop-$it" }) {
            when (it) {
                0 -> Shop(gt); 1 -> Shop(Wish(FaceCatalog.groupOf(the("palace")))); 2 -> Shop(Wish(null)); 3 -> Shop(gt, locks = Locks())
                4 -> Shop(gt, locks = Locks(Rights(), Counter(Counter.State.CLOSED))); 5 -> Shop(gt, Payment.Failed("Google Play did not answer. Check your connection and try again."))
                6 -> Shop(gt, Payment.Waits); 7 -> Shop(gt, Payment.Going); 8 -> Shop(Wish(groups.first { it.id == "group_art" }), Payment.Done("group_art")); 9 -> Shop(Wish(null), Payment.Done(ALL))
                10 -> Shop(gt, wrist = Wrist(WatchStatus(WatchConnection.UNSUPPORTED, "Pixel Watch")))
                11 -> Tester(Counter(Counter.State.EMPTY, said = "not for sale: first_80 3"))
                12 -> Shop(Wish(null), locks = Locks(Rights(), late))
                13 -> Tester(Counter(Counter.State.CLOSED, said = "shop: 3 Billing service unavailable on device."))
                14 -> Tester(late); 15 -> Tester(shut.counter)
                17 -> Shop(gt, locks = Locks(Rights(), india)); 18 -> Shop(Wish(null), locks = Locks(Rights(), india))
                else -> Tester(shut.counter, Payment.Failed("Google Play could not finish this. Nothing was paid. Try again.", "payment: 6 An internal error occurred."))
            }
        }
    }

    private val news = listOf(
        "sending" to PushStatus.Sending, "done" to PushStatus.Done(false), "choose" to PushStatus.Done(true), "watchsetup" to PushStatus.NeedsWatchSetup,
        "nowatch" to PushStatus.NoWatch, "old" to PushStatus.Unsupported, "error" to PushStatus.Error("Your watch is busy. Try again in a moment."),
    )
    /** Just bought, and then the watch does not answer: the page says first that the faces are unlocked. */
    @Test fun handOverAfterBuying() = shots(listOf("hand-won", "hand-won-problem")) {
        HandOver(the("gt"), emptyMap(), if (it == 0) PushStatus.Done(false) else PushStatus.Error("Your watch did not answer. Keep it near and try again."), "Pixel Watch 4", false, null, {}, {}, {}, won = "Everything is unlocked")
    }

    @Test fun handOver() = shots(news.map { "hand-${it.first}" } + listOf("hand-packs", "hand-first", "hand-group", "hand-heart")) {
        val told = news.getOrNull(it)?.second ?: if (it == news.size) PushStatus.Preparing else PushStatus.Done(false)
        val ever = if (it < news.size) pixel.ever else if (it == news.size + 2) groups[1].faces.map { f -> f.id }.toSet() - "lucent_gt" else emptySet()
        val pulse = it == news.size + 3
        HandOver(the(if (pulse) "pebbles" else "gt"), if (pulse) emptyMap() else looks["lucent_gt"]!!, told, "Pixel Watch 4", false, null, {}, {}, {}, ever = ever)
    }

    @Test fun setup() = shots(WatchSetupState.entries.map { "setup-${it.name.lowercase()}" } + listOf("welcome", "more", "setup-get-it", "setup-by-hand", "setup-open", "setup-next", "setup-opening", "setup-long")) {
        when (it) {
            in WatchSetupState.entries.indices -> SetupScreen(faces[0], WatchSetup(WatchSetupState.entries[it], "Pixel Watch 4"), false, null, {}, {}, {})
            WatchSetupState.entries.size -> WelcomeScreen(faces[0], null) {}
            WatchSetupState.entries.size + 1 -> MoreScreen(pixel, "Abyss", false, null, Rights(), null, {}, {}, {}, {}, {})
            WatchSetupState.entries.size + 2 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED, since = SystemClock.elapsedRealtime() - 42_000)
            WatchSetupState.entries.size + 3 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.NO_ANSWER)
            WatchSetupState.entries.size + 4 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.OPEN_ON_WATCH, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED)
            WatchSetupState.entries.size + 5 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.READY, "Pixel Watch 4"), false, null, {}, {}, {}, next = the("gt"))
            WatchSetupState.entries.size + 6 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.KNOCKING)
            else -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED, since = SystemClock.elapsedRealtime() - 154_000)
        }
    }

    @Test @Config(qualifiers = SMALL) fun small() = shots(listOf("small-stage", "small-studio", "small-hand", "small-setup", "small-home", "small-shop", "small-wait", "small-wall")) {
        when (it) { 6 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Galaxy Watch8 Classic"), false, null, {}, {}, {}, Knock.OPENED, since = SystemClock.elapsedRealtime() - 12_000); 7 -> Wall("abyss")
            0 -> Stage(faces.indexOf(the("butterfly")), Wrist(), Locks(Rights(), rupees)); 1 -> Studio("soleil"); 4 -> Home(Locks(Rights(), rupees)); 5 -> Shop(Wish(groups[1], the("gt")), locks = Locks(Rights(), rupees)); 2 -> HandOver(the("fluff"), emptyMap(), PushStatus.Done(true), "Pixel Watch 4", true, null, {}, {}, {})
            else -> SetupScreen(faces[0], WatchSetup(WatchSetupState.OPEN_ON_WATCH, "Galaxy Watch8 Classic"), false, null, {}, {}, {}) }
    }

    @Test fun largeText() = shots(listOf("text-stage", "text-studio", "text-hand", "text-home", "text-shop", "text-wait", "text-wall"), font = 1.5f) {
        when (it) { 0 -> Stage(faces.indexOf(the("tourbillon")), locks = shut); 1 -> Studio("gt"); 3 -> Home(shut); 2 -> HandOver(the("palace"), emptyMap(), PushStatus.Done(true), "Pixel Watch 4", false, null, {}, {}, {})
            5 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED, since = SystemClock.elapsedRealtime() - 12_000); 6 -> Wall("soleil")
            else -> Shop(Wish(groups[1], the("gt"))) }
    }

    /** What a finger does. On the stage: a tap opens the looks, a swipe shows the next face, and a finger that came down here and went up there is no tap. */
    @Test fun touchOnTheStage() {
        faces.take(3).forEach(shelf::put)
        lateinit var view: View
        lateinit var pager: PagerState
        var opened = 0
        alone {
            view = LocalView.current
            pager = rememberPagerState { faces.size }
            StageScreen(faces, pager, looks, pixel, shut, null, { _, _ -> }, {}, { opened++ }, {}, {}, {})
        }
        val t = SystemClock.uptimeMillis()
        fun touch(what: Int, x: Float, at: Long) = rule.runOnIdle {
            MotionEvent.obtain(t, t + at, what, view.width * x, view.height * 0.38f, 0).let { view.dispatchTouchEvent(it); it.recycle() }
        }
        touch(MotionEvent.ACTION_DOWN, 0.83f, 0)
        touch(MotionEvent.ACTION_UP, 0.19f, 180)
        rule.waitForIdle()
        assertEquals("a finger that went elsewhere", 0, opened)

        val watch = rule.onNodeWithContentDescription("Soleil, ", substring = true)
        watch.performTouchInput { click() }
        rule.waitForIdle()
        assertEquals("a tap", 1, opened)

        watch.performTouchInput { swipeLeft(durationMillis = 180) }
        rule.waitForIdle()
        assertEquals("a swipe", 1, pager.currentPage)
        assertEquals(1, opened)
    }

    /** In the studio: a touch on the ring moves the day, a touch on the watch does not, and one tap brings back the time of now. */
    @Test fun touchOnTheDay() {
        shelf.put(faces[0])
        alone { Studio("soleil") }
        val day = rule.onNodeWithContentDescription("Time of day")
        val now = "Drag the sun to see the day"
        day.performTouchInput { click(center) }
        rule.onNodeWithText(now).assertExists()
        day.performTouchInput { down(Offset(13.dp.toPx(), centerY)); up() } // the left side is six in the morning
        rule.waitForIdle()
        rule.onNodeWithText("6:00", substring = true).performClick()
        rule.mainClock.advanceTimeBy(1_500)
        rule.onNodeWithText(now).assertExists()
    }

    /** The whole way to a payment: a locked face opens the shop, and the button buys what was chosen. */
    @Test fun touchInTheShop() {
        shelf.put(the("gt")); shelf.put(the("abyss")); shelf.put(the("tourbillon"))
        var wished: Face? = null
        val bought = mutableListOf<String>()
        var page by mutableIntStateOf(0)
        alone {
            if (page == 0) StageScreen(faces, rememberPagerState(faces.indexOf(the("gt"))) { faces.size }, looks, pixel, shut, null, { _, _ -> }, { wished = it }, {}, {}, {}, {})
            else ShopScreen(Wish(groups[1], the("gt")), looks, pixel, shut, Payment.None, null, { bought += it }, {}, {})
        }
        rule.onNodeWithText("${groups[1].paid.size} faces for $2.49").performClick()
        assertEquals("lucent_gt", wished?.id)
        rule.runOnIdle { page = 1 }
        // Right above the button, before each purchase: it is a licence, and there are the terms.
        rule.onNodeWithText("You buy a licence to use these faces. Read\u00A0the\u00A0terms").performClick()
        rule.waitUntil(5_000) { rule.onAllNodesWithText("WHAT A LICENCE IS", substring = true).fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithContentDescription("Back").performClick()
        rule.onAllNodesWithText("WHAT A LICENCE IS", substring = true).assertCountEquals(0)
        assertEquals("reading buys nothing", emptyList<String>(), bought)
        rule.onNodeWithText("Buy for $2.49").performClick()
        rule.onNodeWithText("Everything").performClick()
        rule.onNodeWithText("Buy for $9.99").performClick()
        assertEquals(listOf("group_chrono", ALL), bought)
    }

    /** On the first page: a tap on the heart makes the row of favourites, and a second tap takes it away. */
    @Test fun touchOnTheHeart() {
        faces.take(2).forEach(shelf::put)
        var ids by mutableStateOf(emptyList<String>())
        alone { HomeScreen(looks, pixel, shut, null, {}, {}, {}, {}, {}, hearts = Hearts(ids) { f -> ids = if (f.id in ids) ids - f.id else listOf(f.id) + ids }) }
        rule.onAllNodesWithText("Favourites").assertCountEquals(0)
        rule.onNodeWithContentDescription("Heart for Soleil").performClick()
        rule.waitForIdle()
        assertEquals(listOf("lucent_soleil"), ids)
        rule.onAllNodesWithText("Favourites").onFirst().assertExists()
        // The new row stands above the page, and the page does not jump: the heart under the finger is still the one of the group.
        rule.onAllNodesWithContentDescription("Heart for Soleil").onLast().performClick()
        rule.waitForIdle()
        assertEquals(emptyList<String>(), ids)
        rule.onAllNodesWithText("Favourites").assertCountEquals(0)
    }

    /** First try, then buy: no price until three faces were on the wrist. Then one card, which has no price itself and goes when it is closed. */
    @Test fun touchOnTheOffer() {
        faces.take(2).forEach(shelf::put)
        var wrist by mutableStateOf(early)
        var offer by mutableStateOf(true)
        var locks by mutableStateOf(shut)
        var opened: Face? = null
        var offers = 0
        alone { HomeScreen(looks, wrist, locks, null, { opened = it }, {}, { offers++ }, {}, {}, offer = offer, onOfferClosed = { offer = false }) }
        val price = "Unlock The Classics, ${groups[0].paid.size} faces, $2.49"
        fun there(price: Int, card: Int) {
            rule.waitForIdle()
            rule.onAllNodesWithContentDescription("Unlock The Classics, ${groups[0].paid.size} faces, $2.49").assertCountEquals(price)
            rule.onAllNodesWithText("See the offer").assertCountEquals(card)
            rule.onAllNodesWithText("$", substring = true).assertCountEquals(0)
        }
        there(price = 0, card = 0)
        rule.onNodeWithContentDescription("1 face of The Classics is free: Soleil").performClick()
        assertEquals("lucent_soleil", opened?.id)
        rule.runOnIdle { wrist = early.copy(ever = early.ever + "lucent_zip") }
        there(price = 0, card = 0) // the face of the setup does not count
        rule.runOnIdle { locks = Locks(Rights(setOf("group_art")), prices) }
        there(price = 1, card = 0) // who bought something knows the prices
        rule.runOnIdle { locks = shut; wrist = early.copy(ever = early.ever + "lucent_zip" + "lucent_swirl") }
        there(price = 1, card = 1)
        rule.onNodeWithText("You tried 3 faces").assertExists()
        rule.onNodeWithText("${faces.count { !it.free }} more wait for you. Unlock one group, or all of them.").assertExists()
        rule.onNodeWithText("See the offer").performClick()
        assertEquals(1, offers)
        rule.onNodeWithContentDescription("Close the offer").performClick()
        there(price = 1, card = 0)
        rule.onNodeWithContentDescription(price).assertExists()
        rule.runOnIdle { offer = true; locks = all }
        there(price = 0, card = 0) // nothing is left to sell
    }

    /** What the hand feels on the first page: small ones while it scrolls, a click for a group, one bump at the end, and a heart that beats. */
    @Test fun feelOfTheFirstPage() {
        faces.take(2).forEach(shelf::put)
        val felt = ArrayList<Feel>()
        var clock = 0L // each moment is far from the one before, so that nothing is left out
        val touch = Touch({ felt += it }) { clock += 1_000; clock }
        fun lately() = felt.toList().also { felt.clear() }
        var ids by mutableStateOf(emptyList<String>())
        var more by mutableStateOf(false)
        alone { CompositionLocalProvider(LocalTouch provides touch) {
            if (more) MoreScreen(pixel, null, false, null, Rights(), null, {}, {}, {}, {}, {}, feels = touch.on, onFeels = { touch.on = it })
            else HomeScreen(looks, early, shut, null, {}, {}, {}, {}, {}, hearts = Hearts(ids) { f -> ids = if (f.id in ids) ids - f.id else listOf(f.id) + ids })
        } }
        rule.waitForIdle()
        assertEquals("a page that only stands there is silent", emptyList<Feel>(), lately())
        rule.onNodeWithContentDescription("Heart for Soleil").performClick(); rule.waitForIdle()
        assertTrue("$felt", Feel.BEAT in lately())
        rule.onAllNodesWithContentDescription("Heart for Soleil").onLast().performClick(); rule.waitForIdle()
        assertTrue("$felt", Feel.SOFT in lately())
        val root = rule.onRoot()
        root.performTouchInput { swipeUp(bottom * 0.7f, bottom * 0.35f, 400) }; rule.waitForIdle()
        lately().let { assertTrue("$it", it.count { f -> f == Feel.GRAIN } >= 3 && Feel.STEP in it) }
        repeat(20) { root.performTouchInput { swipeUp(bottom * 0.8f, bottom * 0.2f, 120) } }; rule.waitForIdle()
        lately().let { assertEquals("one bump at the end, not one for each push: $it", 1, it.count { f -> f == Feel.END }) }
        root.performTouchInput { swipe(Offset(right * 0.7f, bottom * 0.66f), Offset(right * 0.3f, bottom * 0.66f), 300) }; rule.waitForIdle()
        lately().let { assertTrue("a watch that passes ticks and comes to rest: $it", Feel.TICK in it && it.last() == Feel.STEP) }
        more = true; rule.waitForIdle(); felt.clear()
        rule.onNodeWithText("Small vibrations").performScrollTo().performClick(); rule.waitForIdle(); felt.clear()
        root.performTouchInput { swipeUp(bottom * 0.8f, bottom * 0.3f, 300) }; rule.waitForIdle()
        assertEquals("off is off", emptyList<Feel>(), lately())
    }

    /** In a test version all faces open for free, whatever Google Play says. (1.3.0 did it in one case and said "Try again" in the others.) */
    @Test fun touchOnTheGift() {
        shelf.put(the("abyss"))
        var gifts = 0; var asks = 0
        val said = listOf(Counter(Counter.State.EMPTY), Counter(Counter.State.CLOSED), Counter(Counter.State.OPENING), late, shut.counter)
        var page by mutableIntStateOf(0)
        alone { if (page < said.size) Tester(said[page], onAgain = { asks++ }) { gifts++ } else Tester(shut.counter, Payment.Failed("No")) { gifts++ } }
        for (i in 0..said.size) {
            rule.runOnIdle { page = i }
            rule.onNodeWithText(if (i < 4) "Unlock all for free" else "Test version: all for free").performClick()
            assertEquals("case $i", i + 1, gifts)
            if (i in listOf(0, 1, 3)) rule.onNodeWithText("Ask for the price again").performClick()
        }
        assertEquals(3, asks)
    }

    /** A buyer never sees the free button, and is told why there is no price. */
    @Test fun touchWithoutAPrice() {
        shelf.put(the("abyss"))
        var asks = 0
        alone { ShopScreen(Wish(null), looks, pixel, Locks(Rights(), late), Payment.None, null, {}, { asks++ }, {}) }
        rule.onNodeWithText("for free", substring = true).assertDoesNotExist()
        rule.onNodeWithText("For the maker", substring = true).assertDoesNotExist()
        rule.onNodeWithText("Google Play does not sell this one yet", substring = true).assertExists()
        rule.onNodeWithText("Try again").performClick()
        assertEquals(1, asks)
    }

    /** With many faces, only those on the screen and a few more stay open; the others give their memory back, and come again when asked. */
    @Test fun touchManyFaces() {
        var at by mutableIntStateOf(0)
        alone { LiveFace(faces[at], emptyMap()) }
        for (i in faces.indices) {
            rule.runOnIdle { at = i }
            rule.waitForIdle()
            assertTrue("${faces[i].id} is open", faces[i].id in shelf.open)
            assertTrue("${shelf.open.size} are open", shelf.open.size <= 10)
        }
        assertTrue(faces[0].id !in shelf.open)
        rule.runOnIdle { at = 0 }
        rule.waitForIdle()
        assertTrue(faces[0].id in shelf.open)
    }

    /** The look on the wrist can go again: that is how a better drawing of the same face gets there. */
    @Test fun touchOnTheSameLook() {
        shelf.put(the("abyss"))
        var sent = 0
        alone { WearButton(the("abyss"), mapOf("tone" to "0", "lume" to "0"), pixel, all, { sent++ }) }
        rule.onNodeWithText("On your wrist. Send again").performClick()
        assertEquals(1, sent)
    }

    private fun alone(wide: Boolean = false, page: @Composable () -> Unit) = rule.setContent {
        CompositionLocalProvider(LocalShelf provides shelf, LocalStill provides true, LocalNow provides { noon }, LocalWide provides wide) { RoomTheme { page() } }
    }

    @Test @Config(qualifiers = LAND) fun landscape() = shots(listOf("land-stage", "land-studio", "land-hand", "land-home", "land-shop", "land-wall", "land-wait", "land-wall-setup")) {
        when (it) { 5 -> Wall("soleil"); 7 -> Wall("aperture", unfinished = true); 6 -> SetupScreen(faces[0], WatchSetup(WatchSetupState.WATCH_APP_MISSING, "Pixel Watch 4"), false, null, {}, {}, {}, Knock.OPENED, since = SystemClock.elapsedRealtime() - 12_000)
            0 -> Stage(faces.indexOf(the("aloft"))); 1 -> Studio(or("overprint", "paper")); 3 -> Home(shut); 4 -> Shop(Wish(groups[1], the("gt"))); else -> HandOver(the("aloft"), emptyMap(), PushStatus.Done(false), "Pixel Watch 4", false, null, {}, {}, {}) }
    }
}

private const val PHONE = "w412dp-h892dp-xhdpi"
private const val SMALL = "w360dp-h640dp-xhdpi"
private const val LAND = "w892dp-h412dp-land-xhdpi"
