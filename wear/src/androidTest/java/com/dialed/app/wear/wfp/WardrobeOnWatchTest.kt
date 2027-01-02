package com.dialed.app.wear.wfp

import android.os.ParcelFileDescriptor
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.wear.watchfacepush.WatchFacePushManagerFactory
import com.dialed.app.wear.common.WatchFaceUninstallResult
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * The app's own repository against the real Watch Face Push service. tools/proof/proof.sh runs one
 * step at a time, in this order, and takes a picture after each. The looks come from :app's LineTest.
 */
@RunWith(AndroidJUnit4::class)
class WardrobeOnWatchTest {
    private val app = InstrumentationRegistry.getInstrumentation().targetContext
    private val test = InstrumentationRegistry.getInstrumentation().context
    private val repo = WatchFacePushRepository(app)

    private class Look(val apk: File, val pkg: String, val token: String)

    private fun look(name: String): Look {
        val (pkg, token) = test.assets.open("$name.txt").bufferedReader().use { it.readLines() }
        val apk = File(app.cacheDir, "proof_$name.apk")
        test.assets.open("$name.apk").use { i -> apk.outputStream().use { i.copyTo(it) } }
        return Look(apk, pkg, token)
    }

    private suspend fun push(l: Look): Boolean =
        ParcelFileDescriptor.open(l.apk, ParcelFileDescriptor.MODE_READ_ONLY).use { repo.installOrUpdate(it, l.token) }

    /** The service may need a moment after a swap: wait, but never longer than [WAIT_MS]. */
    private suspend fun expect(installed: List<String>, active: String?) {
        val start = System.nanoTime()
        fun ms() = (System.nanoTime() - start) / 1_000_000
        var s = repo.installedState()
        while ((s.installedPackages != installed || s.activePackage != active) && ms() < WAIT_MS) {
            delay(250)
            s = repo.installedState()
        }
        Log.i("DialedProof", "installed=${s.installedPackages} active=${s.activePackage} after ${ms()} ms")
        assertEquals(installed, s.installedPackages)
        assertEquals(active, s.activePackage)
    }

    @Test fun s0_supported() {
        runBlocking {
            val yes = WatchFacePushManagerFactory.isSupported()
            Log.i("DialedProof", "isSupported=$yes push=${repo.hasPushPermission()} setActive=${repo.hasSetActivePermission()}")
            assertTrue("Watch Face Push is not supported here", yes)
            val r = WatchFacePushManagerFactory.createWatchFacePushManager(app).listWatchFaces()
            Log.i("DialedProof", "free slots=${r.remainingSlotCount} installed=${r.installedWatchFaceDetails.map { it.packageName }}")
            assertTrue(repo.hasPushPermission() && repo.hasSetActivePermission())
        }
    }

    /** The script opened the app, tapped its button and said yes two times. Nothing else has touched the watch. */
    @Test fun s1_setupPutTheDefaultFaceOn() = runBlocking { expect(listOf(DefaultFace.PACKAGE), DefaultFace.PACKAGE) }

    @Test fun s2_firstLook() = swapTo("a")

    @Test fun s3_otherLookOfSameFace() = swapTo("b")

    @Test fun s4_sameLookAgain() = swapTo("b")

    @Test fun s4_firstLookAgain() = swapTo("a")

    @Test fun s4a_newPalace() = swapTo("d")

    @Test fun s4b_newPrism() = swapTo("e")

    @Test fun s4c_newFluff() = swapTo("f")

    @Test fun s5_otherFace() = swapTo("c")

    /** Push over the active face: it must be replaced, and stay active with no new activation. */
    private fun swapTo(name: String) {
        runBlocking {
            val l = look(name)
            assertTrue("update", push(l))
            expect(listOf(l.pkg), l.pkg)
        }
    }

    @Test fun s6_uninstallGoesBackToTheDefaultFace() {
        runBlocking {
            assertEquals(WatchFaceUninstallResult.REMOVED, repo.removeByPackage(look("c").pkg))
            expect(listOf(DefaultFace.PACKAGE), DefaultFace.PACKAGE)
        }
    }

    @Test fun s7_remove() {
        runBlocking {
            val slot = WatchFacePushManagerFactory.createWatchFacePushManager(app).listWatchFaces().installedWatchFaceDetails.single().slotId
            assertTrue(repo.removeWatchFace(slot))
            expect(emptyList(), null)
        }
    }

    private companion object {
        const val WAIT_MS = 15_000L
    }
}
