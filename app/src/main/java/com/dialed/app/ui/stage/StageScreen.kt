package com.dialed.app.ui.stage

import androidx.compose.animation.core.spring
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.drag
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.snapshotFlow
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.launch
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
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
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.PageSize
import androidx.compose.foundation.pager.PagerState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import androidx.compose.ui.unit.times
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.model.WatchConnection
import com.dialed.app.model.WatchStatus
import com.dialed.app.shop.Counter
import com.dialed.app.shop.Rights
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Wave
import com.dialed.app.ui.parts.comes
import com.dialed.app.ui.parts.marks
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.wave
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.HeartButton
import com.dialed.app.ui.parts.Hearts
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Prints
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.flies
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import com.dialed.app.wardrobe.WornLook
import com.dialed.player.FaceSetting
import kotlin.math.abs

/** What the phone knows about the watch on the wrist. */
data class Wrist(val status: WatchStatus = WatchStatus(), val worn: WornLook? = null, /** The faces that were on it at some time. */ val ever: Set<String> = emptySet())

/**
 * One watch at a time, alive. The neighbours sleep at the edges of the room; the one that comes to
 * the middle wakes up, and the room takes the colour of its light.
 */
@Composable
fun StageScreen(
    faces: List<Face>,
    pager: PagerState,
    looks: Map<String, Map<String, String>>,
    wrist: Wrist,
    locks: Locks,
    lean: Lean?,
    onLook: (Face, Map<String, String>) -> Unit,
    onWear: (Face) -> Unit,
    onStudio: (Face) -> Unit,
    onBack: () -> Unit,
    onMore: () -> Unit,
    onSetup: () -> Unit,
    hearts: Hearts = Hearts(),
) {
    val here = faces[pager.currentPage]
    // The light of the room lies between the two faces that share the stage.
    val ahead by remember { derivedStateOf { pager.currentPageOffsetFraction >= 0f } }
    val near = faces[(pager.currentPage + if (ahead) 1 else -1).coerceIn(faces.indices)]
    val light by lightOf(here, looks[here.id].orEmpty())
    val next by lightOf(near, looks[near.id].orEmpty())

    // What the hand feels and the eye sees: a click for each face that passes, a wave of light for each new look.
    val hand = rememberTouch()
    LaunchedEffect(pager) { snapshotFlow { pager.currentPage }.drop(1).collect { hand.tick() } }
    LaunchedEffect(pager) { snapshotFlow { pager.settledPage }.drop(1).collect { hand.step() } }
    val scope = rememberCoroutineScope()
    val still = LocalStill.current
    val wave = remember { Wave() }
    val crown = remember { Animatable(0f) }
    val pick = { f: Face, look: Map<String, String> ->
        onLook(f, look)
        if (!still) { scope.launch { wave.go() }; scope.launch { crown.animateTo(crown.targetValue + 1f, Motion.bounce()) } }
        Unit
    }
    // The crown turns with the faces, and one click more with each look.
    val wind = { crown.value + (pager.currentPage + pager.currentPageOffsetFraction) * 3f }

    BoxWithConstraints(Modifier.fillMaxSize().room(if (LocalWide.current) 0.5f else 0.38f) { lerp(light, next, abs(pager.currentPageOffsetFraction)) }.safeDrawingPadding()) {
        val tight = maxHeight < 620.dp
        val roomy = maxHeight > 400.dp
        if (maxWidth > maxHeight) {
            Row(Modifier.fillMaxSize()) {
                Box(Modifier.weight(1f).fillMaxHeight()) {
                    Pages(faces, pager, looks, lean, onStudio, wind, wave, { light }, Modifier.fillMaxSize().softSides())
                    HeartButton(here, hearts, Modifier.align(Alignment.TopEnd).padding(top = 8.dp))
                }
                Column(Modifier.weight(1f).fillMaxHeight(), horizontalAlignment = Alignment.CenterHorizontally) {
                    Top(wrist, onBack, onMore, onSetup)
                    Spacer(Modifier.weight(1f))
                    Box(Modifier.comes(0)) { Words(here, pager, line = roomy) }
                    Box(Modifier.comes(2)) { Swatches(here, looks[here.id].orEmpty(), pager, pick) }
                    Spacer(Modifier.weight(1f))
                    Bottom(here, looks[here.id].orEmpty(), wrist, locks, onWear, onStudio)
                }
            }
        } else {
            Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
                Top(wrist, onBack, onMore, onSetup)
                Box(Modifier.weight(1f).fillMaxWidth()) {
                    Pages(faces, pager, looks, lean, onStudio, wind, wave, { light }, Modifier.fillMaxSize())
                    HeartButton(here, hearts, Modifier.align(Alignment.TopEnd).padding(end = 12.dp))
                }
                Marks(faces, pager, wrist.ever, if (tight) 24.dp else 42.dp)
                Box(Modifier.comes(0)) { Words(here, pager, line = !tight) }
                Spacer(Modifier.height(if (tight) 4.dp else 14.dp))
                Box(Modifier.comes(2)) { Swatches(here, looks[here.id].orEmpty(), pager, pick) }
                Spacer(Modifier.height(if (tight) 8.dp else 18.dp))
                Box(Modifier.comes(4)) { Bottom(here, looks[here.id].orEmpty(), wrist, locks, onWear, onStudio) }
            }
        }
    }
}

