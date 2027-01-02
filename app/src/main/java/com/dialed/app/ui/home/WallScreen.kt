package com.dialed.app.ui.home

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.VectorConverter
import androidx.compose.animation.core.animate
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.input.pointer.util.addPointerInputChange
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.Knock
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Find
import com.dialed.app.model.WatchConnection
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.GLASS
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.TextLink
import com.dialed.app.ui.parts.Touch
import com.dialed.app.ui.parts.comes
import com.dialed.app.ui.parts.flies
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.FaceName
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.Top
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice
import kotlin.math.exp
import kotlin.math.roundToInt
import kotlin.math.sqrt
import kotlin.random.Random
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

/** How much larger the watch in the middle is than its own place. */
private const val POP = 0.30f

/** Where the middle of the wall lies on the page, from the top. */
private const val EYE = 0.42f

/**
 * All watches at one time, close together as in a honeycomb. Push the wall anywhere: what comes to the middle grows, and the
 * wall always comes to rest with one watch in the middle, which then wakes up. "Surprise me" throws it, and it lands on any
 * of them. (That is free and there is nothing to win: only another way to look.) The wall has no end: behind the last watch the
 * first ones come again, so no side of it is ever empty.
 */
@Composable
fun WallScreen(
    all: List<Face>, looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, lean: Lean?, start: Face,
    onRest: (Face) -> Unit, onFace: (Face) -> Unit, onGroups: () -> Unit, random: Random = Random.Default,
    onMore: () -> Unit = {}, onSetup: () -> Unit = {}, unfinished: Boolean = false, since: Long? = null, knock: Knock = Knock.NONE, onUpdate: () -> Unit = {},
    /** What the person looks for; then [all] are the faces that fit. */ find: Find = Find(), onFind: (Find) -> Unit = {}, onColour: () -> Unit = {},
) {
    val still = LocalStill.current
    // A few faces do not fill a wall: they hang there more than once, so that no side of it is empty.
    val faces = remember(all) { if (all.size >= FULL_WALL) all else List((FULL_WALL + all.size - 1) / all.size * all.size) { all[it % all.size] } }
    val scope = rememberCoroutineScope()
    val hand = rememberTouch()
    val wide = LocalWide.current
    // On a wide page the words stand at the right side and the wall has the rest: nothing of it comes under a button.
    val page = LocalConfiguration.current
    val words = if (wide) minOf(380f, page.screenWidthDp * 0.48f - SIDE) else 0f
    val round = 2 * BEND_X * (page.screenWidthDp - if (wide) words + SIDE else 0f) / page.screenHeightDp
    val wall = remember(faces, round) { Wall(Tiles(faces.size, round), faces.indexOf(start).coerceAtLeast(0), still) }
    SideEffect { wall.hand = hand }
    LaunchedEffect(wall) { snapshotFlow { wall.rest }.collect { onRest(faces[it]) } }

    val face = faces[wall.rest]
    val light by lightOf(face, looks[face.id].orEmpty())
    val awake = animateFloatAsState(if (wall.moving) 0f else 1f, tween(if (wall.moving) 90 else 260), label = "awake")
    // The wall opens from the watch in the middle outwards.
    val bloom = remember(faces) { Animatable(if (still) 1f else 0f) }
    LaunchedEffect(bloom) { bloom.animateTo(1f, tween(900, easing = LinearEasing)) }
    val land = remember { Animatable(1f) }
    val toss: () -> Unit = {
        wall.go(scope) {
            surprise(random)
            hand.land()
            if (!still) launch { land.snapTo(1.10f); land.animateTo(1f, Motion.bounce()) }
        }
    }

    BoxWithConstraints(Modifier.fillMaxSize().room(EYE) { light }) {
        val room = if (wide) maxWidth - (words + SIDE).dp else maxWidth
        val bead = if (wide) min(maxHeight * 0.40f, 200.dp) else min(maxWidth * 0.37f, maxHeight * 0.21f)
        val cell = with(LocalDensity.current) { (bead * 1.03f).toPx() }
        wall.notch = 40.dp / (bead * 1.03f)
        val eye = with(LocalDensity.current) { Offset(room.toPx() * 0.5f, maxHeight.toPx() * (if (wide) 0.5f else EYE)) }
        val across = with(LocalDensity.current) { room.toPx() }
        val lens = remember(wall, cell, constraints, across) { Lens(across * BEND_X / cell, constraints.maxHeight * 0.50f / cell, wall.tiles) }
        val edge = if (wide) across - eye.x else Float.MAX_VALUE

        Box(
            Modifier.fillMaxSize().pointerInput(wall, cell) {
                val speed = VelocityTracker()
                detectDragGestures(
                    onDragStart = { wall.hold(); speed.resetTracking() },
                    onDragEnd = { val v = speed.calculateVelocity(); wall.go(scope) { fling(Offset(-v.x / cell, -v.y / cell)) } },
                    onDragCancel = { wall.go(scope) { fling(Offset.Zero) } },
                ) { change, by -> change.consume(); speed.addPointerInputChange(change); wall.push(Offset(-by.x / cell, -by.y / cell)) }
            },
        ) {
            Beads(faces, if (find.on) looks else emptyMap(), wall, lens, bead, cell, eye, edge, wrist, locks, { bloom.value }, { hand.press(); onFace(it) }) { i -> wall.go(scope) { glide(i) } }
            // The one in the middle is a whole watch and alive. While the wall moves it is a still picture like the others.
            val whole = bead * (1f + POP)
            key(face.id) {
                LiveWatch(
                    face, looks[face.id].orEmpty(),
                    Modifier.offset { IntOffset((eye.x - whole.toPx() / 2).toInt(), (eye.y - whole.toPx() / 2).toInt()) }.size(whole)
                        .graphicsLayer {
                            val d = wall.away(wall.rest)
                            val at = lens.place(d) * cell
                            val k = lens.size(d) / (1f + POP) * land.value
                            translationX = at.x; translationY = at.y; scaleX = k; scaleY = k; alpha = awake.value
                        }.flies(face),
                    lean, running = !wall.moving,
                )
            }
        }

        val shade = Modifier.drawBehind { drawRect(Brush.verticalGradient(0f to Color.Transparent, 0.42f to Room.Black.copy(alpha = 0.86f), 1f to Room.Black)) }
        // On a wide page the words stand at the right side, so the wall goes dark there.
        if (wide) Box(Modifier.align(Alignment.CenterEnd).fillMaxHeight().width((words + SIDE + 56f).dp).drawBehind { drawRect(Brush.horizontalGradient(0f to Color.Transparent, 56f / (words + SIDE + 56f) to Room.Black.copy(alpha = 0.9f), 1f to Room.Black)) })
        val worn = all.count { it.id in wrist.ever }
        // What the watch still needs. The collections have a card for it; here it is one line, so the wall stays free.
        val loads = since != null && wrist.status.connection == WatchConnection.APP_MISSING
        val need: (@Composable ColumnScope.() -> Unit)? = when {
            unfinished -> { { Need(if (loads) "Your watch gets Dialed" else "Finish the setup", onSetup) } }
            wrist.status.old -> { { Need(if (knock == Knock.KNOCKING) "Opening it on your watch" else "Update Dialed on your watch", onUpdate) } }
            else -> null
        }
        // On a wide page the title stands with the other words, so there the top of the wall may stay light.
        val top = if (wide) Brush.verticalGradient(0f to Room.Black.copy(alpha = 0.9f), 0.45f to Room.Black.copy(alpha = 0.45f), 1f to Color.Transparent)
        else Brush.verticalGradient(0f to Room.Black, 0.55f to Room.Black.copy(alpha = 0.95f), 0.74f to Room.Black.copy(alpha = 0.86f), 1f to Color.Transparent)
        val title: @Composable (Modifier) -> Unit = { m ->
            Column(m.comes().heightIn(min = 48.dp), Arrangement.Center, Alignment.CenterHorizontally) {
                Text(if (find.on) find.title else "All ${all.size} faces", Modifier.semantics { heading() }, style = Voice.Title, color = Room.Ink, textAlign = TextAlign.Center)
                if (find.shade != null) TextLink("All ${FaceCatalog.faces.size} faces", { onFind(Find()) }, color = Room.Gold)
                else if (wide && need != null) need() else if (find.on) Text("One in each collection", style = Voice.Small, color = Room.Soft)
                else Text(if (worn == 0) "Push the wall, tap a watch" else "You have worn $worn", style = Voice.Small, color = if (worn == 0) Room.Soft else Room.Gold)
            }
        }
        Column(Modifier.fillMaxWidth().drawBehind { drawRect(top) }.safeDrawingPadding().padding(bottom = 40.dp)) {
            Top(wrist, null, onMore, onSetup)
            // The button stands where the other view has its own: one place to go to and fro.
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), Arrangement.spacedBy(8.dp), Alignment.Top) { // a longer title grows down, the buttons stay
                RoundButton(Icons.Groups, "Show the collections", onGroups, filled = true)
                if (!wide) title(Modifier.weight(1f))
                if (!wide) Spacer(Modifier.size(48.dp)) // so that the title stands in the middle
            }
            if (!wide && need != null) need()
        }
        Column(
            (if (wide) Modifier.align(Alignment.CenterEnd).width((words + SIDE).dp).padding(end = SIDE.dp) else Modifier.align(Alignment.BottomCenter).then(shade).padding(top = 64.dp, start = 24.dp, end = 24.dp)).safeDrawingPadding().fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            if (wide) title(Modifier.padding(bottom = 14.dp))
            // The name opens the face, as the watch does.
            val touch = remember { MutableInteractionSource() }
            Column(
                Modifier.graphicsLayer { alpha = awake.value; translationY = (1f - awake.value) * 10.dp.toPx() }.gives(touch)
                    .clickable(touch, null, enabled = !wall.moving, role = Role.Button) { hand.press(); onFace(face) }.semantics { contentDescription = "Look at ${face.name}" }.padding(horizontal = 16.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.height(48.dp * minOf(LocalDensity.current.fontScale, 1.15f)), contentAlignment = Alignment.Center) { FaceName(face, Modifier.wrapContentHeight(unbounded = true), scale = 0.78f) }
                    Icon(Icons.Go, null, Modifier.padding(start = 2.dp).size(24.dp), tint = Room.Gold)
                }
                FaceNews(face, face.id == wrist.worn?.faceId, locks.on(face))
            }
            Spacer(Modifier.height(18.dp))
            FindBar(find, onFind, onColour, Modifier.comes(2).padding(bottom = 16.dp), toss)
        }
    }
}

