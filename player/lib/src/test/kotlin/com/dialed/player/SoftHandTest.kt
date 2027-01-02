package com.dialed.player

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Typeface
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.time.Instant
import java.util.Locale
import java.util.TimeZone
import kotlin.math.abs

/** The soft hand of lab/soft.py: restX, restY, lateX, lateY, and the blink of Fluff and Buddy. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class SoftHandTest {
    private val root = File(System.getProperty("faces.root")!!)
    private val size = 240

    private fun player(face: String) = FacePlayer(FolderFaceSource(File(root, "$face/app/src/main/res")))
    private fun at(time: String, x: Float = 0f, y: Float = 0f, tx: Float = 0f, ty: Float = 0f) =
        FaceState(Instant.parse("2026-06-17T${time}Z").toEpochMilli(), TimeZone.getTimeZone("UTC"), tiltX = x, tiltY = y, turnX = tx, turnY = ty, locale = Locale.US)

    private fun FacePlayer.picture(s: FaceState): IntArray {
        val b = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        draw(Canvas(b), size.toFloat(), s)
        return IntArray(size * size).also { b.getPixels(it, 0, size, 0, 0, size, size) }
    }

    private fun apart(a: IntArray, b: IntArray) = a.indices.sumOf { i -> listOf(16, 8, 0).sumOf { abs((a[i] shr it and 255) - (b[i] shr it and 255)) } } / 3.0 / a.size

    private fun leader(name: String, value: String, secs: String) =
        """<Group name="$name" x="0" y="0" width="2" height="2"><Transform target="angle" value="$value"><Animation duration="$secs" interpolation="LINEAR"/></Transform><Reference name="$name" source="angle" defaultValue="0"/></Group>"""

    /** A white block, 20 dots wide, that stands at [x]. */
    private fun block(leaders: String, x: String) = FacePlayer(object : FaceSource {
        override fun xml() = """<WatchFace width="$size" height="$size"><Scene backgroundColor="#ff000000">$leaders<Group name="b" x="0" y="0" width="20" height="240"><Transform target="x" value="$x"/>
            <PartDraw x="0" y="0" width="20" height="240"><Rectangle x="0" y="0" width="20" height="240"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group></Scene></WatchFace>""".byteInputStream()
        override fun bitmap(name: String, maxPx: Int): Bitmap? = null
        override fun typeface(name: String): Typeface? = null
        override fun string(name: String) = name
    })

    private fun FacePlayer.place(s: FaceState): Int = picture(s).let { p -> (0 until size).first { p[size / 2 * size + it] and 255 > 127 } }

    @Test fun atRestEveryPartIsAtHome() {
        for (a in listOf("X", "Y")) {
            val p = block(leader("hand$a", "[ACCELEROMETER_ANGLE_$a]", "0.2") + leader("rest$a", "[ACCELEROMETER_ANGLE_$a]", "1") + leader("late$a", "[ACCELEROMETER_ANGLE_$a]", "2.2"),
                "100 + 2 * [REFERENCE.hand$a] - 3.3 * [REFERENCE.rest$a] + 1.3 * [REFERENCE.late$a]")
            assertTrue(p.warnings.toString(), p.warnings.isEmpty())
            assertTrue(p.followsTilt)
            assertFalse("a walk to the hand wants no pictures by itself", p.movesSmoothly)
            fun s(tilt: Float, turn: Float) = if (a == "X") at("10:08:36", x = tilt, tx = turn) else at("10:08:36", y = tilt, ty = turn)
            for (tilt in listOf(0f, 55f, -30f)) assertEquals("$a lies still at $tilt", 100, p.place(s(tilt, 0f)))
            assertEquals("a turn moves it", 140, p.place(s(75f, 20f)))
            assertEquals("to both sides", 60, p.place(s(35f, -20f)))
            assertEquals("and it comes back", 100, p.place(s(55f, 0f)))
        }
    }

    @Test fun blinksForAMomentOnly() {
        val p = block(leader("blink", "floor(([SECOND] + 2) / 6) % 2 * 180", "0.36"), "100 * abs(sin(rad([REFERENCE.blink])))")
        assertTrue(p.movesSmoothly)
        for (sec in listOf("04", "10", "16", "58")) {  // open, shut in the middle, open again
            assertEquals(0, p.place(at("10:08:$sec.000")))
            assertEquals(71, p.place(at("10:08:$sec.090")).toDouble().toInt().let { if (it in 69..72) 71 else it })
            assertEquals(100, p.place(at("10:08:$sec.180")))
            assertEquals(0, p.place(at("10:08:$sec.360")))
            for (ms in listOf("010", "180", "350")) assertTrue("$sec.$ms", p.movesNow(at("10:08:$sec.$ms")))
            for (ms in listOf("360", "700", "999")) assertFalse("$sec.$ms", p.movesNow(at("10:08:$sec.$ms")))
        }
        for (sec in listOf("03", "05", "09", "11", "36")) for (ms in listOf("000", "180", "900")) {
            assertEquals(0, p.place(at("10:08:$sec.$ms")))
            assertFalse("$sec.$ms", p.movesNow(at("10:08:$sec.$ms")))
        }
    }

    @Test fun theFoxGoesWithTheHandAndComesBack() {
        val p = player("Lucent-FirstSnow")
        assertTrue(p.warnings.toString(), p.warnings.isEmpty())
        val home = p.picture(at("10:08:36", y = 55f))
        for ((name, s) in mapOf("left" to at("10:08:36", x = -20f, y = 55f, tx = -20f), "right" to at("10:08:36", x = 20f, y = 55f, tx = 20f),
            "up" to at("10:08:36", y = 75f, ty = 20f), "down" to at("10:08:36", y = 35f, ty = -20f))) {
            val d = apart(home, p.picture(s))
            println("FOX $name %.2f".format(Locale.US, d))
            assertTrue("$name $d", d > 0.5)
        }
        assertEquals("home again", 0.0, apart(home, p.picture(at("10:08:36", y = 55f))), 0.0)
        // The hand is somewhere else now and holds still: only the light may be another one, the fox sits at home.
        val still = apart(home, p.picture(at("10:08:36", x = 12f, y = 40f)))
        val turned = apart(home, p.picture(at("10:08:36", x = 12f, y = 40f, tx = 12f, ty = -15f)))
        println("FOX still %.2f turned %.2f".format(Locale.US, still, turned))
        assertTrue("still $still turned $turned", still < turned * 0.6)
    }

    /** Its wave goes over the board while the hand turns, and the board is flat again when the hand holds still, wherever that is. */
    @Test fun theWaveOfFlipRunsOnlyWhileTheHandTurns() {
        val p = player("Lucent-Flip")
        assertTrue(p.warnings.toString(), p.warnings.isEmpty())
        val home = p.picture(at("10:08:36", y = 55f))
        for ((x, y) in listOf(20f to 55f, -30f to 40f)) {
            val still = apart(home, p.picture(at("10:08:36", x = x, y = y)))
            assertTrue("still at $x $y: $still", still < 0.05)
        }
        for ((name, s) in mapOf("right" to at("10:08:36", x = 17f, y = 55f, tx = 17f), "left" to at("10:08:36", x = -17f, y = 55f, tx = -17f), "up" to at("10:08:36", y = 70f, ty = 15f))) {
            val d = apart(home, p.picture(s))
            println("WAVE $name %.2f".format(Locale.US, d))
            assertTrue("$name $d", d > 0.3)
        }
    }

    /** Fluff does not blink: the first Fluff is back since 30 Dec 2026 (the owner's words, a7a8c9ba), and its eyes have no lids. */
    @Test fun buddyWinks() {
        // The cat hops and wags once a second, so only pictures of the same second can be compared: the same time apart, once with the wink in it and once without.
        val b = player("Lucent-Buddy")
        val awake = b.picture(at("10:08:16.500"))
        val wink = apart(awake, b.picture(at("10:08:16.180")))
        val none = apart(awake, b.picture(at("10:08:16.820")))
        println("BLINK Buddy wink %.3f without %.3f".format(Locale.US, wink, none))
        assertTrue("winks: $wink $none", wink > none + 0.01)
    }

    /** Each of the eight places of Paintbox paints the whole tin again and trusts that the watch cuts it off at its arc. Without that cut the time was gone (1 Jan 2027: the photos had empty places only). */
    @Test fun aFullPlaceCoversOnlyItsArc() {
        val p = player("Lucent-Paintbox")
        val none = p.slots.associate { it.id to SlotData(type = "EMPTY") }
        val one = SlotData(type = "SHORT_TEXT", text = "12:30", icon = SlotIcon.CALENDAR) // without a type the place takes its own default, and that is EMPTY
        val bare = p.picture(at("10:08:36").copy(slots = none))
        for (full in p.slots) {
            val d = p.picture(at("10:08:36").copy(slots = none + (full.id to one)))
            val middle = (70 until 170).sumOf { y -> (70 until 170).count { x -> bare[y * size + x] != d[y * size + x] } }
            assertEquals("the place ${full.id} paints over the time", 0, middle)
            assertTrue("the place ${full.id} shows something", apart(bare, d) > 0.05)
        }
    }

    /** The wheels turn at the start of each second and then stand still. Fluff sways a little all the time, so it always wants every picture. */
    @Test fun aFaceThatStandsStillNeedsNoPictures() {
        val wheels = player("Lucent-Wheels")
        assertTrue("they turn", wheels.movesNow(at("10:08:14.100")))
        assertFalse("they stand", wheels.movesNow(at("10:08:14.900")))
        assertTrue(player("Lucent-Fluff").movesNow(at("10:08:14.500")))
    }
}
