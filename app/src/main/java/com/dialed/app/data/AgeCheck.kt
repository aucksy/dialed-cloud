package com.dialed.app.data

import android.app.Activity
import com.google.android.play.agesignals.AgeSignalsAccessRequest
import com.google.android.play.agesignals.AgeSignalsManager
import com.google.android.play.agesignals.AgeSignalsRequest
import com.google.android.play.agesignals.ApplicableAgeFeaturesRequest
import com.google.android.play.agesignals.model.AgeSignalsStatus
import com.google.android.play.agesignals.model.ApplicableAgeFeature
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withTimeoutOrNull

/**
 * Some places have a law that an app must ask the app store for the age group of the person when it starts (California from
 * 1 January 2027, AB 1043; Texas). Only there this asks Google Play, and Google then shows no window. Everywhere else it asks
 * nothing: Google could show a window, and the law of California forbids to ask where no law wants it (AB 1856).
 *
 * The answer is only for that law: no ads, no counting of it, nothing kept, nothing sent, nothing in the log (Google's terms say the same).
 * Dialed has one thing that is not for children: the counting of faces ([Teller]).
 */
class AgeCheck(private val google: AgeSignalsManager) {
    /** False: a law asks for the age here, and Google does not say "18 or more". True: everyone else, also when Google does not answer at all. */
    suspend fun grown(activity: Activity): Boolean {
        val law = quietly { google.getApplicableAgeFeatures(ApplicableAgeFeaturesRequest.builder().build()).await().features().contains(ApplicableAgeFeature.MANDATORY_SHARING) }
        if (law != true) return true
        val years = quietly {
            val access = google.requestAgeSignalsAccess(AgeSignalsAccessRequest.builder().setActivity(activity).build()).await()
            if (access.ageSignalsStatus() == AgeSignalsStatus.SHARED) google.checkAgeSignals(AgeSignalsRequest.builder().build()).await().ageLower() else null
        }
        return years != null && years >= 18
    }

    /** An old Play Store, no network, a phone without Google: no answer, and the app goes on. */
    private suspend fun <T> quietly(ask: suspend () -> T?): T? = withTimeoutOrNull(10_000) {
        try { ask() } catch (e: CancellationException) { throw e } catch (_: Exception) { null }
    }
}
