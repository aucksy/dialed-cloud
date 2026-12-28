package com.dialed.app.ui.shop

import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.material3.ripple
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.graphics.graphicsLayer
import com.dialed.app.ui.live.LocalStill
import com.dialed.app.ui.parts.clicks
import com.dialed.app.ui.parts.gives
import com.dialed.app.ui.parts.rememberTouch
import com.dialed.app.ui.parts.softEnds
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.launch
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.min
import com.dialed.app.Wish
import com.dialed.app.catalog.Face
import com.dialed.app.catalog.FaceCatalog
import com.dialed.app.model.WatchConnection
import com.dialed.app.shop.Counter
import com.dialed.app.shop.ALL
import com.dialed.app.shop.Payment
import com.dialed.app.ui.about.Terms
import com.dialed.app.ui.live.Lean
import com.dialed.app.ui.parts.BigButton
import com.dialed.app.ui.parts.Dial
import com.dialed.app.ui.parts.Icons
import com.dialed.app.ui.parts.LiveWatch
import com.dialed.app.ui.parts.RoundButton
import com.dialed.app.ui.parts.Tone
import com.dialed.app.ui.parts.lightOf
import com.dialed.app.ui.parts.room
import com.dialed.app.ui.stage.LocalWide
import com.dialed.app.ui.stage.Locks
import com.dialed.app.ui.stage.Wrist
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice

/**
 * The shop is one page: the watch they want, what it costs, and one button. A person who came to wear a face gets
 * that face on the watch as soon as it is paid; then this page never says so itself, the way to the watch does.
 * The law (California, section 17500.6): right before each purchase stands a line of its own that says it is a licence, with a way
 * to the terms. So no word here may say that the faces become theirs.
 */