/** Set by the app from the size of the window. */
val LocalWide = compositionLocalOf { false }

@Composable
fun Top(wrist: Wrist, onBack: (() -> Unit)?, onMore: () -> Unit, onSetup: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(start = if (onBack == null) 10.dp else 8.dp, end = 8.dp, top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        if (onBack != null) RoundButton(Icons.Back, "Back", onBack)
        val s = wrist.status
        val words = when (s.connection) {
            WatchConnection.CONNECTED -> s.deviceName ?: "Watch connected"
            WatchConnection.CONNECTING -> "Looking for your watch"
            WatchConnection.DISCONNECTED -> "Connect your watch"
            WatchConnection.APP_MISSING, WatchConnection.NEEDS_SETUP -> "Set up your watch"
            WatchConnection.UNSUPPORTED -> "Your watch"
        }
        Box(Modifier.weight(1f)) {
            TextLink(words, onSetup, icon = Icons.Watch, color = if (s.isConnected || s.connection == WatchConnection.CONNECTING) Room.Soft else Room.Ink)
        }
        RoundButton(Icons.More, "More", onMore)
    }
}

@Composable
private fun Pages(faces: List<Face>, pager: PagerState, looks: Map<String, Map<String, String>>, lean: Lean?, onStudio: (Face) -> Unit, wind: () -> Float, wave: Wave, light: () -> Color, modifier: Modifier) {
    val shelf = LocalShelf.current
    val still = LocalStill.current
    val hand = rememberTouch()
    val wake = remember { Animatable(if (still) 0f else 1f) }
    val first = shelf[faces[pager.currentPage]]
    LaunchedEffect(first != null) { if (first != null) wake.animateTo(0f, tween(1100, 250, FastOutSlowInEasing)) }
    // The next ones open behind the scenes.
    LaunchedEffect(pager.currentPage) { for (d in listOf(0, 1, -1, 2, -2)) faces.getOrNull(pager.currentPage + d)?.let(shelf::want) }

    BoxWithConstraints(modifier) {
        val watch: Dp = min(maxWidth * 0.84f, maxHeight * 0.96f)
        val shift = with(LocalDensity.current) { (watch * 0.107f).toPx() }
        Box(Modifier.align(Alignment.Center).size(watch).wave(wave, 1f, light))
        HorizontalPager(
            pager, Modifier.fillMaxSize(), PaddingValues(horizontal = (maxWidth - watch) / 2), PageSize.Fixed(watch),
            beyondViewportPageCount = 1, verticalAlignment = Alignment.CenterVertically, key = { faces[it].id },
        ) { page ->
            val face = faces[page]
            var held by remember { mutableStateOf(false) }
            val nap by animateFloatAsState(if (held) 1f else 0f, tween(650), label = "nap")
            val off = { pager.getOffsetDistanceInPages(page).coerceIn(-1f, 1f) }
            LiveWatch(
                face, looks[face.id].orEmpty(),
                Modifier.size(watch)
                    .graphicsLayer { val o = off(); val k = 1f - 0.30f * abs(o); scaleX = k; scaleY = k; translationX = -o * shift }
                    .flies(face, page == pager.currentPage)
                    .pointerInput(face) {
                        var from = Offset.Zero
                        detectTapGestures(
                            onPress = { from = it; tryAwaitRelease(); held = false },
                            onLongPress = { held = true; hand.hold() },
                            // A very quick swipe on a busy phone can come as "down here, up there" with nothing between. That is no tap.
                            onTap = { if ((it - from).getDistance() < 2 * viewConfiguration.touchSlop) { hand.press(); onStudio(face) } },
                        )
                    }
                    .semantics {
                        contentDescription = "${face.name}, ${face.kind}"
                        role = Role.Button
                        onClick("Change the look") { onStudio(face); true }
                    },
                lean = lean,
                asleep = { maxOf(wake.value, nap, (abs(off()) * 1.5f).coerceAtMost(1f)) },
                running = abs(page - pager.currentPage) <= 1,
                wind = wind,
            )
        }
    }
}

