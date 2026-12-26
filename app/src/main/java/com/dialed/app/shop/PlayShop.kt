package com.dialed.app.shop

import android.app.Activity
import android.content.Context
import android.util.Log
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClient.BillingResponseCode
import com.android.billingclient.api.BillingClient.ProductType
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryProductDetailsResult
import com.android.billingclient.api.QueryPurchasesParams
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withTimeoutOrNull
import kotlin.coroutines.resume

/**
 * The shop: Google Play takes the money and remembers who bought what. The phone keeps a copy ([owned], [keep]), so
 * that a person without a connection keeps their faces. Google's answer always wins over the copy, so a refund is seen too.
 *
 * Everything here runs on [scope], the main thread; Google's own threads only hand over their answers.
 */
class PlayShop(
    private val context: Context,
    private val scope: CoroutineScope,
    private val owned: Flow<Set<String>>,
    private val keep: suspend (Set<String>) -> Unit,
) {
    private val _counter = MutableStateFlow(Counter())
    val counter: StateFlow<Counter> = _counter.asStateFlow()

    private val _payment = MutableStateFlow<Payment>(Payment.None)
    val payment: StateFlow<Payment> = _payment.asStateFlow()

    private var goods: Map<String, ProductDetails> = emptyMap()
    private var asked: String? = null
    private val door = Mutex()
    private val books = Mutex()

    /** Counts the purchases that came in by themselves. An answer that was asked for before that is too old to use. */
    private var arrivals = 0

    private var client = link()

    private fun link() = BillingClient.newBuilder(context.applicationContext)
        .setListener(PurchasesUpdatedListener { r, list -> scope.launch { arrived(r, list.orEmpty()) } })
        .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
        .enableAutoServiceReconnection()
        .build()

    /** Ask Google again: what is there, what does it cost, and what does this person own. True when Google answered. */
    suspend fun refresh(): Boolean {
        if (!_counter.value.full) _counter.value = _counter.value.copy(state = Counter.State.OPENING, said = null)
        open()?.let { _counter.value = _counter.value.shut(said = it); return false }
        readGoods()
        return readPurchases()
    }

    /** Shows Google's own payment sheet over [activity]. The end of it comes in [payment]. */
    fun buy(activity: Activity, product: String) {
        if (_payment.value is Payment.Going) return
        asked = product
        _payment.value = Payment.Going
        scope.launch {
            var r = sheet(activity, product)
            // The line to Google Play fell while the page was open. Take a new one and ask once more, before a person has to.
            if (r == null || r.responseCode in CUT) { words("payment, first try", r); renew(); readGoods(); r = sheet(activity, product) }
            if (r == null) fail(BillingResponseCode.ITEM_UNAVAILABLE, "$product: no details")
            else if (r.responseCode != BillingResponseCode.OK) arrived(r, emptyList())
        }
    }

    /** Null when Google has not told us about [product]. */
    private fun sheet(activity: Activity, product: String): BillingResult? {
        val it = goods[product] ?: return null
        val wish = BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(it)
        offerOf(it)?.offerToken?.takeIf(String::isNotEmpty)?.let(wish::setOfferToken)
        return client.launchBillingFlow(activity, BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(wish.build())).build())
    }

    /** The app is in front again. A payment sheet that ended without a word must not leave "One moment" there for ever. */
    fun back() = scope.launch {
        val was = _payment.value
        refresh()
        delay(1_500)
        if (was is Payment.Going && _payment.value === was) _payment.value = Payment.None
    }

    /** The person has read the news about the payment. */
    fun read() { _payment.value = Payment.None; asked = null }

    fun close() = client.endConnection()

    /** With "reconnect by itself" on, Google's client says "ready" also when its line is cut. So a try that failed takes a new client. */
    private suspend fun renew() = door.withLock { client.endConnection(); client = link() }

    /** Opens the line to Google Play. Null when it is open (or says so), otherwise what Google said. */
    private suspend fun open(): String? = door.withLock {
        var said: String? = null
        for (round in 1..3) {
            if (client.isReady) return@withLock null
            val r = withTimeoutOrNull(8_000) {
                suspendCancellableCoroutine<BillingResult> { c ->
                    client.startConnection(object : BillingClientStateListener {
                        override fun onBillingSetupFinished(r: BillingResult) { if (c.isActive) c.resume(r) }
                        override fun onBillingServiceDisconnected() = Unit // the client connects again by itself
                    })
                }
            }
            if (r?.responseCode == BillingResponseCode.OK) return@withLock null
            said = words("shop", r)
            client.endConnection()
            client = link()
            delay(400L * round)
        }
        said
    }

    private suspend fun readGoods() {
        val wanted = GOODS.map { QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(ProductType.INAPP).build() }
        var said: String? = null
        for (round in 1..3) {
            val answer = withTimeoutOrNull(10_000) {
                suspendCancellableCoroutine<Pair<BillingResult, QueryProductDetailsResult>> { c ->
                    client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(wanted).build()) { r, all -> if (c.isActive) c.resume(r to all) }
                }
            }
            if (answer != null && answer.first.responseCode == BillingResponseCode.OK) return fill(answer.second)
            said = words("prices", answer?.first)
            if (round == 3) break
            delay(500L * round)
            renew()
            open()?.let { _counter.value = _counter.value.shut(said = it); return }
        }
        _counter.value = _counter.value.shut(said = said)
    }

    /** Google answered. What it does not show has no price here, and the page of the shop says so. */
    private fun fill(all: QueryProductDetailsResult) {
        val found = all.productDetailsList
        val prices = found.mapNotNull { d -> offerOf(d)?.let { d.productId to it.formattedPrice } }.toMap()
        val gone = all.unfetchedProductList.associate { it.productId to it.statusCode }
        val said = (GOODS - prices.keys).takeIf { it.isNotEmpty() }?.joinToString(", ", "not for sale: ") { "$it ${gone[it] ?: "-"}" }
        said?.let { Log.w(TAG, it) }
        if (prices.isEmpty()) { _counter.value = _counter.value.shut(Counter.State.EMPTY, said); return }
        goods = found.associateBy { it.productId }
        _counter.value = Counter(Counter.State.OPEN, prices, said, found.mapNotNull { d -> offerOf(d)?.let { d.productId to it.priceAmountMicros } }.toMap())
    }

    /** Old prices are better than none: the payment sheet shows the true one before anybody pays. */
    private fun Counter.shut(state: Counter.State = Counter.State.CLOSED, said: String?) =
        if (prices.isEmpty()) Counter(state, said = said) else copy(state = Counter.State.OPEN, said = said)

    /** What Google said, in short: for the log, and for the page in a test version. */
    private fun words(what: String, r: BillingResult?): String =
        (if (r == null) "$what: no answer" else "$what: ${r.responseCode} ${r.debugMessage}".trim()).also { Log.w(TAG, it) }

    /** The cheapest way to buy it, so that a sale shows by itself. */
    private fun offerOf(d: ProductDetails): ProductDetails.OneTimePurchaseOfferDetails? =
        d.oneTimePurchaseOfferDetailsList?.minByOrNull { it.priceAmountMicros } ?: d.oneTimePurchaseOfferDetails

    private suspend fun readPurchases(): Boolean = books.withLock {
        repeat(3) {
            val before = arrivals
            val list = withTimeoutOrNull(15_000) {
                suspendCancellableCoroutine<List<Purchase>?> { c ->
                    client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(ProductType.INAPP).build()) { r, all ->
                        if (c.isActive) c.resume(all.takeIf { r.responseCode == BillingResponseCode.OK })
                    }
                }
            } ?: return@withLock false
            if (before == arrivals) {
                val books = Books.of(list)
                keep(books.owned)
                books.unconfirmed.forEach(::confirm)
                // A payment that waited, or that ended without a word, has come through while the page about it is open.
                if (_payment.value is Payment.Waits || _payment.value is Payment.Going) asked?.takeIf { it in books.owned }?.let { _payment.value = Payment.Done(it) }
                return@withLock true
            }
        }
        false
    }

    private suspend fun arrived(r: BillingResult, list: List<Purchase>) {
        when (r.responseCode) {
            BillingResponseCode.OK -> {
                arrivals++
                val books = Books.of(list)
                if (books.owned.isNotEmpty()) keep(owned.first() + books.owned)
                books.unconfirmed.forEach(::confirm)
                _payment.value = when {
                    books.owned.isNotEmpty() -> Payment.Done(asked?.takeIf { it in books.owned } ?: books.owned.first())
                    books.waiting.isNotEmpty() -> Payment.Waits
                    else -> Payment.None
                }
            }
            BillingResponseCode.USER_CANCELED -> read()
            BillingResponseCode.ITEM_ALREADY_OWNED -> {
                val it = asked
                readPurchases()
                if (it != null && it in owned.first()) _payment.value = Payment.Done(it) else _payment.value = Payment.Waits
            }
            else -> fail(r.responseCode, words("payment", r))
        }
    }

    private fun fail(code: Int, said: String) {
        _payment.value = Payment.Failed(
            when (code) {
                BillingResponseCode.NETWORK_ERROR, BillingResponseCode.SERVICE_UNAVAILABLE, BillingResponseCode.SERVICE_DISCONNECTED ->
                    "Google Play did not answer. Check your connection and try again."
                BillingResponseCode.BILLING_UNAVAILABLE ->
                    "Google Play cannot take a payment on this phone. Open the Play Store and check that you are signed in."
                BillingResponseCode.ITEM_UNAVAILABLE ->
                    "Google Play does not sell this one to you yet. A new thing can take some hours. Try again later."
                else -> "Google Play could not finish this. Nothing was paid. Try again."
            },
            said,
        )
    }

    /** Google gives the money back after three days when we do not say "received". A no is asked again at the next start. */
    private fun confirm(p: Purchase) =
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.purchaseToken).build()) { r ->
            if (r.responseCode != BillingResponseCode.OK) Log.w(TAG, "not confirmed: ${r.responseCode} ${r.debugMessage}")
        }

    private companion object {
        const val TAG = "DialedShop"
        val CUT = setOf(BillingResponseCode.SERVICE_DISCONNECTED, BillingResponseCode.SERVICE_UNAVAILABLE)
    }
}

/** Google's list of purchases, read. */
class Books(val owned: Set<String>, val waiting: Set<String>, val unconfirmed: List<Purchase>) {
    companion object {
        fun of(list: List<Purchase>): Books {
            val paid = list.filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }
            return Books(
                owned = paid.flatMap { it.products }.toSet(),
                waiting = list.filter { it.purchaseState == Purchase.PurchaseState.PENDING }.flatMap { it.products }.toSet(),
                unconfirmed = paid.filter { !it.isAcknowledged },
            )
        }
    }
}
