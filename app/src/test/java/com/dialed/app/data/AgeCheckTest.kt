package com.dialed.app.data

import android.app.Activity
import android.app.Application
import com.google.android.gms.tasks.Task
import com.google.android.gms.tasks.Tasks
import com.google.android.play.agesignals.AgeSignalsAccessRequest
import com.google.android.play.agesignals.AgeSignalsAccessResult
import com.google.android.play.agesignals.AgeSignalsManager
import com.google.android.play.agesignals.AgeSignalsRequest
import com.google.android.play.agesignals.AgeSignalsResult
import com.google.android.play.agesignals.ApplicableAgeFeaturesRequest
import com.google.android.play.agesignals.ApplicableAgeFeaturesResult
import com.google.android.play.agesignals.model.AgeSignalsStatus
import com.google.android.play.agesignals.model.ApplicableAgeFeature
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.IOException

/** Who may be asked about the counting, and where Google is not even asked. */
@RunWith(RobolectricTestRunner::class)
@Config(application = Application::class)
class AgeCheckTest {
    /** Plays Google. Null: this step fails. It writes down what it was asked. */
    private class Google(val law: Boolean?, val status: Int? = AgeSignalsStatus.SHARED, val years: Int? = 18) : AgeSignalsManager {
        val asked = ArrayList<String>()
        private fun <T : Any> say(what: String, answer: T?): Task<T> { asked += what; return if (answer == null) Tasks.forException(IOException()) else Tasks.forResult(answer) }
        override fun getApplicableAgeFeatures(r: ApplicableAgeFeaturesRequest): Task<ApplicableAgeFeaturesResult> =
            say("law", law?.let { ApplicableAgeFeaturesResult.builder().setFeatures(if (it) setOf(ApplicableAgeFeature.MANDATORY_SHARING) else emptySet()).build() })
        override fun requestAgeSignalsAccess(r: AgeSignalsAccessRequest): Task<AgeSignalsAccessResult> =
            say("access", status?.let { AgeSignalsAccessResult.builder().setAgeSignalsStatus(it).build() })
        override fun checkAgeSignals(r: AgeSignalsRequest): Task<AgeSignalsResult> =
            say("age", years?.let { AgeSignalsResult.builder().setAgeLower(it).build() })
    }

    private fun grown(google: Google): Boolean = runBlocking { AgeCheck(google).grown(Robolectric.buildActivity(Activity::class.java).get()) }

    /** The law of California forbids to ask where no law wants it, and there Google could show a window. */
    @Test fun whereNoLawAsksNothingIsAsked() {
        val google = Google(law = false, years = 13)
        assertEquals(true, grown(google))
        assertEquals(listOf("law"), google.asked)
    }

    @Test fun whereALawAsks() {
        assertEquals("18 or older", true, grown(Google(true, years = 18)))
        assertEquals("16 or 17", false, grown(Google(true, years = 16)))
        assertEquals("a child", false, grown(Google(true, years = 0)))
        assertEquals("not checked yet", false, grown(Google(true, AgeSignalsStatus.VERIFICATION_REQUIRED)))
        assertEquals("not shared", false, grown(Google(true, AgeSignalsStatus.NOT_SHARED)))
        assertEquals("no answer to the second question", false, grown(Google(true, status = null)))
        assertEquals("no answer to the third", false, grown(Google(true, years = null)))
    }

    /** An old Play Store, no network, a phone without Google. */
    @Test fun withoutAnAnswerTheAppGoesOn() = assertEquals(true, grown(Google(law = null)))
}
