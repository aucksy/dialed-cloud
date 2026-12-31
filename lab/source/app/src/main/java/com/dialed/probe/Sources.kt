package com.dialed.probe

import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Shader
import android.graphics.drawable.Icon
import androidx.wear.watchface.complications.data.ComplicationData
import androidx.wear.watchface.complications.data.ComplicationType
import androidx.wear.watchface.complications.data.GoalProgressComplicationData
import androidx.wear.watchface.complications.data.MonochromaticImage
import androidx.wear.watchface.complications.data.MonochromaticImageComplicationData
import androidx.wear.watchface.complications.data.NoDataComplicationData
import androidx.wear.watchface.complications.data.PlainComplicationText
import androidx.wear.watchface.complications.data.RangedValueComplicationData
import androidx.wear.watchface.complications.data.ShortTextComplicationData
import androidx.wear.watchface.complications.data.SmallImage
import androidx.wear.watchface.complications.data.SmallImageComplicationData
import androidx.wear.watchface.complications.data.SmallImageType
import androidx.wear.watchface.complications.datasource.ComplicationDataSourceService
import androidx.wear.watchface.complications.datasource.ComplicationDataSourceUpdateRequester
import androidx.wear.watchface.complications.datasource.ComplicationRequest

private fun words(s: String) = PlainComplicationText.Builder(s).build()

/** A made-up portrait. Its corners are red: a face must cut them off round. */
private fun photo(): Bitmap = Bitmap.createBitmap(160, 160, Bitmap.Config.ARGB_8888).also { b ->
    val c = Canvas(b)
    c.drawColor(0xffd02020.toInt())
    val p = Paint(Paint.ANTI_ALIAS_FLAG)
    p.shader = LinearGradient(0f, 0f, 0f, 160f, 0xff7fb8e8.toInt(), 0xfff3d9a8.toInt(), Shader.TileMode.CLAMP)
    c.drawCircle(80f, 80f, 80f, p)
    p.shader = null
    p.color = 0xff3a2a22.toInt()
    c.drawCircle(80f, 66f, 30f, p)
    c.drawRoundRect(34f, 100f, 126f, 200f, 40f, 40f, p)
}

/** What a slot may get on a real watch. The longest ones are what Google's own sources send: a date, a time of 12 hours, a number with a comma. */
abstract class Source(private val text: String, private val title: String? = null, private val sign: Boolean = true, private val value: Float = 40f, private val min: Float = 0f, private val max: Float = 100f) : ComplicationDataSourceService() {
    fun data(type: ComplicationType, at: Context = this): ComplicationData? {
        val image = MonochromaticImage.Builder(Icon.createWithResource(at, R.drawable.sign)).build()
        val mark = if (sign) image else null
        return when (type) {
            ComplicationType.SHORT_TEXT -> ShortTextComplicationData.Builder(words(text), words(text)).setTitle(title?.let(::words)).setMonochromaticImage(mark).build()
            ComplicationType.RANGED_VALUE -> RangedValueComplicationData.Builder(value, min, max, words(text)).setText(words(text)).setTitle(title?.let(::words)).setMonochromaticImage(mark).build()
            // 100 of 100 becomes 12,000 of 10,000: more than the goal
            ComplicationType.GOAL_PROGRESS -> GoalProgressComplicationData.Builder((value - min) / (max - min) * 12000f, 10000f, words(text)).setText(words(text)).setTitle(title?.let(::words)).setMonochromaticImage(mark).build()
            ComplicationType.SMALL_IMAGE -> SmallImageComplicationData.Builder(SmallImage.Builder(Icon.createWithBitmap(photo()), SmallImageType.PHOTO).build(), words(text)).build()
            ComplicationType.MONOCHROMATIC_IMAGE -> MonochromaticImageComplicationData.Builder(image, words(text)).build()
            else -> null
        }
    }
    override fun getPreviewData(type: ComplicationType) = data(type)
    override fun onComplicationRequest(request: ComplicationRequest, listener: ComplicationRequestListener) = listener.onComplicationData(data(request.complicationType))
}

class A : Source("27 Dec")
class B : Source("10:59 PM")
class C : Source("12,345", value = 100f)
class D : Source("Wed 30", title = "DEC", sign = false)
class E : Source("100%", value = 100f)
class F : Source("-12", title = "Mumbai", value = -12f, min = -20f, max = 40f)
class G : Source("MMMMMMM", sign = false)
class H : Source("8", value = 0f)
class I : Source("6,402", value = 64f)

/** Its words change when the lab says so, also while the watch rests: am broadcast -n com.dialed.probe/.Tick -f 32 --ei n 3 (the words of source D). ticks= in lab/shoot.py */
class X : Source("27 Dec") {
    override fun onComplicationRequest(request: ComplicationRequest, listener: ComplicationRequestListener) {
        val n = getSharedPreferences("x", MODE_PRIVATE).getInt("n", 0)
        android.util.Log.i("LABTICK", "slot ${request.complicationInstanceId} asks, gets $n")
        if (n == 9) listener.onComplicationData(NoDataComplicationData()) // nothing to say, like a calendar without a next event
        else listener.onComplicationData(listOf(A(), B(), C(), D(), E(), F(), G(), H(), I())[n % 9].data(request.complicationType, this))
    }
}

class Tick : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        c.getSharedPreferences("x", Context.MODE_PRIVATE).edit().putInt("n", i.getIntExtra("n", 0)).commit()
        ComplicationDataSourceUpdateRequester.create(c, ComponentName(c, X::class.java)).requestUpdateAll()
    }
}