@Composable
fun ShopScreen(
    wish: Wish, looks: Map<String, Map<String, String>>, wrist: Wrist, locks: Locks, payment: Payment, lean: Lean?,
    onBuy: (String) -> Unit, onAgain: () -> Unit, onClose: () -> Unit, onGift: (() -> Unit)? = null,
) {
    var reading by rememberSaveable { mutableStateOf(false) } // the terms lie over the shop
    BackHandler { if (reading) reading = false else onClose() }
    val face: Face = wish.face ?: wish.group?.paid?.first() ?: FaceCatalog.groups[0].paid.first()
    val look = looks[face.id].orEmpty()
    val light by lightOf(face, look)
    var picked by rememberSaveable(wish.group?.id) { mutableStateOf(wish.group?.id ?: ALL) }
    val done = payment as? Payment.Done
    val hand = rememberTouch()
    LaunchedEffect(payment is Payment.Failed) { if (payment is Payment.Failed) hand.no() }

    val watch: @Composable (Dp) -> Unit = { LiveWatch(face, look, Modifier.size(it), lean) }
    val page: @Composable (Modifier) -> Unit = { m ->
        Column(m.fillMaxWidth().padding(horizontal = 20.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            if (done != null) Thanks(done.product, onClose, Modifier.weight(1f)) else {
                val scroll = rememberScrollState()
                Column(
                    Modifier.weight(1f).clicks().softEnds(scroll).verticalScroll(scroll).padding(top = 14.dp, bottom = 12.dp),
                    Arrangement.spacedBy(10.dp, if (LocalWide.current) Alignment.CenterVertically else Alignment.Top), Alignment.CenterHorizontally,
                ) {
                    Text(
                        if (wish.face != null) "Wear ${wish.face.name}" else wish.group?.name ?: "Everything",
                        Modifier.semantics { heading() }, style = Voice.Head, color = Room.Ink, textAlign = TextAlign.Center,
                    )
                    Text("You pay one time. No subscription.", style = Voice.Say, color = Room.Soft)
                    Column(Modifier.widthIn(max = 460.dp).padding(top = 6.dp).selectableGroup(), Arrangement.spacedBy(10.dp)) {
                        wish.group?.let { g ->
                            Offer(g.name, "${g.paid.size} faces: " + g.paid.joinToString(", ") { it.name }.replaceLastComma(), locks.counter[g.id], picked == g.id) { if (picked != g.id) hand.step(); picked = g.id }
                        }
                        if (!locks.rights.everything)
                            Offer("Everything", allYouGet(locks.counter.worth), locks.counter[ALL], picked == ALL) { if (picked != ALL) hand.step(); picked = ALL }
                    }
                    News(wrist, locks.counter, payment, picked, onGift != null)
                    WhatYouGet(picked, Modifier.padding(top = 10.dp))
                }
                Pay(locks.counter, payment, picked, wrist.status.isUnsupported, onBuy, onAgain, onClose, { reading = true }, onGift)
            }
            Spacer(Modifier.height(16.dp))
        }
    }

    // Nothing behind this can be touched.
    BoxWithConstraints(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { } }.room(if (LocalWide.current) 0.5f else 0.26f) { light }.safeDrawingPadding()) {
        val h = maxHeight; val w = maxWidth
        if (w > h) Row(Modifier.fillMaxSize(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f), contentAlignment = Alignment.Center) { watch(min(w * 0.42f, h * 0.86f)) }
            page(Modifier.weight(1f).fillMaxHeight())
        } else Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
            Spacer(Modifier.height(if (h < 620.dp) 12.dp else 36.dp))
            watch(min(w * 0.70f, h * 0.34f))
            page(Modifier.weight(1f))
        }
        RoundButton(Icons.Close, "Close", onClose, Modifier.padding(start = 8.dp, top = 4.dp))
    }
    if (reading) Box(Modifier.fillMaxSize().pointerInput(Unit) { detectTapGestures { } }.background(Room.Black).safeDrawingPadding(), contentAlignment = Alignment.TopCenter) {
        Column(Modifier.widthIn(max = 560.dp).fillMaxSize().clicks().verticalScroll(rememberScrollState()).padding(bottom = 24.dp)) {
            Row(Modifier.padding(start = 8.dp, top = 4.dp, bottom = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                RoundButton(Icons.Back, "Back", { reading = false })
                Text("Terms", Modifier.padding(start = 8.dp).semantics { heading() }, style = Voice.Title, color = Room.Ink)
            }
            Terms()
        }
    }
}

@Composable
private fun Thanks(product: String, onClose: () -> Unit, modifier: Modifier) {
    val group = FaceCatalog.groups.firstOrNull { it.id == product }
    val scroll = rememberScrollState()
    Column(
        modifier.clicks().softEnds(scroll).verticalScroll(scroll).padding(vertical = 20.dp).semantics { liveRegion = LiveRegionMode.Polite },
        Arrangement.spacedBy(10.dp, if (LocalWide.current) Alignment.CenterVertically else Alignment.Top), Alignment.CenterHorizontally,
    ) {
        Text(if (group != null) "${group.name}: unlocked" else "Everything is unlocked", Modifier.semantics { heading() }, style = Voice.Head, color = Room.Ink, textAlign = TextAlign.Center)
        Text("Thank you. Choose a face and put it on your watch.", Modifier.widthIn(max = 340.dp), style = Voice.Say, color = Room.Soft)
        WhatYouGet(product, Modifier.padding(top = 14.dp), opens = true)
    }
    BigButton("Choose a face", onClose)
}

/**
 * Small pictures of the faces that come with [product]. The words beside it say the same, so nobody has to read these aloud.
 * With [opens] they have just been bought: they stand there locked, and the locks open one after the other.
 */
