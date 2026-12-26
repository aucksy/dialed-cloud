package com.dialed.app.shop

import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.catalog.Group

/** The ten groups of December 2026 in one purchase. Groups that come later are not in it. The id of the product in Play Console: it can never change. */
const val FIRST_80 = "first_80"

/** What the code of the testers opens: each face there is. Not for sale. */
const val EVERYTHING = "everything"

/** All that can be bought: each group, and the first ten together. */
val GOODS: List<String> = FaceCatalog.groups.map { it.id } + FIRST_80

/** What this person may wear. [owned] holds product ids. */
data class Rights(val owned: Set<String> = emptySet()) {
    val everything: Boolean get() = EVERYTHING in owned
    fun has(group: Group): Boolean = everything || group.id in owned || (FIRST_80 in owned && group in FaceCatalog.first)
    /** Nothing of the first ten groups is left to buy: bought together, or one by one. */
    val first80: Boolean get() = FaceCatalog.first.all(::has)
    fun has(face: Face): Boolean = face.free || has(FaceCatalog.groupOf(face))
}

/**
 * The counter of the shop: is it open, and what does each thing cost, in the money of the person's own country.
 * An open counter can still miss a price: Google shows a new product some hours after we make it.
 * [said] is what Google told us when something went wrong. Only a test version shows it.
 */
data class Counter(val state: State = State.OPENING, val prices: Map<String, String> = emptyMap(), val said: String? = null) {
    /** CLOSED: Google did not answer. EMPTY: it answered, and has nothing of ours for sale here. */
    enum class State { OPENING, OPEN, CLOSED, EMPTY }
    operator fun get(product: String): String? = prices[product]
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
