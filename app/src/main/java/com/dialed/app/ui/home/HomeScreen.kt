package com.dialed.app.ui.home

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.Orientation
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.requiredSize
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.PageSize
import androidx.compose.foundation.pager.PagerDefaults
import androidx.compose.foundation.pager.PagerSnapDistance
import androidx.compose.foundation.pager.PagerState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.MutableState
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.layout.boundsInParent
import androidx.compose.ui.layout.onPlaced
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import androidx.compose.ui.unit.times
import androidx.compose.ui.zIndex
import com.dialed.app.Knock
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Find
import com.dialed.app.catalog.Group
import com.dialed.app.model.WatchConnection
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalNow
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Dial
import com.dialed.app.ui.parts.HeartButton
import com.dialed.app.ui.parts.Hearts
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.Roll
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.flies
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.marks
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.setup.Creep
import com.dialed.app.ui.setup.rememberWait
import com.dialed.app.ui.stage.FaceName
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.Top
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.launch
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** The id of the tray with the faces that have a heart. It is no group of the shop. */
private const val LOVED = "loved"

/** So many faces a person puts on the wrist before the first page shows a price. Soleil does not count: the setup puts it there. */
private const val TRY = 3

/** A group on the first page, and those of its [faces] that fit what the person looks for. */
internal class Drawer(val group: Group, val faces: List<Face>)

/** The trays of the first page: the faces with a heart come first, then the groups. A group without a fitting face is not there. */
internal fun traysOf(hearts: Hearts, find: Find = Find()): List<Drawer> {
    val loved = hearts.ids.mapNotNull { id -> FaceCatalog.faces.firstOrNull { it.id == id } }
    val groups = if (loved.isEmpty()) FaceCatalog.groups else listOf(Group(LOVED, "Favourites", "The faces with your heart", loved)) + FaceCatalog.groups
    val fit = find.faces.toSet()
    return groups.map { g -> Drawer(g, if (find.on) g.faces.filter { it in fit } else g.faces) }.filter { it.faces.isNotEmpty() }
}

/**
 * The first page: the groups, one below the other. Each is a tray that turns: the watch in the middle is large and alive,
 * its neighbours wait at the sides, and the light of the group is the light of the watch in the middle.
 * [spots] remembers which watch each tray showed, so that a person who comes back finds everything as it was.
 */
