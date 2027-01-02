package com.dialed.app.catalog

import com.dialed.app.wardrobe.FacePack
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File

/** Find a face: what tools/colours.py wrote fits the faces that the app really has. */
class FindTest {
    private val ids = FaceCatalog.faces.map { it.id }

    @Test fun `every colour has faces`() {
        assertEquals(Shade.entries.map { it.name }.toSet(), Shades.LOOKS.keys)
        for (s in Shade.entries) {
            assertTrue("$s ${s.wearers.size}", s.wearers.size >= 8)
            assertEquals("$s names a face that the app does not show", emptySet<String>(), s.wearers.keys - ids.toSet())
            assertEquals(s.wearers.size, Find(s).faces.size)
            assertEquals(s.wearers.keys, Find(s).looks.keys)
        }
    }

    /** A colour shows each face in a look that can go to the watch, and with a picture in that colour from the first moment. */
    @Test fun `every look is real and has its picture`() {
        val assets = File("src/main/assets")
        assertEquals(Shades.PICTURES, File(assets, "looks").list()!!.map { it.substringBefore('.') }.toSet())
        assumeTrue(File(assets, "faces").isDirectory)
        for (face in FaceCatalog.faces) {
            val pack = FacePack({ File(assets, "faces/${face.id}.apk").inputStream() }, { File(assets, "faces/${face.id}.var").inputStream() })
            for (s in Shade.entries) s.wearers[face.id]?.let { look ->
                assertEquals("${face.id} $s", look, pack.find(look).choices)
                if (look != pack.base.choices) assertTrue("${face.id} $s has no picture", Find.picture(face, look) != null)
            }
        }
    }

    @Test fun `the two filters work together and come back after the app was away`() {
        val free = Find(free = true); val blue = Find(Shade.BLUE); val both = Find(Shade.BLUE, true)
        assertEquals(FaceCatalog.groups.map { it.free }, free.faces)
        assertEquals(blue.faces.filter { it in free.faces }, both.faces)
        assertEquals(ids, Find().faces.map { it.id })
        assertTrue(!Find().on && Find().looks.isEmpty() && free.looks.isEmpty())
        for (f in listOf(Find(), free, blue, both)) assertEquals(f, Find.read(f.save()))
        assertEquals(Find(), Find.read("LILAC;false")) // a colour that a later version took out
        assertEquals("${blue.faces.size} blue faces", blue.title)
        assertEquals("${free.faces.size} free faces", free.title)
        assertEquals("2 of 7 are blue", blue.part(2, 7)); assertEquals("1 of 7 is blue and free", both.part(1, 7)); assertEquals("1 of 6 is free", free.part(1, 6))
        assertNull(Find.picture(FaceCatalog.faces[0], emptyMap()))
    }
}