@Composable
private fun WhatYouGet(product: String, modifier: Modifier = Modifier, opens: Boolean = false) {
    val group = FaceCatalog.groups.firstOrNull { it.id == product }
    val (faces, side, gap) = if (group != null) Triple(group.paid, 72.dp, 12.dp) else Triple(FaceCatalog.faces, 36.dp, 7.dp)
    val hand = rememberTouch()
    val open = remember { Animatable(0f) } // how many are open
    if (opens && !LocalStill.current) LaunchedEffect(product) {
        launch { snapshotFlow { open.value.toInt() }.drop(1).collect { hand.tick() } }
        open.animateTo(faces.size.toFloat(), tween(if (group != null) 1_100 else 1_700, 450, FastOutSlowInEasing))
        hand.land()
    } else if (opens) LaunchedEffect(product) { open.snapTo(faces.size.toFloat()); hand.land() }
    FlowRow(modifier, Arrangement.spacedBy(gap, Alignment.CenterHorizontally), Arrangement.spacedBy(gap), maxItemsInEachRow = if (group != null) 4 else 8) {
        faces.forEachIndexed { i, f -> key(f.id) { Still(f, Modifier.size(side)) { if (opens) (open.value - i).coerceIn(0f, 1f) else 1f } } }
    }
}

/** [open] goes from 0 (locked) to 1. */
@Composable
private fun Still(face: Face, modifier: Modifier, open: () -> Float) {
    Box(modifier, contentAlignment = Alignment.Center) {
        Dial(face, Modifier.fillMaxSize().graphicsLayer { val t = open(); val k = 0.84f + 0.16f * t + 0.14f * t * (1f - t) * 4f; scaleX = k; scaleY = k; alpha = 0.26f + 0.74f * t })
        // The lock lifts and is gone.
        Icon(Icons.Lock, null, Modifier.fillMaxSize(0.40f).graphicsLayer { val t = open(); alpha = 1f - t; translationY = -size.height * 0.7f * t; scaleX = 1f + 0.3f * t; scaleY = 1f + 0.3f * t }, tint = Room.Gold)
    }
}

@Composable
private fun Offer(name: String, what: String, price: String?, on: Boolean, onPick: () -> Unit) {
    val glow by animateFloatAsState(if (on) 1f else 0f, tween(220), label = "offer")
    val shape = RoundedCornerShape(22.dp)
    val touch = remember { MutableInteractionSource() }
    Row(
        Modifier.gives(touch, 0.98f).fillMaxWidth().clip(shape).background(Room.Ink.copy(alpha = 0.06f + 0.07f * glow))
            .border(if (on) 2.dp else 1.dp, lerp(Room.Line, Room.Gold, glow), shape)
            .selectable(on, touch, ripple(color = Room.Ink), role = Role.RadioButton, onClick = onPick).padding(horizontal = 18.dp, vertical = 14.dp),
        Arrangement.spacedBy(14.dp), Alignment.CenterVertically,
    ) {
        Box(Modifier.size(22.dp).clip(CircleShape).background(Room.Gold.copy(alpha = glow)).border(1.5.dp, lerp(Room.Ink.copy(alpha = 0.5f), Room.Gold, glow), CircleShape), contentAlignment = Alignment.Center) {
            if (on) Icon(Icons.Check, null, Modifier.size(16.dp), tint = Room.OnGold)
        }
        Column(Modifier.weight(1f)) {
            Text(name, style = Voice.Button, color = Room.Ink)
            Text(what, style = Voice.Small, color = Room.Soft)
        }
        if (price != null) Text(price, style = Voice.Button, color = Room.Ink, maxLines = 1)
    }
}