@Composable
fun HomeScreen(
    looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, lean: Lean?,
    onFace: (Face) -> Unit, onGroup: (Group) -> Unit, onEverything: () -> Unit, onMore: () -> Unit, onSetup: () -> Unit,
    list: LazyListState = rememberLazyListState(), unfinished: Boolean = false, since: Long? = null,
    spots: MutableMap<String, Int> = remember { HashMap() }, onWall: () -> Unit = {},
    hearts: Hearts = Hearts(), /** A face was opened from the tray of favourites. */ onHeartFace: (Face) -> Unit = onFace,
    knock: Knock = Knock.NONE, onUpdate: () -> Unit = {},
    /** The card with the offer was not closed yet. */ offer: Boolean = true, onOfferClosed: () -> Unit = {},
    /** What the person looks for: only these faces are here. */ find: Find = Find(), onFind: (Find) -> Unit = {}, onColour: () -> Unit = {},
) {
    val safe = WindowInsets.safeDrawing.asPaddingValues()
    val way = LocalLayoutDirection.current
    val left = safe.calculateStartPadding(way)
    val right = safe.calculateEndPadding(way)
    val start = 24.dp + left
    val end = 24.dp + right
    val groups = remember(hearts, find) { traysOf(hearts, find) }
    // The favourite in the middle. The same watch can also be in the middle of its group: only one of the two may fly.
    val loved = remember { mutableStateOf<String?>(null) }
    // First try, then buy: until some faces were on the wrist, a group says "1 free" and not what it costs. A tap on a locked face still
    // opens the shop, with every price. A person who bought something before sees the prices at once.
    val tried = (wrist.ever - FaceCatalog.first.id).size
    val priced = tried >= TRY || locks.rights.owned.isNotEmpty()
    // Not for a watch that cannot wear them.
    val offered = offer && !find.on && tried >= TRY && !locks.rights.full && !wrist.status.isUnsupported
    val foot = safe.calculateBottomPadding()
    val lead = if (unfinished || wrist.status.old) 1 else 0
    val scope = rememberCoroutineScope()
    val hand = rememberTouch()
    val still = LocalStill.current
    // The group that the eye reads now: the last one that begins above a line a third down the page.
    val at by remember(list, lead, groups.size) {
        derivedStateOf {
            val info = list.layoutInfo
            val line = info.viewportStartOffset + (info.viewportEndOffset - info.viewportStartOffset) * 0.36f
            ((info.visibleItemsInfo.lastOrNull { it.offset <= line }?.index ?: 0) - lead).coerceIn(groups.indices)
        }
    }
    // The next group comes under the eye: one clear click among the small ones.
    LaunchedEffect(list, groups, lead) { snapshotFlow { at }.drop(1).collect { if (list.isScrollInProgress) hand.step() } }
    val top: @Composable (Modifier) -> Unit = { m -> Box(m) { Top(wrist, null, onMore, onSetup) } }
    val rail: @Composable (Modifier) -> Unit = { m ->
        Rail(groups.map { it.group.name }, at, onWall, m) { i ->
            hand.step()
            scope.launch { if (still) list.scrollToItem(i + lead) else list.animateScrollToItem(i + lead) }
        }
    }
    Column(Modifier.fillMaxSize().background(Room.Black).padding(top = safe.calculateTopPadding())) {
        if (LocalWide.current) Row(Modifier.padding(start = left, end = right), verticalAlignment = Alignment.CenterVertically) { rail(Modifier.weight(1f)); top(Modifier.width(280.dp)) }
        else { top(Modifier.padding(start = left, end = right)); rail(Modifier.padding(start = left, end = right)) }
        if (find.on) Found(find, { onFind(Find()) }, Modifier.padding(start = left, end = right))
        Box(Modifier.weight(1f)) {
            LazyColumn(Modifier.fillMaxSize().clicks(), list, contentPadding = PaddingValues(top = 6.dp, bottom = foot + 104.dp)) {
                if (unfinished) item("setup") { Unfinished(wrist, since, onSetup, Modifier.padding(start = start - 8.dp, end = end - 8.dp, top = 8.dp, bottom = 8.dp)) }
                else if (wrist.status.old) item("update") { Older(wrist, knock, onUpdate, Modifier.padding(start = start - 8.dp, end = end - 8.dp, top = 8.dp, bottom = 8.dp)) }
                items(groups, key = { it.group.id }) { tray ->
                    val it = tray.group
                    // The card is a part of the first group and no item of its own: so the names of the groups still count the items.
                    Column {
                        key(find) { Tray(it, tray.faces, looks, wrist, locks, priced, lean, start, end, spots, if (it.id == LOVED) onHeartFace else onFace, onGroup, hearts, loved, find) }
                        if (it.id == FaceCatalog.groups[0].id) AnimatedVisibility(offered, exit = shrinkVertically(tween(if (still) 0 else 320, easing = Motion.Out)) + fadeOut(tween(if (still) 0 else 200))) {
                            OfferCard(tried, locks, onEverything, onOfferClosed, Modifier.padding(start = start - 8.dp, end = end - 8.dp, top = 6.dp, bottom = 14.dp))
                        }
                    }
                }
                if (locks.rights.full && !find.on) item("all") { End(wrist, onFace, Modifier.padding(start = start, end = end, top = 36.dp)) }
            }
            // What scrolls goes softly under the names of the groups.
            Box(Modifier.fillMaxWidth().height(16.dp).drawBehind { drawRect(Brush.verticalGradient(listOf(Room.Black, Color.Transparent))) })
            // The bar stands where the wall has it. On a wide page it keeps to the side, so the watches stay free.
            val wide = LocalWide.current
            Box((if (wide) Modifier.align(Alignment.BottomStart).width(340.dp + left) else Modifier.align(Alignment.BottomCenter).fillMaxWidth().drawBehind {
                drawRect(Brush.verticalGradient(0f to Color.Transparent, 0.5f to Room.Black.copy(alpha = 0.82f), 1f to Room.Black))
            }).padding(start = start, end = if (wide) 0.dp else end, top = 36.dp, bottom = foot + 16.dp)) { FindBar(find, onFind, onColour) }
        }
    }
}

