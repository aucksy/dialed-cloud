package com.dialed.app.wardrobe

import android.content.res.AssetManager
import java.io.ByteArrayInputStream
import java.io.DataInputStream
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.Inflater
import java.util.zip.InflaterInputStream

/** One look of a face: an APK of its own whose defaults are [choices], with its own push token. */
class Variant internal constructor(
    val id: String,             // "tone=3;finish=1"
    val packageName: String,    // "com.dialedfaces.app.watchfacepush.lucent.soleil.v010"
    val token: String,
    internal val at: Long,      // where its packed tail starts in <key>.var
    internal val packedLen: Int,
    internal val rawLen: Int,
) {
    val choices: Map<String, String> = id.split(';').associate { it.substringBefore('=') to it.substringAfter('=') }
}

/**
 * All looks of one face, as written by tools/wardrobe.py: the complete base APK plus a small tail per look.
 * An APK is the first [headLen] bytes of the base APK followed by the inflated tail, byte for byte what CI
 * signed and validated. Holds only the index, so it is cheap to keep. Opening and writing do file work:
 * keep them off the main thread.
 */
class FacePack internal constructor(
    private val apk: () -> InputStream,
    private val tails: () -> InputStream,
) {
    private val headLen: Int
    val variants: List<Variant>

    /** The look the face itself starts with, the one its preview shows. */
    val base: Variant get() = variants.first()

    init {
        val all = tails().use { it.readBytes() }
        val bytes = ByteArrayInputStream(all)
        val d = DataInputStream(bytes)
        if (d.readUTF() != MAGIC) throw IOException("not a face pack")
        headLen = d.readInt()
        val rows = List(d.readInt()) { Row(d.readUTF(), d.readUTF(), d.readUTF(), d.readInt(), d.readInt()) }
        var at = (all.size - bytes.available()).toLong()
        variants = rows.map { r -> Variant(r.id, r.pkg, r.token, at, r.packed, r.raw).also { at += r.packed } }
        if (variants.isEmpty() || at != all.size.toLong()) throw IOException("damaged face pack")
    }

    /** The look for [choices]. A setting that is unknown, missing or has no such option keeps the base's value. */
    fun find(choices: Map<String, String>): Variant {
        val want = base.choices.mapValues { (key, own) ->
            choices[key]?.takeIf { v -> variants.any { it.choices[key] == v } } ?: own
        }
        return variants.firstOrNull { it.choices == want } ?: base
    }

    fun byPackage(packageName: String): Variant? = variants.firstOrNull { it.packageName == packageName }

    fun writeApk(variant: Variant, out: OutputStream) {
        apk().use { it.copyExactly(headLen, out) }
        val packed = ByteArray(variant.packedLen)
        tails().use { s ->
            val d = DataInputStream(s)
            var left = variant.at
            while (left > 0) {
                val n = d.skip(left)
                if (n > 0) left -= n else { d.readByte(); left-- }
            }
            d.readFully(packed)
        }
        val inflater = Inflater(true)
        try {
            // Raw deflate may ask for one byte past the end; hence the spare zero.
            InflaterInputStream(ByteArrayInputStream(packed.copyOf(packed.size + 1)), inflater).copyExactly(variant.rawLen, out)
        } finally {
            inflater.end()
        }
    }

    private fun InputStream.copyExactly(count: Int, out: OutputStream) {
        val buf = ByteArray(64 * 1024)
        var left = count
        while (left > 0) {
            val n = read(buf, 0, minOf(left, buf.size))
            if (n < 0) throw IOException("face pack ends too early")
            out.write(buf, 0, n)
            left -= n
        }
    }

    private class Row(val id: String, val pkg: String, val token: String, val packed: Int, val raw: Int)

    companion object {
        private const val MAGIC = "DVP1"

        /** [key] is the catalog id, e.g. "lucent_soleil". */
        fun open(assets: AssetManager, key: String): FacePack =
            FacePack({ assets.open("faces/$key.apk") }, { assets.open("faces/$key.var") })
    }
}
