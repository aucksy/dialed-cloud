package com.dialed.app.shop

import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

/**
 * For the maker of the app: all faces open without paying, or the shop as a buyer sees it, before Google has the prices.
 * It opens with a code, once. Only the fingerprint of the code is in here, so nobody can read the code out of the app.
 * Google allows no hidden features: [HERE] must be false in each version that leaves internal testing (tools/rules.py checks it).
 */
data class TestMode(val on: Boolean = false, val free: Boolean = false, val examples: Boolean = false) {
    val opensAll: Boolean get() = on && free

    /** The prices to show: Google's own always win over the examples. */
    fun counter(real: Counter): Counter = if (on && examples && real.prices.isEmpty()) EXAMPLES else real
    fun practises(real: Counter): Boolean = counter(real) === EXAMPLES

    companion object {
        const val HERE = false
        private const val SALT = "dialed-test-1"
        private const val PRINT = "a14506f7d3399269a1d99c0e0483928892e47b3515ae200f25854f16de1c1ea0"

        val EXAMPLES = Counter(Counter.State.OPEN, GOODS.associateWith { if (it == ALL) "$9.99" else "$2.49" }, sums = GOODS.associateWith { if (it == ALL) 9_990_000L else 2_490_000L })

        /** Slow on purpose. Not for the main thread. Capitals, spaces and lines in the code do not matter. */
        fun opens(typed: String): Boolean = HERE && print(typed) == PRINT

        internal fun print(typed: String): String {
            val code = typed.lowercase().filter(Char::isLetterOrDigit).ifEmpty { return "" }
            val key = PBEKeySpec(code.toCharArray(), SALT.toByteArray(), 60_000, 256)
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(key).encoded.joinToString("") { "%02x".format(it) }
        }
    }
}