/** The names of the groups. The gold follows the page; a tap goes there. The first button opens the wall of all watches. */
@Composable
private fun Rail(names: List<String>, at: Int, onWall: () -> Unit, modifier: Modifier, onPick: (Int) -> Unit) {
    Row(modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        RoundButton(Icons.Wall, "All faces at once", onWall, Modifier.padding(start = 14.dp, end = 12.dp), filled = true)
        val scroll = rememberScrollState()
        val places = remember(names) { mutableStateListOf<Rect>().apply { repeat(names.size) { add(Rect.Zero) } } }
        val here = places.getOrElse(at) { Rect.Zero }
        LaunchedEffect(at, here, scroll.viewportSize) {
            if (here != Rect.Zero) scroll.animateScrollTo((here.center.x - scroll.viewportSize / 2f).toInt().coerceIn(0, scroll.maxValue), Motion.settle())
        }
        // The side that leads runs ahead of the other, so the gold stretches a little on its way.
        val old = remember { intArrayOf(at, at) }
        if (old[1] != at) { old[0] = old[1]; old[1] = at }
        val onward = at >= old[0]
        val fast = spring<Float>(0.86f, 620f)
        val slow = spring<Float>(0.86f, 260f)
        val from = animateFloatAsState(here.left, if (onward) slow else fast, label = "from")
        val to = animateFloatAsState(here.right, if (onward) fast else slow, label = "to")
        Row(
            Modifier.weight(1f).clicks(Orientation.Horizontal, 44.dp).horizontalScroll(scroll).padding(end = 16.dp).drawBehind {
                val high = 36.dp.toPx()
                val long = to.value - from.value
                if (long > high / 2) drawRoundRect(Room.Gold, Offset(from.value, (size.height - high) / 2), Size(long, high), CornerRadius(high / 2))
            },
        ) {
            names.forEachIndexed { i, n ->
                val ink by animateColorAsState(if (i == at) Room.OnGold else Room.Soft, tween(200), label = "ink")
                Box(
                    Modifier.onPlaced { places[i] = it.boundsInParent() }.heightIn(min = 48.dp)
                        .clickable(remember { MutableInteractionSource() }, null, role = Role.Tab) { onPick(i) }
                        .semantics { selected = i == at }.padding(horizontal = 15.dp),
                    contentAlignment = Alignment.Center,
                ) { Text(n, style = Voice.Label, color = ink, maxLines = 1) }
            }
        }
    }
}

