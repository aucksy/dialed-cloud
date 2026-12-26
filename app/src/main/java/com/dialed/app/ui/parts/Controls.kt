package com.dialed.app.ui.parts

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.dialed.app.ui.theme.Room
import com.dialed.app.ui.theme.Voice

enum class Tone { FULL, QUIET, BARE }

/** The one big button. FULL is the way forward, QUIET is a second way, BARE is the way out. */
@Composable
fun BigButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, tone: Tone = Tone.FULL, icon: ImageVector? = null, enabled: Boolean = true, /** Small words under the others. */ under: String? = null) {
    val touch = remember { MutableInteractionSource() }
    val hand = rememberTouch()
    val ink = if (tone == Tone.FULL) Room.OnGold else Room.Ink
    Row(
        modifier.gives(touch)
            .widthIn(max = 460.dp).fillMaxWidth().heightIn(min = if (tone == Tone.BARE) 48.dp else 56.dp).clip(CircleShape)
            .then(when (tone) {
                Tone.FULL -> Modifier.background(Room.Gold)
                Tone.QUIET -> Modifier.background(Room.Fill).border(1.dp, Room.Line, CircleShape)
                Tone.BARE -> Modifier
            })
            .clickable(touch, ripple(color = ink), enabled = enabled, role = Role.Button) { if (tone != Tone.BARE) hand.press() else hand.tick(); onClick() }
            .padding(horizontal = 20.dp, vertical = if (under == null) 12.dp else 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icon != null) Icon(icon, null, Modifier.size(22.dp), tint = ink)
        if (under == null) Text(text, style = Voice.Button, color = ink, textAlign = TextAlign.Center)
        else Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(text, style = Voice.Button, color = ink, textAlign = TextAlign.Center)
            Text(under, style = Voice.Small, color = ink.copy(alpha = 0.86f), textAlign = TextAlign.Center)
        }
    }
}

/** A round button with a picture and a spoken name. */
@Composable
fun RoundButton(icon: ImageVector, name: String, onClick: () -> Unit, modifier: Modifier = Modifier, filled: Boolean = false, on: Boolean = false, large: Boolean = false) {
    val touch = remember { MutableInteractionSource() }
    val hand = rememberTouch()
    Box(
        modifier.gives(touch, 0.90f).size(if (large) 56.dp else 48.dp).clip(CircleShape)
            .background(when { on -> Room.Gold; filled -> Room.Fill; else -> Color.Transparent })
            .then(if (filled && !on) Modifier.border(1.dp, Room.Line, CircleShape) else Modifier)
            .clickable(touch, ripple(color = Room.Ink), role = Role.Button, onClickLabel = name) { hand.tick(); onClick() },
        contentAlignment = Alignment.Center,
    ) { Icon(icon, name, Modifier.size(24.dp), tint = if (on) Room.OnGold else Room.Ink) }
}

/** Small words that can be tapped, with room for a finger. */
@Composable
fun TextLink(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, icon: ImageVector? = null, color: Color = Room.Ink) {
    val touch = remember { MutableInteractionSource() }
    val hand = rememberTouch()
    Row(
        modifier.gives(touch).clip(CircleShape).clickable(touch, ripple(color = Room.Ink), role = Role.Button) { hand.tick(); onClick() }.defaultMinSize(minHeight = 48.dp).padding(horizontal = 14.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icon != null) Icon(icon, null, Modifier.size(20.dp), tint = color)
        Text(text, style = Voice.Label, color = color, maxLines = 1)
    }
}