/** One golden line under the title: a thing to do before faces can go to the watch. */
@Composable
private fun ColumnScope.Need(words: String, onTap: () -> Unit) {
    val hand = rememberTouch()
    Box(
        Modifier.align(Alignment.CenterHorizontally).comes(1).padding(top = 6.dp).heightIn(min = 48.dp)
            .clickable(remember { MutableInteractionSource() }, null, role = Role.Button) { hand.press(); onTap() },
        contentAlignment = Alignment.Center,
    ) {
        Text(words, Modifier.clip(CircleShape).background(Room.Gold.copy(alpha = 0.16f)).border(1.dp, Room.Gold.copy(alpha = 0.55f), CircleShape).padding(horizontal = 18.dp, vertical = 9.dp), style = Voice.Label, color = Room.Gold)
    }
}

/** All the still watches. They are made one time; after that only their places change, so a moving wall costs almost nothing. */
@Composable
private fun Beads(
    faces: List<Face>, looks: Map<String, Map<String, String>>, wall: Wall, lens: Lens, bead: Dp, cell: Float, eye: Offset, edge: Float, wrist: Wrist, locks: Locks, bloom: () -> Float, onFace: (Face) -> Unit, onGlide: (Int) -> Unit,
) = faces.forEachIndexed { i, f ->
    key(i, f.id) {
        val news = when { f.id == wrist.worn?.faceId -> ", on your wrist"; f.free -> ", free"; locks.on(f) -> ", locked"; else -> "" } + if (f.fresh) ", new" else ""
        Bead(
            f, looks[f.id].orEmpty(), f.id in wrist.ever,
            Modifier.offset { IntOffset((eye.x - bead.toPx() / 2).toInt(), (eye.y - bead.toPx() / 2).toInt()) }.size(bead)
                .graphicsLayer {
                    val d = wall.away(i)
                    val at = lens.place(d) * cell
                    val b = ((bloom() * 1.7f - wall.tiles.near(wall.spots[i] - wall.begin).getDistance() * 0.14f) * 2f).coerceIn(0f, 1f)
                    // Close to the words of a wide page a watch grows small, so that it never comes under them.
                    val k = minOf(lens.size(d) * (1f - (1f - b) * (1f - b)), (edge - at.x) * 2f / size.width).coerceAtLeast(0f)
                    translationX = at.x; translationY = at.y; scaleX = k; scaleY = k
                    alpha = if (k < 0.07f) 0f else 1f
                }
                // At the side: come to the middle. In the middle: open.
                .clickable(remember { MutableInteractionSource() }, null, role = Role.Button) { if (wall.middle == i) onFace(f) else onGlide(i) }
                .semantics { contentDescription = "${f.name}, ${f.kind}$news" },
        )
    }
}

