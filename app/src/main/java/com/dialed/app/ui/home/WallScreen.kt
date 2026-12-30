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
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.shape.CircleShape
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.Knock
import com.dialed.app.catalog.Face
import com.dialed.app.model.WatchConnection
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.live.LocalShelf
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.GLASS
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.Motion
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Touch
import com.dialed.app.ui.parts.comes
import com.dialed.app.ui.parts.flies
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
import kotlin.math.sqrt
import kotlin.random.Random
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

/** How much larger the watch in the middle is than its own place. */
private const val POP = 0.30f

/** Farther from the last watch than this the wall is at its end: it goes heavily, and there is one bump. */
private const val END = 0.8f

/** Where the middle of the wall lies on the page, from the top. */
private const val EYE = 0.42f

/**
 * All watches at one time, close together as in a honeycomb. Push the wall anywhere: what comes to the middle grows, and the
 * wall always comes to rest with one watch in the middle, which then wakes up. "Surprise me" throws it, and it lands on any
 * of them. (That is free and there is nothing to win: only another way to look.)
 */
@Composable
fun WallScreen(
    faces: List<Face>, looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, lean: Lean?, start: Face,
    onRest: (Face) -> Unit, onFace: (Face) -> Unit, onGroups: () -> Unit, random: Random = Random.Default,
    onMore: () -> Unit = {}, onSetup: () -> Unit = {}, unfinished: Boolean = false, since: Long? = null, knock: Knock = Knock.NONE, onUpdate: () -> Unit = {},
) {
    val still = LocalStill.current
    val scope = rememberCoroutineScope()
    val hand = rememberTouch()
    val wall = remember(faces) { Wall(honeycomb(faces.size), faces.indexOf(start).coerceAtLeast(0), still) }
    SideEffect { wall.hand = hand }
    LaunchedEffect(wall) { snapshotFlow { wall.rest }.collect { onRest(faces[it]) } }

    val face = faces[wall.rest]
    val light by lightOf(face, looks[face.id].orEmpty())
    val awake = animateFloatAsState(if (wall.moving) 0f else 1f, tween(if (wall.moving) 90 else 260), label = "awake")
    // The wall opens from the watch in the middle outwards.
    val bloom = remember { Animatable(if (still) 1f else 0f) }
    LaunchedEffect(Unit) { bloom.animateTo(1f, tween(900, easing = LinearEasing)) }
    val land = remember { Animatable(1f) }
    val toss: () -> Unit = {
        wall.go(scope) {
            surprise(random)
            hand.land()
            if (!still) launch { land.snapTo(1.10f); land.animateTo(1f, Motion.bounce()) }
        }
    }

    BoxWithConstraints(Modifier.fillMaxSize().room(EYE) { light }) {
        val wide = LocalWide.current
        val bead = if (wide) min(maxHeight * 0.40f, 170.dp) else min(maxWidth * 0.37f, maxHeight * 0.21f)
        val cell = with(LocalDensity.current) { (bead * 1.03f).toPx() }
        wall.notch = 40.dp / (bead * 1.03f)
        val eye = with(LocalDensity.current) { Offset(maxWidth.toPx() * (if (wide) 0.36f else 0.5f), maxHeight.toPx() * (if (wide) 0.5f else EYE)) }
        val lens = remember(cell, constraints) { Lens(constraints.maxWidth * 0.68f / cell, constraints.maxHeight * 0.50f / cell) }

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
            Beads(faces, wall, lens, bead, cell, eye, wrist, locks, { bloom.value }, { hand.press(); onFace(it) }) { i -> wall.go(scope) { glide(i) } }
            // The one in the middle is a whole watch and alive. While the wall moves it is a still picture like the others.
            val whole = bead * (1f + POP)
            key(face.id) {
                LiveWatch(
                    face, looks[face.id].orEmpty(),
                    Modifier.offset { IntOffset((eye.x - whole.toPx() / 2).toInt(), (eye.y - whole.toPx() / 2).toInt()) }.size(whole)
                        .graphicsLayer {
                            val d = wall.spots[wall.rest] - wall.pan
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
        if (wide) Box(Modifier.align(Alignment.CenterEnd).fillMaxHeight().fillMaxWidth(0.52f).drawBehind { drawRect(Brush.horizontalGradient(0f to Color.Transparent, 0.36f to Room.Black.copy(alpha = 0.9f), 1f to Room.Black)) })
        val worn = faces.count { it.id in wrist.ever }
        Column(Modifier.fillMaxWidth().drawBehind { drawRect(Brush.verticalGradient(0f to Room.Black, 0.55f to Room.Black.copy(alpha = 0.95f), 0.74f to Room.Black.copy(alpha = 0.86f), 1f to Color.Transparent)) }.safeDrawingPadding().padding(bottom = 40.dp)) {
            Top(wrist, null, onMore, onSetup)
            // The button stands where the other view has its own: one place to go to and fro.
            Row(Modifier.fillMaxWidth().padding(start = 14.dp, end = 62.dp), verticalAlignment = Alignment.CenterVertically) {
                RoundButton(Icons.Groups, "Show the collections", onGroups, filled = true)
                Column(Modifier.weight(1f).comes(), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("All ${faces.size} faces", Modifier.semantics { heading() }, style = Voice.Title, color = Room.Ink)
                    Text(if (worn == 0) "Push the wall" else "You have worn $worn", style = Voice.Small, color = if (worn == 0) Room.Soft else Room.Gold)
                }
            }
            // What the watch still needs. The collections have a card for it; here it is one line, so the wall stays free.
            val loads = since != null && wrist.status.connection == WatchConnection.APP_MISSING
            if (unfinished) Need(if (loads) "Your watch gets Dialed" else "Finish the setup", onSetup)
            else if (wrist.status.old) Need(if (knock == Knock.KNOCKING) "Opening it on your watch" else "Update Dialed on your watch", onUpdate)
        }
        Column(
            (if (wide) Modifier.align(Alignment.CenterEnd).widthIn(max = 380.dp).padding(end = 24.dp) else Modifier.align(Alignment.BottomCenter).then(shade).padding(top = 64.dp, start = 24.dp, end = 24.dp)).safeDrawingPadding().fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(Modifier.graphicsLayer { alpha = awake.value; translationY = (1f - awake.value) * 10.dp.toPx() }, horizontalAlignment = Alignment.CenterHorizontally) {
                Box(Modifier.height(48.dp * minOf(LocalDensity.current.fontScale, 1.15f)), contentAlignment = Alignment.Center) { FaceName(face, Modifier.wrapContentHeight(unbounded = true), scale = 0.78f) }
                FaceNews(face, face.id == wrist.worn?.faceId, locks.on(face))
            }
            Spacer(Modifier.height(18.dp))
            Row(Modifier.fillMaxWidth().comes(2).padding(bottom = 16.dp), Arrangement.spacedBy(12.dp, Alignment.CenterHorizontally), Alignment.CenterVertically) {
                RoundButton(Icons.Dice, "Surprise me", toss, filled = true, large = true)
                BigButton(if (wall.moving) "Let us see" else "Look at ${face.name}", { if (!wall.moving) onFace(face) }, Modifier.weight(1f, fill = false))
            }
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
    faces: List<Face>, wall: Wall, lens: Lens, bead: Dp, cell: Float, eye: Offset, wrist: Wrist, locks: Locks, bloom: () -> Float, onFace: (Face) -> Unit, onGlide: (Int) -> Unit,
) = faces.forEachIndexed { i, f ->
    key(f.id) {
        val news = when { f.id == wrist.worn?.faceId -> ", on your wrist"; f.free -> ", free"; locks.on(f) -> ", locked"; else -> "" } + if (f.fresh) ", new" else ""
        Bead(
            f, f.id in wrist.ever,
            Modifier.offset { IntOffset((eye.x - bead.toPx() / 2).toInt(), (eye.y - bead.toPx() / 2).toInt()) }.size(bead)
                .graphicsLayer {
                    val d = wall.spots[i] - wall.pan
                    val at = lens.place(d) * cell
                    val b = ((bloom() * 1.7f - (wall.spots[i] - wall.begin).getDistance() * 0.14f) * 2f).coerceIn(0f, 1f)
                    val k = lens.size(d) * (1f - (1f - b) * (1f - b))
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
private fun Bead(face: Face, worn: Boolean, modifier: Modifier) {
    val shelf = LocalShelf.current
    val from = LocalContext.current.resources
    val picture by produceState<ImageBitmap?>(null, face.id) { value = shelf.still(face, from) }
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

private val BODY = Color(0xFF242427)
private val EDGE = Color(0xFF5E5E64)

/** Bends the flat wall: the middle is as large as it is, and the sides grow small and close. All in steps of one place. */
internal class Lens(private val wide: Float, private val high: Float) {
    private fun rho(d: Offset): Float { val x = d.x / wide; val y = d.y / high; return sqrt(x * x + y * y) }

    /** 1 on the very middle, almost 0 one place away: the watch that is chosen. */
    private fun chosen(d: Offset) = exp(-d.getDistanceSquared() / 0.22f)

    fun size(d: Offset): Float = exp(-rho(d)) * (1f + POP * chosen(d))

    fun place(d: Offset): Offset {
        val p = rho(d)
        if (p < 1e-4f) return d
        val far = d.getDistance()
        return d * ((1f - exp(-p)) / p) + d * (POP * 0.42f * (1f - chosen(d)) / far) // the others make room for the large one
    }
}

/**
 * Where the wall is, and how it moves. One movement at a time; a finger stops all of them. The [hand] feels all of it: small grains
 * over the way, one each [notch], a tick for each watch that passes the middle, a click when it stands, and one bump at the edge.
 */
@Stable
internal class Wall(val spots: List<Offset>, start: Int, private val still: Boolean) {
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
    private var edge = false

    /** Each movement goes through here. (Until 1.7.3 there was one weak tick for a whole watch that passed, and the click came long after the wall stood still.) */
    private fun move(to: Offset, ends: Boolean = true) {
        pan = to
        val far = (spots[middle] - to).getDistance() // inside of the wall never more than 0.58
        if (far < 0.62f) edge = false
        else if (ends && far > END && !edge) { edge = true; hand?.end() }
        if (middle != passed) { passed = middle; grain = to; hand?.tick() }
        else if ((to - grain).getDistance() >= notch) { grain = to; if (far < 0.62f) hand?.grain() }
    }

    private fun nearest(p: Offset): Int = spots.indices.minBy { (spots[it] - p).getDistanceSquared() }

    fun hold() { job?.cancel(); moving = true }

    /** The finger moves it. Beyond the last watch it goes heavily. */
    fun push(by: Offset) = move(pan + by * if ((spots[middle] - pan).getDistance() > END) 0.3f else 1f)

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
            if (still) move(spots[to])
            else animate(Offset.VectorConverter, pan, spots[to], speed, spring(0.86f, 110f, Offset(0.002f, 0.002f))) { v, fast ->
                move(v)
                // The click comes when the eye sees it stand. The spring itself needs half a second more for its last dot.
                if (!stands && (v - spots[to]).getDistance() < 0.025f && fast.getDistance() < 0.25f) { stands = true; hand?.step() }
            }
            if (!stands) hand?.step()
            settle(to)
        }

        /** A throw in a wide curve, fast and then slower and slower, to a watch some way off. */
        suspend fun surprise(random: Random) {
            val from = pan
            val away = spots.indices.filter { (spots[it] - from).getDistance() > 2.2f }
            val to = away[random.nextInt(away.size)]
            val way = spots[to] - from
            val bend = Offset(-way.y, way.x) * (2.6f / way.getDistance() * if (random.nextBoolean()) 1f else -1f)
            val over = from + way * 0.5f + bend * 2f
            if (!still) animate(0f, 1f, animationSpec = tween(1_900, easing = CubicBezierEasing(0.3f, 0.12f, 0.08f, 1f))) { t, _ ->
                move(from * ((1 - t) * (1 - t)) + over * (2 * t * (1 - t)) + spots[to] * (t * t), ends = false)
            }
            settle(to)
        }

        private fun settle(to: Int) { pan = spots[to]; rest = to; moving = false }
    }
}

/** [count] places close together, from the middle outwards, ring by ring. The distance between two neighbours is 1. */
internal fun honeycomb(count: Int): List<Offset> {
    val sides = listOf(0 to -1, -1 to 0, -1 to 1, 0 to 1, 1 to 0, 1 to -1)
    val out = ArrayList<Pair<Int, Int>>(count + 24)
    out += 0 to 0
    var ring = 1
    while (out.size < count) {
        var q = ring; var r = 0
        for ((dq, dr) in sides) repeat(ring) { out += q to r; q += dq; r += dr }
        ring++
    }
    return out.take(count).map { (q, r) -> Offset(q + r / 2f, r * 0.8660254f) }
}
