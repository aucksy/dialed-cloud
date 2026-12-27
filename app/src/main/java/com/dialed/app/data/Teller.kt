package com.dialed.app.data

import android.os.Build
import android.util.Log
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/** All that a phone ever tells the counter: names of faces. No name, no id, no place, no time, no kind of phone. */
data class Slip(val worn: List<String> = emptyList(), val heart: List<String> = emptyList(), val unheart: List<String> = emptyList()) {
    val empty get() = worn.isEmpty() && heart.isEmpty() && unheart.isEmpty()

    fun json(practice: Boolean = false): String {
        fun names(ids: List<String>) = JSONArray(ids.map { it.substringAfter('_') })
        val all = JSONObject().put("v", 1).put("worn", names(worn)).put("heart", names(heart)).put("unheart", names(unheart))
        if (practice) all.put("practice", true)
        return all.toString()
    }

    companion object { const val MOST = 40 } // of one kind in one message, as in counter/worker.src.js
}

/**
 * Tells the counter (counter/worker.src.js) which faces are worn and which have a heart, but only after a yes (ui/share/AskScreen):
 * without it [SettingsStore.slip] is empty. What does not get through waits for the next time.
 */
class Teller(private val settings: SettingsStore, private val practice: Boolean = EMULATOR, private val post: suspend (String) -> Boolean = ::send) {
    private val turn = Mutex()

    suspend fun tell(): Unit = turn.withLock {
        val slip = settings.slip()
        if (slip.empty || !post(slip.json(practice))) return@withLock
        settings.told(slip)
        Log.i("Dialed", "shared: ${slip.worn.size} worn, ${slip.heart.size} hearts, ${slip.unheart.size} taken back")
    }

    /** The app may leave the screen while this runs. */
    fun tellSoon() { apart.launch { tell() } }

    private companion object {
        val apart = CoroutineScope(SupervisorJob() + Dispatchers.Default)
        val EMULATOR = Build.HARDWARE == "ranchu" || Build.HARDWARE == "goldfish" // our robots count on a page of their own
    }
}

private const val COUNTER = "https://dialed-count.simpleapps108.workers.dev/count"

private suspend fun send(slip: String): Boolean = withContext(Dispatchers.IO) {
    var line: HttpURLConnection? = null
    try {
        line = (URL(COUNTER).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"; doOutput = true; useCaches = false; instanceFollowRedirects = false
            connectTimeout = 10_000; readTimeout = 10_000
            setRequestProperty("Content-Type", "application/json")
            setRequestProperty("User-Agent", "Dialed") // Android's own would name the kind of phone
        }
        line.outputStream.use { it.write(slip.toByteArray()) }
        line.responseCode.let { it == 204 || it == 400 } // 400: the counter knows none of these faces, and will not tomorrow
    } catch (e: Exception) {
        Log.i("Dialed", "not shared yet: ${e.javaClass.simpleName}"); false
    } finally { line?.disconnect() }
}
