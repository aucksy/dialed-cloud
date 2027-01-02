package com.dialed.app.wardrobe

import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File
import java.util.zip.ZipFile

/** The real packs that wardrobe.py put into the assets. Skipped where they were not built. */
class LineTest {
    private val assets = File("src/main/assets/faces")
    private fun open(face: Face) = FacePack({ File(assets, "${face.id}.apk").inputStream() }, { File(assets, "${face.id}.var").inputStream() })

    @Test fun `catalog and line json list the same faces in the same order`() {
        val line = Regex("\"(\\w+)\":").findAll(File("../tools/line.json").readText()).map { "lucent_" + it.groupValues[1] }.toList()
        assertEquals(line, FaceCatalog.every.map { it.id })
    }

    @Test fun `every look rebuilds to a whole apk`() {
        assumeTrue(assets.isDirectory)
        assertEquals(FaceCatalog.faces.map { it.id }.toSet(), assets.list()!!.map { it.substringBefore('.') }.toSet()) // and nothing that waits is in the bundle
        val seen = HashSet<String>()
        val tmp = File.createTempFile("look", ".apk")
        for (face in FaceCatalog.faces) {
            val pack = open(face)
            for (v in pack.variants) {
                assertTrue(v.packageName, seen.add(v.packageName) && Wardrobe.faceOf(v.packageName) === face)
                assertTrue(v.token, ':' in v.token)
                tmp.outputStream().use { pack.writeApk(v, it) }
                ZipFile(tmp).use { z ->
                    val xml = z.getInputStream(z.getEntry("res/raw/watchface.xml")).use { it.readBytes().decodeToString() }
                    z.entries().asSequence().forEach { e -> z.getInputStream(e).use { it.readBytes() } } // reads check each CRC
                    assertEquals("${face.name} reads the pulse", "[HEART_RATE]" in xml, FaceCatalog.readsPulse(face))
                    for ((key, value) in v.choices) {
                        val tag = Regex("<\\w+Configuration\\b(?=[^>]*\\bid=\"$key(v\\d+)?\")[^>]*\\bdefaultValue=\"([^\"]*)\"").find(xml)
                        assertEquals("${v.packageName} $key", value, tag?.groupValues?.get(2))
                    }
                }
            }
        }
        tmp.delete()
    }

    /** The looks that the watch test in :wear pushes, rebuilt by the phone's own code. */
    @Test fun `write the looks for the watch test`() {
        assumeTrue(assets.isDirectory)
        val out = File("build/proof").apply { deleteRecursively(); mkdirs() }
        fun write(name: String, id: String, choices: Map<String, String>) {
            val pack = open(FaceCatalog.faces.first { it.id == id })
            val v = pack.find(choices)
            assertEquals(choices, v.choices)
            File(out, "$name.apk").outputStream().use { pack.writeApk(v, it) }
            File(out, "$name.txt").writeText("${v.packageName}\n${v.token}")
        }
        write("a", "lucent_soleil", mapOf("tone" to "1", "finish" to "0"))
        write("b", "lucent_soleil", mapOf("tone" to "4", "finish" to "2"))
        write("c", "lucent_gt", mapOf("tone" to "3", "lume" to "1"))
        write("d", "lucent_topplate", mapOf("look" to "2")) // the newest faces
        write("e", "lucent_seawindow", mapOf("look" to "1"))
        write("f", "lucent_silk", mapOf("look" to "1"))
    }
}
