package com.dialed.probe

import android.graphics.drawable.Icon
import androidx.wear.watchface.complications.data.ComplicationData
import androidx.wear.watchface.complications.data.ComplicationType
import androidx.wear.watchface.complications.data.MonochromaticImage
import androidx.wear.watchface.complications.data.PlainComplicationText
import androidx.wear.watchface.complications.data.RangedValueComplicationData
import androidx.wear.watchface.complications.data.ShortTextComplicationData
import androidx.wear.watchface.complications.datasource.ComplicationDataSourceService
import androidx.wear.watchface.complications.datasource.ComplicationRequest

private fun words(s: String) = PlainComplicationText.Builder(s).build()

/** What a slot may get on a real watch. The longest ones are what Google's own sources send: a date, a time of 12 hours, a number with a comma. */
abstract class Source(private val text: String, private val title: String? = null, private val sign: Boolean = true, private val value: Float = 40f) : ComplicationDataSourceService() {
    private fun data(type: ComplicationType): ComplicationData? {
        val image = if (sign) MonochromaticImage.Builder(Icon.createWithResource(this, R.drawable.sign)).build() else null
        return when (type) {
            ComplicationType.SHORT_TEXT -> ShortTextComplicationData.Builder(words(text), words(text)).setTitle(title?.let(::words)).setMonochromaticImage(image).build()
            ComplicationType.RANGED_VALUE -> RangedValueComplicationData.Builder(value, 0f, 100f, words(text)).setText(words(text)).setTitle(title?.let(::words)).setMonochromaticImage(image).build()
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
class F : Source("-12°C", value = 5f)
class G : Source("MMMMMMM", sign = false)
class H : Source("8", value = 0f)
