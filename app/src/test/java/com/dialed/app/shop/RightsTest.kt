package com.dialed.app.shop

import android.app.Application
import com.android.billingclient.api.Purchase
import com.dialed.app.catalog.FaceCatalog
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(application = Application::class)
class RightsTest {
    private val groups = FaceCatalog.groups

    @Test fun `with nothing bought, one face of each group is open`() {
        val r = Rights()
        for (g in groups) assertEquals(listOf(g.faces[0]), g.faces.filter { r.has(it) })
        assertEquals(groups.size, FaceCatalog.faces.count { r.has(it) })
        for (g in groups) assertTrue(g.name, g.faces.size >= 8 && g.paid.size >= 6)
    }

    @Test fun `a group opens its own faces and no others`() {
        val r = Rights(setOf(groups[0].id))
        assertTrue(groups[0].faces.all { r.has(it) })
        assertFalse(groups[1].paid.any { r.has(it) })
        assertFalse(r.everything)
    }

    @Test fun `the code of the testers opens everything`() = assertTrue(Rights(setOf(EVERYTHING)).let { r -> r.everything && FaceCatalog.faces.all { r.has(it) } && groups.all { r.has(it) } })

    /** What people paid for: the ten groups of 1.7.1, for ever, and no group that comes later. */
    @Test fun `all 80 faces opens the first ten groups and no later one`() {
        val r = Rights(setOf(FIRST_80))
        assertEquals(10, FaceCatalog.first.size); assertEquals(80, FaceCatalog.firstFaces.size)
        assertTrue(r.first80 && FaceCatalog.firstFaces.all { r.has(it) }); assertFalse(r.everything)
        val later = groups[0].copy(id = "group_later")
        assertFalse(r.has(later)); assertTrue(Rights(setOf(EVERYTHING)).has(later)); assertTrue(Rights(setOf(FIRST_80, "group_later")).has(later))
        assertTrue(Rights(FaceCatalog.first.map { it.id }.toSet()).first80); assertTrue(Rights(setOf(EVERYTHING)).first80)
        assertFalse(Rights(FaceCatalog.first.drop(1).map { it.id }.toSet()).first80)
    }

    @Test fun `an id we do not know opens nothing`() = assertEquals(groups.size, FaceCatalog.faces.count { Rights(setOf("group_old", "")).has(it) })

    @Test fun `the test code opens only with the right words`() {
        assertEquals("f1b95a867b31f1dca07e673c3e49b9358a9bd97728b9d9645b92e2e3278fcc34", TestMode.print(" JUST-atest 42"))
        assertFalse(TestMode.opens("justatest42")); assertFalse(TestMode.opens("")); assertFalse(TestMode.opens("--"))
        for (wrong in listOf("justatest42", "", "--")) assertFalse(TesterCode.opens(wrong))
    }

    @Test fun `without the code nothing is free and no price is made up`() {
        val nobody = TestMode(on = false, free = true, examples = true)
        val closed = Counter(Counter.State.CLOSED)
        assertFalse(nobody.opensAll); assertEquals(closed, nobody.counter(closed)); assertFalse(nobody.practises(closed))
        val real = Counter(Counter.State.OPEN, mapOf("first_80" to "₹299"))
        val maker = TestMode(on = true, free = false, examples = true)
        assertEquals(real, maker.counter(real)); assertFalse(maker.practises(real)); assertTrue(maker.practises(closed)); assertFalse(maker.opensAll)
        assertEquals(GOODS.toSet(), TestMode.EXAMPLES.prices.keys)
        val asks = real.copy(state = Counter.State.OPENING) // asking once more must not turn a real shop into practice
        assertEquals(asks, maker.counter(asks)); assertFalse(maker.practises(asks))
    }

    @Test fun `a counter without one price is not full, so the shop asks Google again`() {
        val all = GOODS.associateWith { "₹79" }
        assertTrue(Counter(Counter.State.OPEN, all).full)
        assertFalse(Counter(Counter.State.OPEN, all - FIRST_80).full); assertFalse(Counter(Counter.State.CLOSED).full); assertFalse(Counter().full)
    }

    /** These ids stand in Play Console and on people's receipts. They can never change. */
    @Test fun `the ids of the goods`() = assertEquals(listOf("group_classics", "group_wrist", "group_orb", "group_dark", "group_glance", "group_flowers", "group_worlds", "group_machines", "group_sport", "group_art", "first_80"), GOODS)

    private fun bought(id: String, state: Int, confirmed: Boolean) =
        Purchase("""{"productIds":["$id"],"purchaseState":$state,"purchaseToken":"t-$id","acknowledged":$confirmed}""", "")

    @Test fun `a payment that waits opens nothing, and only paid things are confirmed`() {
        val books = Books.of(listOf(bought("group_art", 0, false), bought("group_worlds", 0, true), bought("everything", 4, false)))
        assertEquals(setOf("group_art", "group_worlds"), books.owned)
        assertEquals(setOf("everything"), books.waiting)
        assertEquals(listOf("t-group_art"), books.unconfirmed.map { it.purchaseToken })
    }

    @Test fun `an empty list, as after a refund, owns nothing`() = assertTrue(Books.of(emptyList()).owned.isEmpty())
}
