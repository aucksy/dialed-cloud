package com.dialed.app.transport

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.util.Log
import androidx.core.content.ContextCompat
import androidx.wear.remote.interactions.RemoteActivityHelper
import com.dialed.app.wear.common.WearConstants
import com.google.android.gms.wearable.Wearable
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withTimeoutOrNull
import kotlin.coroutines.resume

/**
 * Opens something on the watch from the phone, always because a person tapped a button for it. What happens there is
 * seen by the capability of the watch app and by its answers, never by the result of these calls.
 */
class WatchAppInstaller(context: Context) {

    private val app = context.applicationContext

    /** The page of Dialed in the watch's own Play Store. */
    suspend fun openListingOnWatch(): Boolean = open("market://details?id=${app.packageName}")

    /** The watch app. */
    suspend fun openDialedOnWatch(): Boolean = open(WearConstants.WATCH_DEEP_LINK)

    private suspend fun open(link: String): Boolean = try {
        withTimeoutOrNull(12_000) {
            val near = Wearable.getNodeClient(app).connectedNodes.await()
            val node = (near.firstOrNull { it.isNearby } ?: near.firstOrNull())?.id ?: return@withTimeoutOrNull false
            launch(Intent(Intent.ACTION_VIEW, Uri.parse(link)).addCategory(Intent.CATEGORY_BROWSABLE), node)
            true
        } == true
    } catch (e: CancellationException) {
        throw e
    } catch (e: Exception) {
        Log.w("WatchAppInstaller", "the watch did not open $link", e)
        false
    }

    /** `startRemoteActivity` gives a ListenableFuture. */
    private suspend fun launch(intent: Intent, node: String) = suspendCancellableCoroutine { cont ->
        val future = RemoteActivityHelper(app).startRemoteActivity(intent, node)
        future.addListener({
            if (cont.isActive) runCatching { future.get() }.onSuccess { cont.resume(Unit) }.onFailure { cont.resumeWith(Result.failure(it)) }
        }, ContextCompat.getMainExecutor(app))
        cont.invokeOnCancellation { future.cancel(false) }
    }
}