@Composable
private fun Tray(
    group: Group, faces: List<Face>, looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, priced: Boolean, lean: Lean?, start: Dp, end: Dp,
    spots: MutableMap<String, Int>, onFace: (Face) -> Unit, onGroup: (Group) -> Unit, hearts: Hearts, loved: MutableState<String?>, find: Find,
) {
    val pager = rememberPagerState((spots[group.id] ?: 0).coerceIn(faces.indices)) { faces.size }
    val hand = rememberTouch()
    LaunchedEffect(pager) { snapshotFlow { pager.currentPage }.drop(1).collect { hand.tick() } }
    LaunchedEffect(pager) { snapshotFlow { pager.settledPage }.collect { if (spots[group.id].let { old -> old != null && old != it }) hand.step(); spots[group.id] = it } }

    // A heart that goes takes its face out of the favourites: for a moment the page can lie behind the last one.
    val page = pager.currentPage.coerceIn(faces.indices)
    val here = faces[page]
    val ahead by remember { derivedStateOf { pager.currentPageOffsetFraction >= 0f } }
    val near = faces[(page + if (ahead) 1 else -1).coerceIn(faces.indices)]
    if (group.id == LOVED) {
        SideEffect { loved.value = here.id }
        DisposableEffect(Unit) { onDispose { loved.value = null } }
    }
    val light by lightOf(here, looks[here.id].orEmpty())
    val next by lightOf(near, looks[near.id].orEmpty())
    Column(
        Modifier.fillMaxWidth().drawBehind {
            // A wide oval that is dark again at the edges of this part, so that the light of one group ends before the next.
            val l = lerp(light, next, abs(pager.currentPageOffsetFraction))
            val c = Offset(size.width * 0.5f, size.height * 0.52f)
            val far = size.height * 0.48f
            scale(1.5f, 1f, c) {
                drawCircle(Brush.radialGradient(0f to l.copy(alpha = 0.46f), 0.45f to l.copy(alpha = 0.22f), 0.75f to l.copy(alpha = 0.06f), 1f to Color.Transparent, center = c, radius = far), far, c)
            }
        }.padding(top = 16.dp, bottom = 18.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Row(Modifier.fillMaxWidth().padding(start = start, end = end), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) { // on a small phone with a long price the sign goes below the name, and the name stays whole
                    Text(group.name, Modifier.semantics { heading() }, style = Voice.Group, color = Room.Ink)
                    if (group.fresh) Text("New", Modifier.align(Alignment.CenterVertically).background(Room.Gold.copy(alpha = 0.18f), CircleShape).padding(horizontal = 9.dp, vertical = 2.dp), style = Voice.Small, color = Room.Gold)
                }
                Text(group.line, style = Voice.Small, color = Room.Soft)
            }
            if (group.id != LOVED && !find.free) { // a price beside a free face reads as the price of that face
                if (priced || locks.rights.has(group)) Price(locks.rights.has(group), locks.counter[group.id], group) { onGroup(group) }
                else if (group.free in faces) OneFree(group) { onFace(group.free) }
            }
        }
        Spacer(Modifier.height(10.dp))
        Watches(faces, pager, looks, wrist, locks, lean, onFace) { group.id == LOVED || it.id != loved.value }
        Box(Modifier.fillMaxWidth()) {
            Name(here, pager, wrist, locks)
            HeartButton(here, hearts, Modifier.align(Alignment.CenterEnd).padding(end = end - 4.dp))
        }
        // Where you are in the group; gold are the ones that were on your wrist.
        val worn = faces.count { it.id in wrist.ever }
        Row(Modifier.padding(top = 10.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            Canvas(Modifier.size((faces.size * 11).dp, 16.dp)) { marks(faces.size, page + pager.currentPageOffsetFraction) { faces[it].id in wrist.ever } }
            if (find.on && group.id != LOVED) Text(find.part(faces.size, group.faces.size), style = Voice.Small, color = Room.Soft)
            else if (worn > 0 && !find.on) Roll("$worn of ${faces.size} worn", Voice.Small, Room.Soft)
        }
    }
}

/**
 * The watches of a tray. [big]: how large the middle one is; [part]: the way from one to the next, as a part of that. The ones at
 * the sides get [dark]. Without [onFace] a tap only turns the tray.
 */
