package com.dialed.player

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Typeface
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.util.TimeZone
import kotlin.math.hypot

/** A picture as mask: outside its shape nothing stays, also where its box ends in the middle of a point of the screen (the stones of Pebbles had thin lines there). */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class MaskTest {
    private val face = FacePlayer(object : FaceSource {
        override fun xml() = """<WatchFace width="200" height="200"><Scene backgroundColor="#ff000000"><Group name="g" x="0" y="0" width="200" height="200">
            <PartImage x="40" y="40" width="121" height="121" renderMode="MASK"><Image resource="dot"/></PartImage>
            <PartDraw x="0" y="0" width="200" height="200"><Rectangle x="0" y="0" width="200" height="200"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group></Scene></WatchFace>""".byteInputStream()
        override fun bitmap(name: String, maxPx: Int): Bitmap = Bitmap.createBitmap(121, 121, Bitmap.Config.ARGB_8888).also { Canvas(it).drawCircle(60f, 60f, 40f, Paint().apply { color = Color.WHITE }) }
        override fun typeface(name: String): Typeface? = null
        override fun string(name: String) = name
    })

    @Test fun nothingStaysAroundTheShape() {
        for (px in listOf(200, 233, 251, 317, 359)) for (off in listOf(0f, 0.3f, 0.5f, 0.8f)) {
            val b = Bitmap.createBitmap(px + 2, px + 2, Bitmap.Config.ARGB_8888)
            Canvas(b).apply { translate(off, off) }.let { face.draw(it, px.toFloat(), FaceState(0L, TimeZone.getTimeZone("UTC"))) }
            val all = IntArray(b.width * b.height).also { b.getPixels(it, 0, b.width, 0, 0, b.width, b.height) }
            val k = px / 200f
            val mid = 100 * k + off  // the box goes from 40 to 161, the dot in it from 60 to 140
            val most = all.indices.filter { hypot(it % b.width - mid, it / b.width - mid) > 43 * k }.maxOf { all[it] and 255 }
            assertTrue("size $px at $off: $most", most < 6)
            assertTrue("the dot is there", all[mid.toInt() * b.width + mid.toInt()] and 255 > 250)
        }
    }
}
