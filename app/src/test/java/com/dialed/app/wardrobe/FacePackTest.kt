package com.dialed.app.wardrobe

import com.dialed.app.catalog.FaceCatalog
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertThrows
import org.junit.Test
import java.io.ByteArrayOutputStream
import java.io.DataOutputStream
import java.io.IOException
import java.util.zip.Deflater
import java.util.zip.DeflaterOutputStream

class FacePackTest {
    private val family = "com.dialedfaces.app.watchfacepush.lucent.pulse"
    private val head = ByteArray(200_000) { (it * 31 % 251).toByte() }
    private val ids = listOf("TRUE" to "0", "TRUE" to "1", "TRUE" to "2", "FALSE" to "0", "FALSE" to "1", "FALSE" to "2")
        .map { (e, l) -> "effort=$e;look=$l" }
    private val apks = ids.mapIndexed { i, id -> head + ByteArray(20_000 + i * 777) { (it * (i + 3) % 127).toByte() } + id.toByteArray() }

    private fun bytes(magic: String = "DVP1"): ByteArray {
        val tails = apks.map { apk ->
            ByteArrayOutputStream().also { o ->
                DeflaterOutputStream(o, Deflater(9, true)).use { it.write(apk, head.size, apk.size - head.size) }
            }.toByteArray()
        }
        val out = ByteArrayOutputStream()
        DataOutputStream(out).run {
            writeUTF(magic); writeInt(head.size); writeInt(ids.size)
            ids.forEachIndexed { i, id ->
                writeUTF(id); writeUTF("$family.v%03d".format(i)); writeUTF("token$i==:x")
                writeInt(tails[i].size); writeInt(apks[i].size - head.size)
            }
            tails.forEach { write(it) }
        }
        return out.toByteArray()
    }

    private fun pack(b: ByteArray = bytes()) = FacePack({ apks[0].inputStream() }, { b.inputStream() })

    @Test fun `every look is rebuilt byte for byte`() {
        val p = pack()
        assertEquals(ids, p.variants.map { it.id })
        p.variants.forEachIndexed { i, v ->
            assertEquals("token$i==:x", v.token)
            assertArrayEquals(apks[i], ByteArrayOutputStream().also { p.writeApk(v, it) }.toByteArray())
        }
    }

    @Test fun `find takes the picked look`() {
        assertEquals("effort=FALSE;look=2", pack().find(mapOf("look" to "2", "effort" to "FALSE")).id)
    }

    @Test fun `find keeps the base value for what is missing or unknown`() {
        val p = pack()
        assertSame(p.base, p.find(emptyMap()))
        assertEquals("effort=TRUE;look=1", p.find(mapOf("look" to "1")).id)
        assertEquals("effort=FALSE;look=0", p.find(mapOf("look" to "99", "effort" to "FALSE", "seconds" to "TRUE")).id)
    }

    @Test fun `a damaged pack is refused`() {
        assertThrows(IOException::class.java) { pack(bytes(magic = "DVP9")) }
        assertThrows(IOException::class.java) { pack(bytes().let { it.copyOf(it.size - 5) }) }
    }

    @Test fun `package leads back to face and look`() {
        assertEquals(family, Wardrobe.family("$family.v012"))
        assertEquals(WornLook("lucent_pulse", mapOf("effort" to "FALSE", "look" to "1")), Wardrobe.lookOf("$family.v004") { pack() })
        // An older app's look, or a pack that cannot be read: still the right face.
        assertEquals(WornLook("lucent_pulse", emptyMap()), Wardrobe.lookOf("$family.v099") { pack() })
        assertEquals(WornLook("lucent_pulse", emptyMap()), Wardrobe.lookOf("$family.v001") { throw IOException() })
        // The bundled default face and faces of the old store are not ours to show.
        assertNull(Wardrobe.faceOf("com.dialedfaces.app.watchfacepush.dialed.classic"))
        assertNull(Wardrobe.faceOf("com.dialedfaces.app.watchfacepush.vakt.gt"))
        FaceCatalog.faces.forEach { assertSame(it, Wardrobe.faceOf(it.packageName + ".v000")) }
    }
}