@Composable
internal fun Watches(
    faces: List<Face>, pager: PagerState, looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, lean: Lean?, onFace: ((Face) -> Unit)?,
    big: Dp? = null, part: Float = 0.78f, dark: Float = 0f, flies: (Face) -> Boolean = { false },
) {
    val scope = rememberCoroutineScope()
    val still = LocalStill.current
    val hand = rememberTouch()
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val big = big ?: if (LocalWide.current) 200.dp else min(maxWidth * 0.57f, 244.dp)
        val step = big * part
        HorizontalPager(
            pager, Modifier.fillMaxWidth().height(big + 10.dp), PaddingValues(horizontal = (maxWidth - step) / 2), PageSize.Fixed(step),
            flingBehavior = PagerDefaults.flingBehavior(pager, PagerSnapDistance.atMost(5)), key = { faces[it].id }, verticalAlignment = Alignment.CenterVertically,
        ) { page ->
            val face = faces[page]
            val middle = page == pager.currentPage
            val news = when { face.id == wrist.worn?.faceId -> ", on your wrist"; face.free -> ", free"; locks.on(face) -> ", locked"; else -> "" } + if (face.fresh) ", new" else ""
            val touch = remember { MutableInteractionSource() }
            Box(
                Modifier.size(step, big).zIndex(if (middle) 1f else 0f)
                    .clickable(touch, null, enabled = onFace != null || !middle, role = Role.Button) {
                        hand.press()
                        // A watch at the side first comes to the middle, and opens from there.
                        if (page == pager.currentPage) onFace?.invoke(face)
                        else scope.launch {
                            if (still) pager.scrollToPage(page) else pager.animateScrollToPage(page, animationSpec = tween(240, easing = Motion.Out))
                            onFace?.invoke(face)
                        }
                    }
                    .semantics(mergeDescendants = true) { contentDescription = "${face.name}, ${face.kind}$news" },
                contentAlignment = Alignment.Center,
            ) {
                LiveWatch(
                    face, looks[face.id].orEmpty(),
                    // Larger than the watch, so that its shadow has room in the picture that gets dark.
                    Modifier.requiredSize(big * 1.3f).graphicsLayer {
                        val o = abs(pager.getOffsetDistanceInPages(page))
                        val k = 1f - 0.36f * o.coerceAtMost(1f) - 0.12f * (o - 1f).coerceIn(0f, 1f)
                        scaleX = k; scaleY = k
                        if (dark > 0f && o > 0.01f) compositingStrategy = CompositingStrategy.Offscreen // the dark lies only on the watch, not round it
                    }.drawWithContent {
                        drawContent()
                        val o = abs(pager.getOffsetDistanceInPages(page))
                        if (dark > 0f && o > 0.01f) drawRect(Color.Black, alpha = dark * o.coerceAtMost(1f), blendMode = BlendMode.SrcAtop)
                    }.padding(big * 0.15f).gives(touch).flies(face, middle && flies(face)),
                    if (middle) lean else null, running = middle, everyFrames = 2,
                )
            }
        }
    }
}

/** The name of the watch in the middle and the one thing to know about it. It goes and comes with the turning of the tray. */
@Composable
private fun Name(face: Face, pager: PagerState, wrist: Wrist, locks: Locks) {
    Column(
        Modifier.fillMaxWidth().padding(top = 4.dp).graphicsLayer {
            val f = pager.currentPageOffsetFraction
            alpha = (1f - abs(f) * 2.2f).coerceIn(0f, 1f); translationX = -f * size.width * 0.28f
        }.clearAndSetSemantics { },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        // One height for all the names: the letters differ, the line below them does not.
        Box(Modifier.height(34.dp * minOf(LocalDensity.current.fontScale, 1.15f)), contentAlignment = Alignment.Center) {
            FaceName(face, Modifier.wrapContentHeight(unbounded = true), scale = 0.56f)
        }
        FaceNews(face, face.id == wrist.worn?.faceId, locks.on(face))
    }
}

/** On your wrist, free, new, or what kind of watch it is; with a lock when it is not theirs yet. */
@Composable
internal fun FaceNews(face: Face, worn: Boolean, locked: Boolean) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
        if (worn || locked) Icon(if (worn) Icons.Check else Icons.Lock, null, Modifier.size(15.dp), tint = if (worn) Room.Gold else Room.Soft)
        val words = when { worn -> "On your wrist"; face.free -> "${face.kind}, free"; face.fresh -> "${face.kind}, new"; else -> face.kind }
        Text(words, style = Voice.Small, color = if (worn) Room.Gold else if (face.free || face.fresh) Room.Ink else Room.Soft, maxLines = 1)
    }
}

/** Before the prices: one face of each group is free, and a tap opens it. */
@Composable
private fun OneFree(group: Group, onClick: () -> Unit) {
    val touch = remember { MutableInteractionSource() }
    val hand = rememberTouch()
    Box(
        Modifier.gives(touch, 0.92f).clip(CircleShape).clickable(touch, ripple(color = Room.Ink), role = Role.Button) { hand.press(); onClick() }.defaultMinSize(minHeight = 48.dp)
            .semantics { contentDescription = "1 face of ${group.name} is free: ${group.free.name}" },
        contentAlignment = Alignment.Center,
    ) {
        Text("1 free", Modifier.border(1.dp, Room.Gold.copy(alpha = 0.6f), CircleShape).padding(horizontal = 16.dp, vertical = 8.dp).clearAndSetSemantics { }, style = Voice.Button, color = Room.Gold, maxLines = 1)
    }
}

