package com.dialed.app.ui.live

import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.LifecycleStartEffect
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.hypot

/** How far the phone leans from the way it is usually held, in degrees. */
@Stable
class Lean {
    var x by mutableFloatStateOf(0f)
    var y by mutableFloatStateOf(0f)
}

/** Listens to the phone while the app is on the screen. The rest position follows the hand slowly. */
@Composable
fun rememberLean(): Lean {
    val context = LocalContext.current
    val still = LocalStill.current
    val lean = remember { Lean() }
    LifecycleStartEffect(still) {
        val sensors = if (still) null else context.getSystemService(SensorManager::class.java)
        val sensor = sensors?.getDefaultSensor(Sensor.TYPE_GRAVITY) ?: sensors?.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        val ear = object : SensorEventListener {
            private var gx = 0f; private var gy = 0f; private var gz = 0f
            private var restX = 0f; private var restY = 0f
            private var first = true
            override fun onAccuracyChanged(s: Sensor?, a: Int) = Unit
            override fun onSensorChanged(e: SensorEvent) {
                val k = if (first) 1f else 0.18f
                gx += (e.values[0] - gx) * k; gy += (e.values[1] - gy) * k; gz += (e.values[2] - gz) * k
                val ax = Math.toDegrees(atan2(gx, hypot(gy, gz)).toDouble()).toFloat()
                val ay = Math.toDegrees(atan2(gy, hypot(gx, gz)).toDouble()).toFloat()
                if (first) { restX = ax; restY = ay; first = false }
                restX += (ax - restX) * 0.003f; restY += (ay - restY) * 0.003f
                val x = (ax - restX).coerceIn(-MOST, MOST); val y = (ay - restY).coerceIn(-MOST, MOST)
                if (abs(x - lean.x) > 0.05f) lean.x = x
                if (abs(y - lean.y) > 0.05f) lean.y = y
            }
        }
        if (sensor != null) sensors?.registerListener(ear, sensor, SensorManager.SENSOR_DELAY_GAME)
        onStopOrDispose { sensors?.unregisterListener(ear) }
    }
    return lean
}

private const val MOST = 38f
