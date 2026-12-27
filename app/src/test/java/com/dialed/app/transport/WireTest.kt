package com.dialed.app.transport

import com.dialed.app.wear.common.WearConstants
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** What the watch tells the phone about itself, also when one of the two apps is older. */
class WireTest {
    private val worn = "com.dialedfaces.app.watchfacepush.lucent.map"

    @Test fun aNewWatchSaysItsVersion() {
        val s = WearConstants.decodeQueryState(WearConstants.encodeQueryState(worn, listOf(worn), true, true, WearConstants.WATCH_WANTED))
        assertEquals(WearConstants.WATCH_WANTED, s.version)
        assertFalse(s.old)
        assertEquals(listOf(worn), s.installedPackages) // the version is no face
        assertEquals(true, s.pushGranted)
        assertTrue(s.setActiveDeclined)
    }

    @Test fun aWatchThatSaysNothingIsOld() {
        val s = WearConstants.decodeQueryState(WearConstants.encodeQueryState(worn, listOf(worn), true))
        assertNull(s.version)
        assertTrue(s.old)
        assertTrue(WearConstants.decodeQueryState(WearConstants.encodeQueryState(null, emptyList(), true, version = WearConstants.WATCH_WANTED - 1)).old)
    }

    /** A watch that can never take a face is not "old": an update does not help it. */
    @Test fun aWatchThatCannotIsNotOld() = assertFalse(WearConstants.decodeQueryState(WearConstants.encodeUnsupportedState()).old)

    /** If the phone wants more than the watch app that ships with it, the card would never go away. */
    @Test fun thePhoneWantsAWatchAppThatExists() {
        val code = Regex("""versionCode = (\d+)""").find(File("../wear/build.gradle.kts").readText())!!.groupValues[1].toInt()
        assertTrue("$code", WearConstants.WATCH_WANTED <= code)
    }
}