/** What the group costs, or that it is open. */
@Composable
private fun Price(open: Boolean, price: String?, group: Group, onClick: () -> Unit) {
    if (open) Row(Modifier.defaultMinSize(minHeight = 48.dp), Arrangement.spacedBy(6.dp), Alignment.CenterVertically) {
        Icon(Icons.Check, null, Modifier.size(18.dp), tint = Room.Gold)
        Text("Unlocked", style = Voice.Label, color = Room.Ink)
    } else {
        val touch = remember { MutableInteractionSource() }
        val hand = rememberTouch()
        Box(
            Modifier.gives(touch, 0.92f).clip(CircleShape).clickable(touch, ripple(color = Room.Ink), role = Role.Button) { hand.press(); onClick() }.defaultMinSize(minHeight = 48.dp)
                .semantics { contentDescription = "Unlock ${group.name}, ${group.paid.size} faces" + (price?.let { ", $it" } ?: "") },
            contentAlignment = Alignment.Center,
        ) {
            Box(Modifier.clip(CircleShape).background(Room.Gold).padding(horizontal = 16.dp, vertical = 8.dp).clearAndSetSemantics { }) {
                Text(price ?: "Unlock", style = Voice.Button, color = Room.OnGold, maxLines = 1)
            }
        }
    }
}

/** The setup is not at its end: this says what is left, and one tap goes on. [since]: from then on the watch loads Dialed. */
@Composable
private fun Unfinished(wrist: Wrist, since: Long?, onSetup: () -> Unit, modifier: Modifier) = Column(
    modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(Room.Fill).border(1.dp, Room.Line, RoundedCornerShape(28.dp)).padding(20.dp),
    horizontalAlignment = Alignment.CenterHorizontally,
) {
    val name = wrist.status.deviceName ?: "your watch"
    val wait by rememberWait(since)
    val loads = since != null && wrist.status.connection == WatchConnection.APP_MISSING
    Text(if (loads) "Your watch gets Dialed" else "Finish the setup", Modifier.semantics { heading() }, style = Voice.Group, color = Room.Ink)
    Text(
        when (wrist.status.connection) {
            WatchConnection.APP_MISSING -> if (loads) "Tap Install on $name. You can look at faces until it is there." else "Put the Dialed app on $name. Then faces can go to your wrist."
            WatchConnection.NEEDS_SETUP -> "Dialed on $name asks for a yes. You do this one time."
            else -> "Connect your watch, so that faces can go to your wrist."
        },
        Modifier.padding(top = 6.dp), style = Voice.Say, color = Room.Soft,
    )
    if (loads) Creep({ wait }, Modifier.padding(top = 18.dp, start = 4.dp, end = 4.dp))
    BigButton(if (loads) "See how far it is" else "Set up my watch", onSetup, Modifier.padding(top = 18.dp))
}

/** The phone has the new Dialed, the watch has not: Google Play brings it there by itself, but often days later. */
@Composable
private fun Older(wrist: Wrist, knock: Knock, onUpdate: () -> Unit, modifier: Modifier) = Column(
    modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(Room.Fill).border(1.dp, Room.Line, RoundedCornerShape(28.dp)).padding(20.dp),
    horizontalAlignment = Alignment.CenterHorizontally,
) {
    Text("Update Dialed on your watch", Modifier.semantics { heading() }, style = Voice.Group, color = Room.Ink)
    Text(olderSays(wrist.status.deviceName ?: "your watch", knock), Modifier.padding(top = 6.dp), style = Voice.Say, color = Room.Soft)
    BigButton(when (knock) { Knock.KNOCKING -> "Opening it"; Knock.NONE -> "Open it on my watch"; else -> "Open it again" }, onUpdate, Modifier.padding(top = 18.dp))
}

/** What to do on the watch, before and after the tap. Also for the page "More". */
internal fun olderSays(name: String, knock: Knock) = when (knock) {
    Knock.OPENED -> "Look at your watch now. Tap Update there."
    Knock.NO_ANSWER -> "Your watch did not open it. Open the Play Store there, look for Dialed and tap Update."
    else -> "Your phone has the new Dialed, but $name still has an older one. One tap opens the update there."
}