/** The watches come out of the dark at both sides, where the screen itself does not end. */
private fun Modifier.softSides() = graphicsLayer { compositingStrategy = CompositingStrategy.Offscreen }.drawWithContent {
    drawContent()
    drawRect(Brush.horizontalGradient(0f to Color.Transparent, 0.07f to Color.Black, 0.93f to Color.Black, 1f to Color.Transparent), blendMode = BlendMode.DstIn)
}

/** So many marks stand in the line while only some of the faces are here. */
private const val SOME = 12

/**
 * Where you are in the group, drawn like the minute marks of a dial; gold are the faces that were on the wrist. A finger can run
 * along it, and the faces run with it. The line itself goes on into the next group.
 */
@Composable
private fun Marks(faces: List<Face>, pager: PagerState, ever: Set<String>, high: Dp) {
    val group = FaceCatalog.groupOf(faces[pager.currentPage])
    // While a person looks for a colour or for facts only some faces are here, and no group is whole: then the line has twelve of them at a time.
    val some = faces.size < FaceCatalog.faces.size
    val from = if (some) pager.currentPage / SOME * SOME else faces.indexOf(group.faces[0])
    val count = if (some) minOf(SOME, faces.size - from) else group.faces.size
    val scope = rememberCoroutineScope()
    val still = LocalStill.current
    val hand = rememberTouch()
    Box(
        Modifier.size((count * 11 + 40).dp, high).semantics { contentDescription = "Face ${pager.currentPage + 1} of ${faces.size}, ${group.name}" }
            .pointerInput(faces, from) {
                val edge = 20.dp.toPx()
                fun at(x: Float) = from + ((x - edge) / (size.width - 2 * edge) * count).toInt().coerceIn(0, count - 1)
                awaitEachGesture {
                    val down = awaitFirstDown()
                    down.consume()
                    hand.press()
                    var last = -1
                    fun show(page: Int) {
                        if (page == last) return
                        last = page
                        scope.launch { if (still) pager.scrollToPage(page) else pager.animateScrollToPage(page, animationSpec = spring(0.9f, 420f)) }
                    }
                    show(at(down.position.x))
                    drag(down.id) { it.consume(); show(at(it.position.x)) }
                }
            },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(Modifier.size((count * 11).dp, 16.dp)) { marks(count, pager.currentPage + pager.currentPageOffsetFraction - from) { faces[from + it].id in ever } }
    }
}

@Composable
private fun Words(face: Face, pager: PagerState, line: Boolean) {
    val grow = LocalDensity.current.fontScale
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 24.dp).graphicsLayer {
            val f = pager.currentPageOffsetFraction
            alpha = (1f - abs(f) * 2.3f).coerceIn(0f, 1f); translationX = -f * size.width * 0.4f
        },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        // One height for all the names, so that nothing moves when the face changes.
        Box(Modifier.height(62.dp * minOf(grow, 1.15f)), contentAlignment = Alignment.Center) { FaceName(face, Modifier.wrapContentHeight(unbounded = true)) }
        if (line) Secret(face)
    }
}

