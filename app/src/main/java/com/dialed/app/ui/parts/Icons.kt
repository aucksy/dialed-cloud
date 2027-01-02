package com.dialed.app.ui.parts

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.addPathNodes
import androidx.compose.ui.unit.dp

/** One small set of icons, all drawn with the same round line. */
object Icons {
    val Back = lines("back", "M14.5 5.5L8 12l6.5 6.5")
    val Check = lines("check", "M5.5 12.5l4.3 4.3L18.7 7.6")
    val Close = lines("close", "M6.5 6.5l11 11M17.5 6.5l-11 11")
    val Moon = lines("moon", "M19 14.2A7.6 7.6 0 0 1 9.8 5a7.6 7.6 0 1 0 9.2 9.2z")
    val Watch = lines("watch", "M12 6.6a5.4 5.4 0 1 0 0 10.8a5.4 5.4 0 1 0 0-10.8M9.2 7.2L9.8 3.4h4.4l.6 3.8M9.2 16.8l.6 3.8h4.4l.6-3.8M12 9.7V12l1.6 1.1")
    val Looks = lines("looks", "M5 8h7.2M17.4 8H19M5 16h1.6M11.8 16H19M14.8 5.4a2.6 2.6 0 1 0 0 5.2a2.6 2.6 0 1 0 0-5.2M9.2 13.4a2.6 2.6 0 1 0 0 5.2a2.6 2.6 0 1 0 0-5.2")
    /** Only some of them: three lines, each shorter than the one above. */
    val Filter = lines("filter", "M5 7.4h14M8 12h8M10.7 16.6h2.6")
    val Lock = lines("lock", "M7.6 10.6h8.8a1.6 1.6 0 0 1 1.6 1.6v5.4a1.6 1.6 0 0 1-1.6 1.6H7.6A1.6 1.6 0 0 1 6 17.6v-5.4a1.6 1.6 0 0 1 1.6-1.6M8.6 10.6V8.2a3.4 3.4 0 0 1 6.8 0v2.4")
    private const val HEART = "M12 19.6C7.2 15.9 4.2 13.1 4.2 9.6A4.2 4.2 0 0 1 8.4 5.3C10 5.3 11.3 6.1 12 7.4C12.7 6.1 14 5.3 15.6 5.3A4.2 4.2 0 0 1 19.8 9.6C19.8 13.1 16.8 15.9 12 19.6z"
    val Heart = lines("heart", HEART)
    val HeartFull = lines("heart full", HEART, full = true)
    val More = lines("more", "M12 5.6v.01M12 12v.01M12 18.4v.01", 2.6f)

    /** The wall of all watches: one in the middle and six round it. */
    val Wall = lines("wall", "M12 9.7a2.3 2.3 0 1 0 0 4.6a2.3 2.3 0 1 0 0-4.6M5.4 9.9a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2M18.6 9.9a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2" +
        "M8.7 4.2a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2M15.3 4.2a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2M8.7 15.6a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2M15.3 15.6a2.1 2.1 0 1 0 0 4.2a2.1 2.1 0 1 0 0-4.2", 1.4f)
    /** The collections: two rows, each with one watch in the middle. */
    val Groups = lines("groups", "M12 4.4a3.1 3.1 0 1 0 0 6.2a3.1 3.1 0 1 0 0-6.2M12 13.4a3.1 3.1 0 1 0 0 6.2a3.1 3.1 0 1 0 0-6.2M5.2 5.6a1.9 1.9 0 0 1 0 3.8M18.8 5.6a1.9 1.9 0 0 0 0 3.8M5.2 14.6a1.9 1.9 0 0 1 0 3.8M18.8 14.6a1.9 1.9 0 0 0 0 3.8", 1.5f)
    val Dice = lines("dice", "M7.4 4.6h9.2a2.8 2.8 0 0 1 2.8 2.8v9.2a2.8 2.8 0 0 1-2.8 2.8H7.4a2.8 2.8 0 0 1-2.8-2.8V7.4a2.8 2.8 0 0 1 2.8-2.8M8.8 8.8v.01M15.2 8.8v.01M12 12v.01M8.8 15.2v.01M15.2 15.2v.01", 1.8f)

    private fun lines(name: String, path: String, width: Float = 1.7f, full: Boolean = false): ImageVector =
        ImageVector.Builder(name, 24.dp, 24.dp, 24f, 24f).addPath(
            pathData = addPathNodes(path), fill = if (full) SolidColor(Color.White) else null, stroke = SolidColor(Color.White), strokeLineWidth = width,
            strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round,
        ).build()
}
