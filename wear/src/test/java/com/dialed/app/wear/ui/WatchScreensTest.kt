package com.dialed.app.wear.ui

import android.app.Application
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Shader
import android.view.View
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.unit.Density
import com.dialed.app.wear.Answer
import com.dialed.app.wear.OnWatch
import com.dialed.app.wear.Place
import com.dialed.app.wear.WearUiState
import com.dialed.app.wear.common.WatchFaceActivationStrategy
import com.dialed.app.wear.wfp.ReceiveState
import com.dialed.app.wear.wfp.faceNameOf
import com.dialed.player.FolderFaceSource
import kotlinx.coroutines.Dispatchers
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.Calendar

/** Draws each state of the watch app with a real face, and keeps the pictures in build/screens for people to look at. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = Application::class, qualifiers = LARGE)
class WatchScreensTest {
    @get:Rule val rule = createComposeRule()

    private val out = File(System.getProperty("screens.out")!!).apply { mkdirs() }
    private fun face(name: String) = File(System.getProperty("faces.root")!!, "Lucent-$name/app/src/main/res")
    private var plan: Plan? = null
    private val stage = Stage(
        still = true, work = Dispatchers.Unconfined, open = { _, f -> FolderFaceSource(f) },
        seen = { plan = it },
        now = { Calendar.getInstance().apply { set(2026, Calendar.JUNE, 17, 10, 8, 36); set(Calendar.MILLISECOND, 0) }.timeInMillis },
    )

    private val fresh = WearUiState(place = Place.EMPTY, default = face("Soleil"))
    private val worn = fresh.copy(granted = true, place = Place.TAKEN, worn = OnWatch("GT", face("GT"), active = true))
    private fun came(s: WatchFaceActivationStrategy, name: String = "Horizon") = worn.copy(receive = ReceiveState.Success(name, s, face(name)))

    private val states = listOf(
        "setup" to fresh,
        "waiting" to fresh.copy(waiting = "Tourbillon"),
        "no-once" to fresh.copy(answer = Answer.NO_ONCE),
        "no-forever" to fresh.copy(answer = Answer.NO_FOR_GOOD),
        "busy" to fresh.copy(granted = true, busy = true),
        "coming" to fresh.copy(granted = true, coming = "Tourbillon"),
        "missed" to worn.copy(missed = "Tourbillon"),
        "receiving" to worn.copy(receive = ReceiveState.Receiving("Horizon")),
        "installing" to worn.copy(receive = ReceiveState.Installing("Horizon", face("Horizon"))),
        "landed" to came(WatchFaceActivationStrategy.NO_ACTION_NEEDED),
        "wear-it" to came(WatchFaceActivationStrategy.FOLLOW_PROMPT_ON_WATCH, "Selene"),
        "by-hand" to came(WatchFaceActivationStrategy.LONG_PRESS_TO_SET, "Overprint"),
        "installing-long" to worn.copy(receive = ReceiveState.Installing("Tourbillon", face("Tourbillon"))),
        "installing-duck" to worn.copy(receive = ReceiveState.Installing("Duck", face("Duck"))),
        "landed-long" to came(WatchFaceActivationStrategy.NO_ACTION_NEEDED, "Tourbillon"),
        "by-hand-long" to came(WatchFaceActivationStrategy.LONG_PRESS_TO_SET, "Tourbillon"),
        "failed" to worn.copy(receive = ReceiveState.Failed("Horizon")),
        "home" to worn,
        "home-alone" to worn.copy(phoneNear = false),
        "home-off" to worn.copy(worn = OnWatch("Abyss", face("Abyss"), active = false)),
        "silent" to fresh.copy(granted = true, place = Place.SILENT),
        "old" to fresh.copy(supported = false),
    )

    private fun shots(prefix: String, font: Float = 1f, list: List<Pair<String, WearUiState>> = states) {
        var at by mutableIntStateOf(0)
        lateinit var view: View
        rule.setContent {
            view = LocalView.current
            CompositionLocalProvider(LocalStage provides stage, LocalDensity provides Density(LocalDensity.current.density, font)) {
                RoomTheme { key(at) { OneScreen(showOf(list[at].second)) {} } }
            }
        }
        list.forEachIndexed { i, (name, _) ->
            plan = null
            rule.runOnIdle { at = i }
            rule.mainClock.advanceTimeBy(800)
            rule.waitForIdle()
            // Not captureToImage: that waits for a real screen to draw, and there is none.
            val b = rule.runOnIdle { Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888).also { view.draw(Canvas(it)) } }
            File(out, "$prefix-$name.png").outputStream().use { round(b).compress(Bitmap.CompressFormat.PNG, 100, it) }
            measure("$prefix-$name", view.height.toFloat())
        }
        assertEquals("each page with a face was measured", list.count { showOf(it.second).face != null }, measured)
    }

    /** With a ring: clear air of at least 5% of the glass between it and the face. Always: the face is away from the edge and from the words, and the page stands in the middle. */
    private var measured = 0
    private fun measure(name: String, glass: Float) {
        val p = plan ?: return // a page without a face
        measured++
        if (p.r <= 28f) return // so small it is not drawn: the words need all of the glass
        assertTrue("$name: $p", p.y - p.r >= glass * 0.05f)
        if (p.lit) assertTrue("$name: air to the ring: $p", p.ring - (glass / 2 - p.y) - p.r >= glass * 0.05f)
        assertTrue("$name: face and words: $p", p.words - (p.y + p.r) >= glass * 0.02f)
    }

    private fun round(b: Bitmap): Bitmap = Bitmap.createBitmap(b.width, b.height, Bitmap.Config.ARGB_8888).also {
        Canvas(it).drawCircle(b.width / 2f, b.height / 2f, b.width / 2f, Paint(Paint.ANTI_ALIAS_FLAG).apply { shader = BitmapShader(b, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP) })
    }

    @Test fun large() = shots("watch")
    @Test @Config(qualifiers = SMALL) fun small() = shots("watch-small")
    @Test fun largeWithLargeText() = shots("watch-large-text", 1.24f, states.filter { it.first in setOf("installing-duck", "landed-long", "by-hand-long", "busy", "home") })
    @Test @Config(qualifiers = SMALL) fun smallWithLargeText() = shots("watch-text", 1.24f, states.filter { it.first in setOf("setup", "waiting", "no-forever", "by-hand", "home", "failed", "busy", "installing", "landed", "installing-long", "landed-long", "by-hand-long", "home-alone", "home-off") })

    @Test fun names() {
        assertEquals("Soleil", faceNameOf("com.dialedfaces.app.watchfacepush.lucent.soleil.v000"))
        assertEquals("GT", faceNameOf("com.dialedfaces.app.watchfacepush.lucent.gt.v011"))
    }

    /** The first thing the app may show is nothing: never setup over a face that is there. */
    @Test fun quietStart() = assertEquals(Show(), showOf(WearUiState(granted = true)))
}

private const val LARGE = "w227dp-h227dp-small-notlong-round-watch-xhdpi-keyshidden-nonav"
private const val SMALL = "w192dp-h192dp-small-notlong-round-watch-xhdpi-keyshidden-nonav"