/** How the face works: what a person would not see by himself. It has the height of the longest one, so that the watch above does not change its size. */
@Composable
private fun Secret(face: Face) = BoxWithConstraints(Modifier.widthIn(max = 420.dp), contentAlignment = Alignment.TopCenter) {
    // Large letters stay large, but they grow less than the rest: here stand up to 90 letters below a watch.
    val grow = LocalDensity.current.fontScale
    val style = Voice.Say.let { val k = minOf(grow, 1.3f) / grow; it.copy(fontSize = it.fontSize * k, lineHeight = it.lineHeight * k) }
    val measure = rememberTextMeasurer(0)
    val most = remember(constraints.maxWidth, grow) { FaceCatalog.faces.maxOf { measure.measure(it.line, style, constraints = Constraints(maxWidth = constraints.maxWidth)).lineCount } }
    Text(face.line, minLines = most, style = style, color = Room.Ink.copy(alpha = 0.82f))
}

/** The name in the letters of its own dial. It is big already, so it grows only a little with the phone's text size. */
@Composable
fun FaceName(face: Face, modifier: Modifier = Modifier, scale: Float = 1f) {
    val grow = LocalDensity.current.fontScale
    val k = scale * minOf(grow, 1.15f) / grow
    val s: TextStyle = Voice.name(face.id)
    Text(face.name, modifier, style = s.copy(fontSize = s.fontSize * k, lineHeight = s.lineHeight * k), color = Room.Ink, maxLines = 1, softWrap = false)
}

@Composable
private fun Swatches(face: Face, look: Map<String, String>, pager: PagerState, onLook: (Face, Map<String, String>) -> Unit) {
    val living = LocalShelf.current[face]
    Box(Modifier.fillMaxWidth().height(64.dp).graphicsLayer { alpha = (1f - abs(pager.currentPageOffsetFraction) * 2.3f).coerceIn(0f, 1f) }) {
        val main = living?.sent?.let { all -> all.firstOrNull { it.kind == FaceSetting.Kind.COLOR } ?: all.firstOrNull() }
        if (living != null && main != null) Prints(living, main, look, { onLook(face, look + (main.id to it)) })
    }
}

@Composable
private fun Bottom(face: Face, look: Map<String, String>, wrist: Wrist, locks: Locks, onWear: (Face) -> Unit, onStudio: (Face) -> Unit) {
    Row(Modifier.fillMaxWidth().padding(start = 24.dp, end = 24.dp, bottom = 16.dp), Arrangement.Center, Alignment.CenterVertically) {
        RoundButton(Icons.Looks, "Change the look", { onStudio(face) }, filled = true, large = true)
        Spacer(Modifier.width(12.dp))
        WearButton(face, look, wrist, locks, { onWear(face) }, Modifier.weight(1f, fill = false))
    }
}

/** What is still locked, and what it costs to open it. */
data class Locks(val rights: Rights = Rights(), val counter: Counter = Counter()) {
    fun on(face: Face) = !rights.has(face)
    fun price(face: Face): String? = counter[FaceCatalog.groupOf(face).id]
}

/** "Put it on my watch", or the quiet news that it is there, or what it costs. */
@Composable
fun WearButton(face: Face, look: Map<String, String>, wrist: Wrist, locks: Locks, onWear: () -> Unit, modifier: Modifier = Modifier) {
    val living = LocalShelf.current[face]
    val worn = wrist.worn
    val same = worn?.faceId == face.id && living != null && living.full(worn.choices) == living.full(look)
    when {
        // The app may hold a newer drawing of the same look than the watch does, so it can always go again.
        same && !locks.on(face) -> BigButton("On your wrist. Send again", onWear, modifier, Tone.QUIET, Icons.Check)
        same -> BigButton("On your wrist", {}, modifier, Tone.QUIET, Icons.Check, enabled = false)
        // The price is that of the group. The button says so, or people think that one face costs this much.
        locks.on(face) -> FaceCatalog.groupOf(face).paid.size.let { n ->
            BigButton(locks.price(face)?.let { "$n faces for $it" } ?: "Unlock $n faces", onWear, modifier, icon = Icons.Lock, under = "This one and ${n - 1} more")
        }
        worn?.faceId == face.id -> BigButton("Put this look on my watch", onWear, modifier)
        else -> BigButton("Put it on my watch", onWear, modifier)
    }
}
