package com.dialed.app.ui.parts

import androidx.compose.foundation.gestures.Orientation
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.nestedscroll.NestedScrollSource
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** What the hand feels, without a phone. */
class TouchTest {
    private val felt = ArrayList<Pair<Long, Feel>>()
    private var now = 10_000L
    private val hand = Touch({ felt += now to it }) { now }

    @Test fun aRowOfTicksIsNoBuzz() {
        repeat(200) { hand.grain(); now += 8 } // a very fast throw: 1.6 seconds
        assertTrue(felt.zipWithNext().all { (a, b) -> b.first - a.first >= 50 })
        assertTrue("${felt.size}", felt.size in 25..33)
    }

    @Test fun aSmallOneNeverCutsALargerOne() {
        hand.beat(); now += 60; hand.tick(); now += 60; hand.grain(); now += 60; hand.step()
        assertEquals(listOf(Feel.BEAT), felt.map { it.second })
        now += 60; hand.tick()
        assertEquals(listOf(Feel.BEAT, Feel.TICK), felt.map { it.second })
        now += 5; hand.land() // a larger one comes at once
        assertEquals(Feel.LAND, felt.last().second)
    }

    @Test fun offIsOff() {
        hand.on = false
        Feel.entries.forEach { hand.play(it); now += 1_000 }
        assertTrue(felt.isEmpty())
    }

    /** A list of 1000 dots with a notch each 100: ten grains on the way down, and one bump at the end, however often the finger pushes. */
    @Test fun aListHasNotchesAndOneEnd() {
        val list = Notches(hand, Orientation.Vertical, 100f, Feel.GRAIN)
        fun push(went: Float, left: Float = 0f) { list.onPostScroll(Offset(0f, went), Offset(0f, left), NestedScrollSource.UserInput); now += 1_000 }
        push(0f, 30f) // at the start, up: nothing has moved yet
        assertTrue(felt.isEmpty())
        repeat(40) { push(-25f) }
        assertEquals(List(10) { Feel.GRAIN }, felt.map { it.second })
        push(0f, -25f); push(0f, -25f); push(0f, -25f)
        assertEquals(1, felt.count { it.second == Feel.END })
        push(25f); push(-25f, -10f)
        assertEquals(2, felt.count { it.second == Feel.END })
        list.onPostScroll(Offset(500f, 0f), Offset.Zero, NestedScrollSource.UserInput) // a tray that turns to the side is no matter of this list
        assertEquals(12, felt.size)
    }
}