/**
 * The offer for all faces: one card below the first group, and only for a person who has tried [TRY] faces. It has no price: that
 * stands in the shop, one tap away. (Until 1.9.0 a bar with the price stood over the foot of the page all the time: "too much in the face".)
 */
@Composable
private fun OfferCard(tried: Int, locks: Locks, onAll: () -> Unit, onClosed: () -> Unit, modifier: Modifier) = Box(
    modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(Room.Sheet).border(1.dp, Room.Line, RoundedCornerShape(28.dp)),
) {
    val shut = FaceCatalog.groups.filter { !locks.rights.has(it) }
    Column(Modifier.fillMaxWidth().padding(20.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Row(horizontalArrangement = Arrangement.spacedBy((-10).dp)) {
            shut.take(if (LocalConfiguration.current.screenWidthDp < 390) 5 else 6).forEach { g -> Dial(g.paid.first(), Modifier.size(54.dp).border(3.dp, Room.Sheet, CircleShape).padding(3.dp)) }
        }
        Text("You tried $tried faces", Modifier.padding(top = 14.dp).semantics { heading() }, style = Voice.Group, color = Room.Ink, textAlign = TextAlign.Center)
        Text("${shut.sumOf { it.paid.size }} more wait for you. Unlock one group, or all of them.", Modifier.widthIn(max = 320.dp).padding(top = 6.dp), style = Voice.Say, color = Room.Soft)
        BigButton("See the offer", onAll, Modifier.padding(top = 18.dp))
    }
    RoundButton(Icons.Close, "Close the offer", onClosed, Modifier.align(Alignment.TopEnd).padding(4.dp))
}

/**
 * The end of the collections, for a person who has all of them: a dial with one mark for each face. Gold are the ones that
 * were on the wrist. In the middle waits one that was not; each day it is another one.
 */
@Composable
private fun End(wrist: Wrist, onFace: (Face) -> Unit, modifier: Modifier) {
    val faces = FaceCatalog.faces
    val now = LocalNow.current
    val rest = faces.filter { it.id !in wrist.ever }
    val day = remember { (now() / 86_400_000L).toInt() }
    val next = rest.ifEmpty { faces }.let { it[(day * 37) % it.size] } // 37: the next day brings another group
    val hand = rememberTouch()
    val touch = remember { MutableInteractionSource() }
    Column(modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            Modifier.gives(touch).size(232.dp).drawBehind {
                val far = size.minDimension / 2 - 8.dp.toPx()
                faces.forEachIndexed { i, f ->
                    val was = f.id in wrist.ever
                    val a = (i + 0.5f) / faces.size * 2 * PI.toFloat()
                    val long = (if (was) 7f else 4f).dp.toPx()
                    drawLine(
                        if (was) Room.Gold else Room.Ink.copy(alpha = 0.34f), Offset(center.x + (far - long) * sin(a), center.y - (far - long) * cos(a)), Offset(center.x + (far + long) * sin(a), center.y - (far + long) * cos(a)),
                        (if (was) 2.6f else 1.5f).dp.toPx(), StrokeCap.Round,
                    )
                }
            }.clip(CircleShape).clickable(touch, null, role = Role.Button) { hand.press(); onFace(next) }.semantics { contentDescription = "${next.name}, ${next.kind}" },
            contentAlignment = Alignment.Center,
        ) { Dial(next, Modifier.size(176.dp)) }
        Text(if (rest.isEmpty()) "You have worn all ${faces.size} faces" else "${faces.size - rest.size} of ${faces.size} worn", Modifier.padding(top = 20.dp).semantics { heading() }, style = Voice.Group, color = Room.Ink, textAlign = TextAlign.Center)
        Text(if (rest.isEmpty()) "How about ${next.name} again?" else "You have not worn ${next.name} yet.", Modifier.padding(top = 4.dp), style = Voice.Say, color = Room.Soft, textAlign = TextAlign.Center)
        TextLink("Look at ${next.name}", { onFace(next) }, Modifier.padding(top = 2.dp), color = Room.Gold)
    }
}
