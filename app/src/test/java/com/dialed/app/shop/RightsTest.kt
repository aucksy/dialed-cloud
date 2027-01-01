package com.dialed.app.shop

import android.app.Application
import com.android.billingclient.api.Purchase
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.HIDE_WAITING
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
        for (g in groups) assertEquals(listOf(g.free), g.faces.filter { r.has(it) })
        assertEquals(groups.size, FaceCatalog.faces.count { r.has(it) })
        for (g in groups) assertTrue(g.name, g.faces.size >= 5 && g.paid.size >= 4)
    }

    @Test fun `a group opens its own faces and no others`() {
        val r = Rights(setOf(groups[0].id))
        assertTrue(groups[0].faces.all { r.has(it) })
        assertFalse(groups[1].paid.any { r.has(it) })
        assertFalse(r.everything)
    }

    @Test fun `the code of the testers opens everything`() = assertTrue(Rights(setOf(EVERYTHING)).let { r -> r.everything && FaceCatalog.faces.all { r.has(it) } && groups.all { r.has(it) } })

    /** The promise of the shop: each face of today, and each group that comes later. */
    @Test fun `everything opens all faces and each later group`() {
        val later = groups[0].copy(id = "group_later")
        for (id in listOf(ALL, EVERYTHING)) {
            val r = Rights(setOf(id))
            assertTrue(id, r.everything && r.full && FaceCatalog.faces.all { r.has(it) } && groups.all { r.has(it) } && r.has(later))
        }
        val each = Rights(groups.map { it.id }.toSet()) // bought one by one: nothing is left today, but a later group is not theirs
        assertTrue(each.full); assertFalse(each.everything); assertFalse(each.has(later))
        assertFalse(Rights(groups.drop(1).map { it.id }.toSet()).full)
        assertEquals(16, groups.size); assertEquals(FaceCatalog.faces.size, FaceCatalog.faces.map { it.id }.toSet().size)
    }

    private fun worth(group: Double, all: Double) =
        Counter(sums = GOODS.associateWith { ((if (it == ALL) all else group) * 1_000_000).toLong() }).worth

    /** "For about the price of 4 groups": the words follow the prices of Google in each country, and never promise too much. */
    @Test fun `what everything is worth is counted from the real prices`() {
        assertEquals(4, worth(79.0, 299.0)); assertEquals(4, worth(2.49, 9.99)); assertEquals(5, worth(2.49, 10.49)); assertEquals(4, worth(100.0, 400.0))
        (groups.size - 2).let { n -> assertEquals(null, worth(2.49, 2.49 * n)); assertEquals(null, worth(2.49, 2.49 * n - 0.9)); assertEquals(n - 1, worth(2.49, 2.49 * (n - 1))) } // no bargain: no such words
        assertEquals(null, Counter().worth); assertEquals(null, Counter(sums = mapOf(ALL to 9_990_000L)).worth)
        assertEquals(4, TestMode.EXAMPLES.worth)
    }

    /** The switch HIDE_WAITING, both ways. */
    @Test fun `faces that wait can go, and nothing else changes`() {
        val all = FaceCatalog.whole
        val open = FaceCatalog.shown(all, false); val shut = FaceCatalog.shown(all, true)
        assertEquals(173, all.sumOf { it.faces.size }); assertEquals(32, open.sumOf { it.faces.size } - shut.sumOf { it.faces.size })
        assertEquals(open.map { it.id }, shut.map { it.id })
        assertFalse(shut.any { g -> g.faces.any { it.waits } })
        for (g in open + shut) { assertEquals(g.name, 1, g.faces.count { it.free }); assertTrue(g.name, g.paid.size >= 4) }
        assertEquals(open.map { it.free }, shut.map { it.free }) // no free face waits
        for (f in all.flatMap { it.faces }) assertTrue(f.name, FaceCatalog.groupOf(f) in FaceCatalog.groups) // also one that is hidden has its group
        assertEquals(if (HIDE_WAITING) shut else open, FaceCatalog.groups)
        assertEquals("lucent_soleil", FaceCatalog.first.id); assertTrue(FaceCatalog.first.free && FaceCatalog.first in FaceCatalog.faces)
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
        assertFalse(Counter(Counter.State.OPEN, all - ALL).full); assertFalse(Counter(Counter.State.CLOSED).full); assertFalse(Counter().full)
    }

    /** These ids stand in Play Console and on people's receipts. They can never change. */
    @Test fun `the ids of the goods`() = assertEquals(listOf("group_classics", "group_chrono", "group_tools", "group_sky", "group_wrist", "group_cloth", "group_tailor", "group_study", "group_sport", "group_machines", "group_dark", "group_glance", "group_flowers", "group_worlds", "group_orb", "group_art", "first_80"), GOODS)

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
