package com.dialed.player

import android.graphics.BlendMode
import android.graphics.Paint
import android.graphics.PorterDuff
import android.graphics.PorterDuffXfermode
import android.os.Build

/**
 * How a picture mixes with what lies below it. Android 10 has a word for each way; Android 8 and 9 know the older ones.
 * The old MULTIPLY makes a hole where the picture is clear, so there DARKEN stands in for it. DARKEN is lighter than the real thing:
 * a picture without clear parts takes [solid], and that is exact.
 */
internal class Blend private constructor(private val name: String) {
    private val mode: Any? = if (Build.VERSION.SDK_INT >= 29) BlendMode.valueOf(name) else null
    private val old = if (mode != null) null else PorterDuffXfermode(PorterDuff.Mode.valueOf(OLD[name] ?: name))

    /** What to use for a picture that is nowhere clear; [full] tells if this one is. Only asked when it makes a difference. */
    fun solid(full: () -> Boolean): Blend = if (mode == null && name == "MULTIPLY" && full()) MUL else this

    fun on(p: Paint) {
        if (Build.VERSION.SDK_INT >= 29) p.blendMode = mode as BlendMode else p.xfermode = old
    }

    companion object {
        private val OLD = mapOf("PLUS" to "ADD", "MULTIPLY" to "DARKEN", "MODULATE" to "MULTIPLY")
        val CUT = Blend("DST_IN")
        private val MUL = Blend("MODULATE")

        /** Null for a way that this phone does not know. */
        fun of(name: String): Blend? = runCatching { Blend(name) }.getOrNull()
    }
}

internal fun Paint.mix(b: Blend?) {
    if (b != null) b.on(this) else if (Build.VERSION.SDK_INT >= 29) blendMode = null else xfermode = null
}