/** A small still watch. One that was on the wrist has a gold edge. */
@Composable
private fun Bead(face: Face, look: Map<String, String>, worn: Boolean, modifier: Modifier) {
    val shelf = LocalShelf.current
    val from = LocalContext.current.resources
    val picture by produceState<ImageBitmap?>(null, face.id, look) { value = shelf.still(face, from, look) }
    Box(modifier.drawWithContent {
        val r = size.minDimension / 2
        drawCircle(BODY, r * 0.985f)
        drawCircle(EDGE, r * 0.95f, style = Stroke(r * 0.035f))
        drawContent()
        if (worn) drawCircle(Room.Gold, r * 0.97f, style = Stroke(r * 0.045f))
    }, contentAlignment = Alignment.Center) {
        Box(Modifier.fillMaxSize(GLASS).clip(CircleShape).background(Color.Black)) { picture?.let { Image(it, null, Modifier.fillMaxSize(), filterQuality = FilterQuality.Medium) } }
    }
}

/** With fewer faces than this, each of them hangs on the wall more than once. */
private const val FULL_WALL = 90

/** What a wide page keeps free at its right side, in dp. */
private const val SIDE = 24f

/** How far the wall bends to the sides, as a part of its width. */
private const val BEND_X = 0.68f

private val BODY = Color(0xFF242427)
private val EDGE = Color(0xFF5E5E64)

