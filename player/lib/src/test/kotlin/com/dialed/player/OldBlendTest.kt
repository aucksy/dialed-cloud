package com.dialed.player

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Typeface
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.util.TimeZone

/** MULTIPLY on a phone before Android 10 (Morning Paper lost its small picture there, and the shadow of Daylight was a grey piece), and the same on a new one. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class OldBlendTest {
    private fun shot(picture: String, more: String = ""): Bitmap {
        val face = FacePlayer(object : FaceSource {
            override fun xml() = """<WatchFace width="200" height="200"><Scene backgroundColor="#ff000000">
                <PartDraw x="0" y="0" width="200" height="200"><Rectangle x="0" y="0" width="200" height="200"><Fill color="#ff808080"/></Rectangle></PartDraw>
                <PartImage x="0" y="0" width="200" height="200" blendMode="MULTIPLY" $more><Image resource="$picture"/></PartImage></Scene></WatchFace>""".byteInputStream()
            override fun bitmap(name: String, maxPx: Int): Bitmap = Bitmap.createBitmap(200, 200, Bitmap.Config.ARGB_8888).also {
                val p = Paint().apply { color = Color.rgb(128, 128, 128) }
                if (name == "full") Canvas(it).drawColor(p.color) else Canvas(it).drawRect(0f, 0f, 100f, 200f, p)
            }
            override fun typeface(name: String): Typeface? = null
            override fun string(name: String) = name
        })
        return Bitmap.createBitmap(200, 200, Bitmap.Config.ARGB_8888).also { face.draw(Canvas(it), 200f, FaceState(0L, TimeZone.getTimeZone("UTC"))) }
    }

    private fun Bitmap.grey(x: Int) = getPixel(x, 100) and 255

    @Test @Config(sdk = [28]) fun aFullPictureDarkensOnAnOldPhone() = assertEquals(64.0, shot("full").grey(100).toDouble(), 2.0)

    @Test @Config(sdk = [28]) fun aClearPartMakesNoHoleOnAnOldPhone() = assertEquals(128.0, shot("half").grey(150).toDouble(), 2.0)

    @Test @Config(sdk = [28]) fun itFadesTowardsNothing() {
        assertEquals(96.0, shot("full", "alpha=\"128\"").grey(100).toDouble(), 2.0)
        val half = shot("half", "alpha=\"128\"")
        assertEquals(96.0, half.grey(50).toDouble(), 2.0)
        assertEquals(128.0, half.grey(150).toDouble(), 2.0)
        assertEquals("no hole", 255, Color.alpha(half.getPixel(50, 100)))
    }

    @Test @Config(sdk = [28]) fun aColourOnTopCountsOnlyWhereThePictureIs() {
        val half = shot("half", "tintColor=\"#ff808080\"")
        assertEquals(32.0, half.grey(50).toDouble(), 2.0)
        assertEquals(128.0, half.grey(150).toDouble(), 2.0)
        assertEquals(32.0, shot("full", "tintColor=\"#ff808080\"").grey(100).toDouble(), 2.0)
    }

    @Test @Config(sdk = [35]) fun aNewPhoneDoesTheSame() {
        assertEquals(64.0, shot("full").grey(100).toDouble(), 2.0)
        assertEquals(128.0, shot("half").grey(150).toDouble(), 2.0)
    }
}
