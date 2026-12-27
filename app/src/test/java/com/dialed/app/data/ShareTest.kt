package com.dialed.app.data

import android.app.Application
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config

/** What Dialed tells the counter, and when it says nothing. Nothing here goes to the real one: the test is the post. */
@RunWith(RobolectricTestRunner::class)
@Config(application = Application::class)
class ShareTest {
    /** One method for the whole way: there is one store for each process. */
    @Test fun theWholeWay() = runBlocking {
        val store = SettingsStore(RuntimeEnvironment.getApplication())
        val sent = ArrayList<String>()
        var works = true
        val teller = Teller(store, practice = false) { sent += it; works }
        suspend fun told(): List<String> { sent.clear(); teller.tell(); return sent.toList() }
        fun slip(worn: String = "", heart: String = "", unheart: String = "") = listOf("""{"v":1,"worn":[$worn],"heart":[$heart],"unheart":[$unheart]}""")

        // Before the question, nothing is noted and nothing goes out, also not later.
        assertNull(store.share.first())
        store.heart("lucent_gt"); store.noteWorn("lucent_abyss", "2026-12-27")
        assertTrue(store.slip().empty)
        assertEquals(emptyList<String>(), told())

        // Yes: the hearts of now, and what is worn from now on.
        store.setShare(true)
        store.noteWorn("lucent_soleil", "2026-12-27"); store.noteWorn("lucent_soleil", "2026-12-27")
        assertEquals(slip("\"soleil\"", "\"gt\""), told())
        assertEquals("told one time", emptyList<String>(), told())

        // One for each face and day.
        store.noteWorn("lucent_soleil", "2026-12-27")
        assertEquals(emptyList<String>(), told())
        store.noteWorn("lucent_soleil", "2026-12-28")
        assertEquals(slip("\"soleil\""), told())

        // It does not get through: all of it waits.
        works = false
        store.noteWorn("lucent_duck", "2026-12-28"); store.heart("lucent_gt")
        assertEquals(slip("\"duck\"", unheart = "\"gt\""), told())
        works = true
        assertEquals(slip("\"duck\"", unheart = "\"gt\""), told())
        assertEquals(emptyList<String>(), told())

        // A no after a yes forgets what waits, and says nothing more.
        store.noteWorn("lucent_zip", "2026-12-28"); store.heart("lucent_zip")
        store.setShare(false)
        store.noteWorn("lucent_iris", "2026-12-28")
        assertEquals(emptyList<String>(), told())
        store.setShare(true)
        assertEquals("the face that waited is forgotten; the heart is still there", slip(heart = "\"zip\""), told())
    }

    @Test fun onlyAnEmulatorPractises() {
        val s = Slip(listOf("lucent_soleil"))
        assertEquals("""{"v":1,"worn":["soleil"],"heart":[],"unheart":[]}""", s.json())
        assertEquals("""{"v":1,"worn":["soleil"],"heart":[],"unheart":[],"practice":true}""", s.json(true))
    }
}
