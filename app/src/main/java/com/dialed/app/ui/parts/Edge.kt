package com.dialed.app.ui.parts

import androidx.compose.foundation.ScrollState
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/**
 * Words that scroll go away softly: no line is ever cut hard. This stands before `verticalScroll`. An edge is soft only when
 * there is more behind it, so a page that fits is as sharp as before.
 */
fun Modifier.softEnds(scroll: ScrollState, over: Dp = 30.dp): Modifier =
    graphicsLayer { compositingStrategy = if (scroll.maxValue in 1 until Int.MAX_VALUE) CompositingStrategy.Offscreen else CompositingStrategy.Auto }.drawWithContent {
        drawContent()
        if (scroll.maxValue == 0 || scroll.maxValue == Int.MAX_VALUE) return@drawWithContent
        val far = minOf(over.toPx(), size.height / 3)
        val above = minOf(scroll.value.toFloat(), far); val below = minOf((scroll.maxValue - scroll.value).toFloat(), far)
        if (above > 0f) drawRect(Brush.verticalGradient(listOf(Color.Transparent, Color.Black), 0f, above), Offset.Zero, Size(size.width, above), blendMode = BlendMode.DstIn)
        if (below > 0f) drawRect(Brush.verticalGradient(listOf(Color.Black, Color.Transparent), size.height - below, size.height), Offset(0f, size.height - below), Size(size.width, below), blendMode = BlendMode.DstIn)
    }

/** A row of things that goes on to the left and to the right: it gets dark softly at both sides. */
fun Modifier.softSides(over: Dp): Modifier = graphicsLayer { compositingStrategy = CompositingStrategy.Offscreen }.drawWithContent {
    drawContent()
    val far = over.toPx()
    drawRect(Brush.horizontalGradient(listOf(Color.Transparent, Color.Black), 0f, far), Offset.Zero, Size(far, size.height), blendMode = BlendMode.DstIn)
    drawRect(Brush.horizontalGradient(listOf(Color.Black, Color.Transparent), size.width - far, size.width), Offset(size.width - far, 0f), Size(far, size.height), blendMode = BlendMode.DstIn)
}
