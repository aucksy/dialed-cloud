package com.dialed.app.shop

import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Group
import kotlin.math.ceil

/** Everything in one purchase: each face of today, and each group that comes later. The id is from the time of the first 80 faces: an id in Play Console can never change. */
const val ALL = "first_80"

/** The same without paying: what the code of the testers opens. Not for sale. */
const val EVERYTHING = "everything"

/** All that can be bought: each group, and everything together. */
val GOODS: List<String> = FaceCatalog.groups.map { it.id } + ALL

/** What this person may wear. [owned] holds product ids. */
data class Rights(val owned: Set<String> = emptySet()) {
    val everything: Boolean get() = EVERYTHING in owned || ALL in owned
    fun has(group: Group): Boolean = everything || group.id in owned
    /** Nothing is left to buy today: bought together, or one by one. */
    val full: Boolean get() = FaceCatalog.groups.all(::has)
    fun has(face: Face): Boolean = face.free || has(FaceCatalog.groupOf(face))
}

/**
 * The counter of the shop: is it open, and what does each thing cost, in the money of the person's own country.
 * An open counter can still miss a price: Google shows a new product some hours after we make it.
 * [said] is what Google told us when something went wrong. Only a test version shows it.
 */
data class Counter(val state: State = State.OPENING, val prices: Map<String, String> = emptyMap(), val said: String? = null, /** The same prices as numbers. */ val sums: Map<String, Long> = emptyMap()) {
    /** CLOSED: Google did not answer. EMPTY: it answered, and has nothing of ours for sale here. */
    enum class State { OPENING, OPEN, CLOSED, EMPTY }
    operator fun get(product: String): String? = prices[product]
    /** For about the price of how many groups one gets everything: 4 when a group is 79 and everything 299. Null when it is no bargain, or not known. */
    val worth: Int? get() {
        val all = sums[ALL] ?: return null
        val group = FaceCatalog.groups.mapNotNull { sums[it.id] }.minOrNull()?.takeIf { it > 0 } ?: return null
        return ceil(all.toDouble() / group - 0.02).toInt().takeIf { it < FaceCatalog.groups.size - 2 }
    }
    /** Each thing has its price. */
    val full: Boolean get() = state == State.OPEN && GOODS.all { it in prices }
}

/** How the last wish to buy went. */
sealed interface Payment {
    data object None : Payment
    data object Going : Payment
    /** Paid in cash at a shop, for example: Google tells us later. */
    data object Waits : Payment
    data class Done(val product: String) : Payment
    data class Failed(val text: String, val said: String? = null) : Payment
}