/** The one line below the offers that matters now. A test version also says what Google said, so that a picture of the page tells the reason. */
@Composable
private fun News(wrist: Wrist, counter: Counter, payment: Payment, picked: String, gift: Boolean) {
    val old = wrist.status.connection == WatchConnection.UNSUPPORTED
    val (text, bad) = when {
        payment is Payment.Failed -> payment.text to true
        payment is Payment.Waits -> "Your payment is on its way. The faces unlock by themselves when it arrives." to false
        old -> "Your watch is older than Wear OS 6, so it cannot wear these faces." to true
        counter.state == Counter.State.CLOSED -> "The prices did not come. Check your connection and that you are signed in to the Play Store." to true
        counter.state == Counter.State.EMPTY && gift -> "Google Play has no prices yet." to false
        counter.state == Counter.State.EMPTY -> "These faces are not on sale yet. The free faces work now." to false
        counter.state == Counter.State.OPEN && counter[picked] == null -> "Google Play does not sell this one yet. A new thing can take some hours. Look again later." to true
        else -> "For watches with Wear OS 6 or newer." to false
    }
    val said = if (gift) (payment as? Payment.Failed)?.said ?: counter.said else null
    Text(text, Modifier.widthIn(max = 380.dp).padding(top = 2.dp).semantics { liveRegion = LiveRegionMode.Polite }, style = Voice.Small.copy(lineBreak = LineBreak.Heading), color = if (bad) Room.Warn else Room.Soft, textAlign = TextAlign.Center)
    if (said != null) Text("For the maker: $said", Modifier.widthIn(max = 380.dp), style = Voice.Small, color = Room.Soft, textAlign = TextAlign.Center)
}

/** The button that buys. A test version always has a second one that opens all faces for free, whatever Google Play says. */
@Composable
private fun Pay(counter: Counter, payment: Payment, picked: String, old: Boolean, onBuy: (String) -> Unit, onAgain: () -> Unit, onClose: () -> Unit, onTerms: () -> Unit, onGift: (() -> Unit)?) {
    val price = counter[picked]
    val gift = onGift.takeIf { !old && payment !is Payment.Waits }
    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (gift != null && price == null) BigButton("Unlock all for free", gift)
        when {
            payment is Payment.Waits || old -> BigButton("OK", onClose)
            payment is Payment.Going -> BigButton("One moment", {}, tone = Tone.QUIET, enabled = false)
            price != null -> { Licence(onTerms); BigButton("Buy for $price", { onBuy(picked) }) }
            counter.state == Counter.State.OPENING -> BigButton("Asking for the price", {}, tone = Tone.QUIET, enabled = false)
            gift != null -> BigButton("Ask for the price again", onAgain, tone = Tone.QUIET)
            counter.state == Counter.State.EMPTY -> BigButton("OK", onClose)
            else -> BigButton("Try again", onAgain)
        }
        if (gift != null && price != null) BigButton("Test version: all for free", gift, tone = Tone.QUIET)
    }
}

/** Right before each purchase, on its own and easy to see: what "buy" means here, and the way to the terms. */
@Composable
private fun Licence(onTerms: () -> Unit) {
    val hand = rememberTouch()
    val touch = remember { MutableInteractionSource() }
    Box(
        Modifier.clip(RoundedCornerShape(16.dp)).clickable(touch, ripple(color = Room.Ink), onClickLabel = "Read the terms", role = Role.Button) { hand.tick(); onTerms() }
            .heightIn(min = 48.dp).padding(horizontal = 14.dp, vertical = 6.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            buildAnnotatedString {
                append("You buy a licence to use these faces. ")
                withStyle(SpanStyle(color = Room.Gold, textDecoration = TextDecoration.Underline)) { append("Read\u00A0the\u00A0terms") } // stays on one line
            },
            style = Voice.Small.copy(lineBreak = LineBreak.Heading), color = Room.Ink, textAlign = TextAlign.Center,
        )
    }
}

/** What comes with everything, and how good a bargain it is. */
private fun allYouGet(worth: Int?) = "${FaceCatalog.faces.size} faces: all ${FaceCatalog.groups.size} groups, and each new group." + (worth?.let { " For about the price of $it." } ?: "")

/** "Abyss, GT, Tourbillon" to "Abyss, GT and Tourbillon" */
private fun String.replaceLastComma() = lastIndexOf(", ").let { if (it < 0) this else replaceRange(it, it + 2, " and ") }
