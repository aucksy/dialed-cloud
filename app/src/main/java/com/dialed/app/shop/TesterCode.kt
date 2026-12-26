package com.dialed.app.shop

/**
 * "I have a code" on the page More: it opens all faces for people who test Dialed, first of all Google's own reviewers, who
 * cannot buy. Everybody can see the line; the code stands in Play Console (Sign in details). It is never sold.
 * Only the fingerprint of the code is in here.
 */
object TesterCode {
    private const val PRINT = "3746b0032e3cb38614a4d3827d11796c61f23d21dfcaa906ee7c309e5371024c"

    /** Slow on purpose. Not for the main thread. Capitals, spaces and lines in the code do not matter. */
    fun opens(typed: String): Boolean = TestMode.print(typed) == PRINT
}
