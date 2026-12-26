@file:OptIn(ExperimentalSharedTransitionApi::class)

package com.dialed.app.ui.parts

import androidx.compose.animation.AnimatedVisibilityScope
import androidx.compose.animation.ExperimentalSharedTransitionApi
import androidx.compose.animation.SharedTransitionScope
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.Modifier
import com.dialed.app.catalog.Face

/** Lets the same watch fly from one screen to the next. Null where there is no such journey (tests, calm phones). */
class Flight(val shared: SharedTransitionScope, val scope: AnimatedVisibilityScope)

val LocalFlight = compositionLocalOf<Flight?> { null }

@Composable
fun Modifier.flies(face: Face, on: Boolean = true): Modifier {
    val f = LocalFlight.current
    if (f == null || !on) return this
    return with(f.shared) { this@flies.sharedElement(rememberSharedContentState("watch-${face.id}"), f.scope) }
}