/**
 * Bends the flat wall: the middle is as large as it is, and the sides grow small and close. All in steps of one place.
 * Half a round of the wall away, where a watch leaves on one side and comes again on the other, it is too small to be seen.
 */
internal class Lens(private val wide: Float, private val high: Float, tiles: Tiles) {
    private val brim = tiles.round(wide, high) / 2
    private fun rho(d: Offset): Float { val x = d.x / wide; val y = d.y / high; return sqrt(x * x + y * y) }

    /** 1 on the very middle, almost 0 one place away: the watch that is chosen. */
    private fun chosen(d: Offset) = exp(-d.getDistanceSquared() / 0.22f)

    fun size(d: Offset): Float = rho(d).let { exp(-it) * ((brim - it) / (0.12f * brim)).coerceIn(0f, 1f) } * (1f + POP * chosen(d))

    fun place(d: Offset): Offset {
        val p = rho(d)
        if (p < 1e-4f) return d
        val far = d.getDistance()
        return d * ((1f - exp(-p)) / p) + d * (POP * 0.42f * (1f - chosen(d)) / far) // the others make room for the large one
    }
}

/**
 * Where the wall is, and how it moves. One movement at a time; a finger stops all of them. The [hand] feels all of it: small grains
 * over the way, one each [notch], a tick for each watch that passes the middle, and a click when it stands.
 */
@Stable
internal class Wall(val tiles: Tiles, start: Int, private val still: Boolean) {
    val spots = tiles.spots
    val begin = spots[start]
    var pan by mutableStateOf(begin)
        private set
    /** The watch that rested in the middle last. */
    var rest by mutableIntStateOf(start)
        private set
    var moving by mutableStateOf(false)
        private set
    val middle by derivedStateOf { nearest(pan) }
    private var job: Job? = null

    var hand: Touch? = null
    /** From one grain to the next, in steps of one place. */
    var notch = 0.3f
    private var grain = begin
    private var passed = start

    /** The way from the middle of the page to watch [i], the short way round. */
    fun away(i: Int): Offset = tiles.near(spots[i] - pan)

    /** Each movement goes through here. (Until 1.7.3 there was one weak tick for a whole watch that passed, and the click came long after the wall stood still.) */
    private fun move(to: Offset) {
        pan = to
        if (middle != passed) { passed = middle; grain = to; hand?.tick() }
        else if ((to - grain).getDistance() >= notch) { grain = to; hand?.grain() }
    }

    private fun nearest(p: Offset): Int = spots.indices.minBy { tiles.near(spots[it] - p).getDistanceSquared() }

    fun hold() { job?.cancel(); moving = true }

    fun push(by: Offset) = move(pan + by)

    fun go(scope: CoroutineScope, how: suspend Mover.() -> Unit) {
        job?.cancel()
        moving = true
        job = scope.launch { Mover(this).how() }
    }

