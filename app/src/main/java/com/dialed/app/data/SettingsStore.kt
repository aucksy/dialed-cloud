package com.dialed.app.data

import android.content.Context
import android.util.Log
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.MutablePreferences
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.core.stringSetPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import java.io.IOException
import com.dialed.app.shop.TestMode

private val Context.settingsDataStore by preferencesDataStore("dialed_settings")

/** Where the app begins: with the welcome, or with the first page in the view the person chose last ([wall]: all faces at once), at the face they saw last. */
data class Start(val welcomed: Boolean, val faceId: String?, val wall: Boolean = true)

class SettingsStore(private val context: Context) {
    private val welcomedKey = booleanPreferencesKey("welcomed")
    private val lastFaceKey = stringPreferencesKey("last_face")
    private val wallKey = booleanPreferencesKey("wall_first")
    private val metKey = booleanPreferencesKey("met_watch")
    private val testKeys = listOf("test_on", "test_free", "test_examples").map(::booleanPreferencesKey)
    private val codeKey = booleanPreferencesKey("tester_code")
    private val ownedKey = stringSetPreferencesKey("owned")
    private val wornKey = stringSetPreferencesKey("worn")
    private val heartsKey = stringPreferencesKey("hearts")
    private val offerKey = booleanPreferencesKey("offer_closed")
    private val feelsKey = booleanPreferencesKey("feels")
    private val shareKey = booleanPreferencesKey("share")
    private val freshKey = stringSetPreferencesKey("share_worn")    // worn, and the counter does not know it yet
    private val dayKey = stringPreferencesKey("share_day")          // the day, and the faces that were noted on it
    private val toldKey = stringSetPreferencesKey("share_hearts")   // the hearts that the counter knows

    private val data: Flow<Preferences> = context.settingsDataStore.data.catch { if (it is IOException) emit(emptyPreferences()) else throw it }

    /** A phone with no room left must not end the app because a colour could not be remembered. */
    private suspend fun edit(change: (MutablePreferences) -> Unit) {
        try { context.settingsDataStore.edit(change) } catch (e: IOException) { Log.w("SettingsStore", "not saved", e) }
    }

    val start: Flow<Start> = data.map { Start(it[welcomedKey] ?: false, it[lastFaceKey], it[wallKey] ?: true) }

    suspend fun setWelcomed() = edit { it[welcomedKey] = true }

    suspend fun setLastFace(id: String) = edit { it[lastFaceKey] = id }

    /** The view of the first page: the wall of all faces, or the collections. */
    suspend fun setWall(on: Boolean) = edit { it[wallKey] = on }

    /** True after the watch was ready one time: then "not in reach" is no news for the first page. */
    val met: Flow<Boolean> = data.map { it[metKey] ?: false }

    suspend fun setMet() = edit { it[metKey] = true }

    val test: Flow<TestMode> = data.map { d -> testKeys.map { d[it] ?: false }.let { (on, free, examples) -> TestMode(on && TestMode.HERE, free, examples) } }

    suspend fun setTest(t: TestMode) = edit { d -> testKeys.zip(listOf(t.on, t.free, t.examples)).forEach { (k, v) -> d[k] = v } }

    /** True while the code for testers is in: it opens all faces and is no purchase. */
    val code: Flow<Boolean> = data.map { it[codeKey] ?: false }

    suspend fun setCode(on: Boolean) = edit { it[codeKey] = on }

    /** Face id to its choices, kept as "look:lucent_gt" = "tone=3;lume=1". */
    val looks: Flow<Map<String, Map<String, String>>> = data.map { all ->
        all.asMap().entries.filter { it.key.name.startsWith(LOOK) }.associate { (k, v) -> k.name.removePrefix(LOOK) to readLook(v.toString()) }
    }

    suspend fun setLook(faceId: String, choices: Map<String, String>) = edit { it[stringPreferencesKey(LOOK + faceId)] = writeLook(choices) }

    /** The ids of what this person bought: a copy of what Google knows, for when there is no connection. */
    val owned: Flow<Set<String>> = data.map { it[ownedKey] ?: emptySet() }

    suspend fun setOwned(ids: Set<String>) = edit { it[ownedKey] = ids }

    /** The ids of the faces that were on the wrist at some time: the collection. */
    val worn: Flow<Set<String>> = data.map { it[wornKey] ?: emptySet() }

    suspend fun addWorn(id: String) = edit { d -> d[wornKey] = (d[wornKey] ?: emptySet()) + id }

    /** The ids of the faces with a heart, the newest first. They stay on the phone, unless the person said yes to [share]. */
    val hearts: Flow<List<String>> = data.map { it[heartsKey].orEmpty().split(' ').filter(String::isNotEmpty) }

    /** Gives a heart, or takes it back. */
    suspend fun heart(id: String) = edit { d ->
        val now = d[heartsKey].orEmpty().split(' ').filter(String::isNotEmpty)
        d[heartsKey] = (if (id in now) now - id else listOf(id) + now).joinToString(" ")
    }

    /** True: the person closed the card with the offer on the first page. It does not come back. */
    val offerClosed: Flow<Boolean> = data.map { it[offerKey] ?: false }

    suspend fun closeOffer() = edit { it[offerKey] = true }

    /** False: the app never vibrates. */
    val feels: Flow<Boolean> = data.map { it[feelsKey] ?: true }

    suspend fun setFeels(on: Boolean) = edit { it[feelsKey] = on }

    /** May we count which faces are worn and have a heart? Null: not asked yet. Only true lets anything out. */
    val share: Flow<Boolean?> = data.map { it[shareKey] }

    /** A no also forgets what was not told yet. */
    suspend fun setShare(on: Boolean) = edit { it[shareKey] = on; if (!on) it.remove(freshKey) }

    /** The watch wears this face on this [day]: one count for each face and day. */
    suspend fun noteWorn(id: String, day: String) = edit { d ->
        val noted = d[dayKey].orEmpty().split(' ').let { if (it.first() == day) it else listOf(day) }
        if (d[shareKey] == true && id !in noted) {
            d[dayKey] = (noted + id).joinToString(" ")
            d[freshKey] = (d[freshKey] ?: emptySet()) + id
        }
    }

    /** What the counter does not know yet. Empty without a yes. */
    suspend fun slip(): Slip {
        val d = data.first()
        if (d[shareKey] != true) return Slip()
        val now = d[heartsKey].orEmpty().split(' ').filter(String::isNotEmpty)
        val told = d[toldKey] ?: emptySet()
        return Slip((d[freshKey] ?: emptySet()).sorted().take(Slip.MOST), (now - told).take(Slip.MOST), (told - now.toSet()).sorted().take(Slip.MOST))
    }

    /** The counter has got [slip]. */
    suspend fun told(slip: Slip) = edit { d ->
        d[freshKey] = (d[freshKey] ?: emptySet()) - slip.worn.toSet()
        d[toldKey] = (d[toldKey] ?: emptySet()) + slip.heart - slip.unheart.toSet()
    }

    private companion object { const val LOOK = "look:" }
}

internal fun writeLook(choices: Map<String, String>): String = choices.entries.joinToString(";") { "${it.key}=${it.value}" }

internal fun readLook(text: String): Map<String, String> =
    text.split(';').filter { '=' in it }.associate { it.substringBefore('=') to it.substringAfter('=') }