    inner class Mover(scope: CoroutineScope) : CoroutineScope by scope {
        /** It runs on as it was pushed, and comes to rest on the watch that is nearest to where it would stop. */
        suspend fun fling(speed: Offset) {
            val on = speed * 0.22f
            val far = on.getDistance()
            glide(nearest(pan + if (far > 5f) on * (5f / far) else on), speed)
        }

        suspend fun glide(to: Int, speed: Offset = Offset.Zero) {
            var stands = false
            val goal = pan + away(to)
            if (still) move(goal)
            else animate(Offset.VectorConverter, pan, goal, speed, spring(0.86f, 110f, Offset(0.002f, 0.002f))) { v, fast ->
                move(v)
                // The click comes when the eye sees it stand. The spring itself needs half a second more for its last dot.
                if (!stands && (v - goal).getDistance() < 0.025f && fast.getDistance() < 0.25f) { stands = true; hand?.step() }
            }
            if (!stands) hand?.step()
            settle(to)
        }

        /** A throw in a wide curve, fast and then slower and slower, to a watch some way off. */
        suspend fun surprise(random: Random) {
            val from = pan
            val others = spots.indices.filter { away(it).getDistance() > 2.2f }
            val to = others[random.nextInt(others.size)]
            val way = away(to)
            val bend = Offset(-way.y, way.x) * (2.6f / way.getDistance() * if (random.nextBoolean()) 1f else -1f)
            val over = from + way * 0.5f + bend * 2f
            if (!still) animate(0f, 1f, animationSpec = tween(1_900, easing = CubicBezierEasing(0.3f, 0.12f, 0.08f, 1f))) { t, _ ->
                move(from * ((1 - t) * (1 - t)) + over * (2 * t * (1 - t)) + (from + way) * (t * t))
            }
            settle(to)
        }

        /** One round further on the wall looks the same, so it can go on from the first place of this watch. */
        private fun settle(to: Int) { pan = spots[to]; grain = pan; passed = to; rest = to; moving = false }
    }
}

/**
 * [count] places close together, from the middle outwards, ring by ring. The distance between two neighbours is 1.
 * All of them together are one tile, and tiles lie side by side without a gap for ever: whoever walks over the last watch comes to
 * the first ones again. Of all ways to lay the tiles it takes the one where the same watch is as far away as can be, on a page
 * where [shape] steps to the side look as far as one step up.
 */
internal class Tiles(count: Int, private val shape: Float) {
    private class Cell(val q: Int, val r: Int) { val at get() = Offset(q + r / 2f, r * 0.8660254f) }

    /** From a watch to the same one again: two ways, and all sums of them. */
    private val a: Offset
    private val b: Offset
    val spots: List<Offset>

    private fun far(d: Offset): Float = (d.x / shape).let { it * it } + d.y * d.y

    init {
        var best = -1f
        var across = 1; var down = 1; var slip = 0
        var one = Offset(1f, 0f); var two = one
        for (rows in 1..count) if (count % rows == 0) for (s in 0 until count / rows) {
            var u = Cell(count / rows, 0).at; var v = Cell(s, rows).at
            while (true) { // to the two shortest ways of these tiles
                if (far(v) < far(u)) { val t = u; u = v; v = t }
                val n = ((u.x * v.x / (shape * shape) + u.y * v.y) / far(u)).roundToInt()
                if (n == 0) break
                val w = v - u * n.toFloat()
                if (far(w) >= far(v)) break
                v = w
            }
            if (far(u) > best + 1e-4f) { best = far(u); across = count / rows; down = rows; slip = s; one = u; two = v }
        }
        a = one; b = two
        val sides = listOf(0 to -1, -1 to 0, -1 to 1, 0 to 1, 1 to 0, 1 to -1)
        val seen = HashSet<Int>()
        val out = ArrayList<Offset>(count)
        fun add(q: Int, r: Int) {
            val k = Math.floorDiv(r, down)
            if (out.size < count && seen.add((r - k * down) * across + Math.floorMod(q - k * slip, across))) out += Cell(q, r).at
        }
        add(0, 0)
        var ring = 1
        while (out.size < count) {
            var q = ring; var r = 0
            for ((dq, dr) in sides) repeat(ring) { add(q, r); q += dq; r += dr }
            ring++
        }
        spots = out
    }

    /** The same way, but to the nearest of all the places where that watch hangs. */
    fun near(d: Offset): Offset {
        val whole = a.x * b.y - a.y * b.x
        val m = ((d.x * b.y - d.y * b.x) / whole).roundToInt()
        val n = ((a.x * d.y - a.y * d.x) / whole).roundToInt()
        var best = d - a * m.toFloat() - b * n.toFloat()
        val mid = best
        for (i in -1..1) for (j in -1..1) { val t = mid + a * i.toFloat() + b * j.toFloat(); if (far(t) < far(best)) best = t }
        return best
    }

    /** How far the same watch is away, at least, when [wide] steps to the side or [high] steps up count as 1. */
    fun round(wide: Float, high: Float): Float =
        listOf(a, b, a + b, a - b).minOf { val x = it.x / wide; val y = it.y / high; sqrt(x * x + y * y) }
}
