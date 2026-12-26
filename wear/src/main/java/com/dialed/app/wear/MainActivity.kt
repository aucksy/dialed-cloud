package com.dialed.app.wear

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.provider.Settings
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.wear.compose.material3.OpenOnPhoneDialog
import androidx.wear.remote.interactions.RemoteActivityHelper
import com.dialed.app.wear.common.WearConstants
import com.dialed.app.wear.ui.Act
import com.dialed.app.wear.ui.OneScreen
import com.dialed.app.wear.ui.RoomTheme
import com.dialed.app.wear.ui.showOf
import com.dialed.app.wear.wfp.ReceiveState
import com.dialed.app.wear.wfp.TransferSession

class MainActivity : ComponentActivity() {
    private val viewModel: WearViewModel by viewModels()
    private var lookAtPhone by mutableStateOf(false)
    private var leaving = false
    private var mayAsk = false
    private var askedAt = 0L

    /**
     * One tap on "Set up Dialed" asks two things: may Dialed install faces, and may it switch the face. The second one
     * can be asked only once, ever, so it comes only after a tap that promises just that.
     */
    private val askPush = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        // Will Android ever ask again? Not after a second no, and not when the answer came back at once, without a
        // question. A question that was only swiped away can come again.
        val atOnce = SystemClock.elapsedRealtime() - askedAt < 400
        val again = !granted && (shouldShowRequestPermissionRationale(WearConstants.PERMISSION_PUSH) || !mayAsk && !atOnce)
        viewModel.onPushPermissionResult(granted, again)
        if (granted) askSetupActive.launch(WearConstants.PERMISSION_SET_ACTIVE)
    }
    private val askSetupActive = registerForActivityResult(ActivityResultContracts.RequestPermission()) { viewModel.finishSetup(it) }

    /** Comes back at once, without a question, when the answer is already known. */
    private val askActive = registerForActivityResult(ActivityResultContracts.RequestPermission()) { viewModel.wear(it) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // The app goes by fading out: behind it is the same face, but the real one.
        if (Build.VERSION.SDK_INT >= 34) overrideActivityTransition(OVERRIDE_TRANSITION_CLOSE, 0, android.R.anim.fade_out)

        // Opened by hand: do not show the end of an old transfer.
        if (!intent.getBooleanExtra(EXTRA_FROM_TRANSFER, false)) {
            val old = TransferSession.state.value
            if (old is ReceiveState.Success || old is ReceiveState.Failed) TransferSession.clear()
        }
        setContent {
            RoomTheme {
                val state by viewModel.uiState.collectAsStateWithLifecycle()
                OneScreen(showOf(state), ::act)
                OpenOnPhoneDialog(visible = lookAtPhone, onDismissRequest = { lookAtPhone = false }, curvedText = null)
            }
        }
    }

    override fun onResume() {
        super.onResume()
        viewModel.refresh()
    }

    override fun onStop() {
        super.onStop()
        if (!leaving) return
        // Not before: the last picture must stand while the app fades out. A new transfer is not ours to end.
        leaving = false
        viewModel.left()
        val state = TransferSession.state.value
        if (state is ReceiveState.Success || state is ReceiveState.Failed) TransferSession.clear()
    }

    private fun act(a: Act): Unit = when (a) {
        Act.SET_UP -> {
            viewModel.beginSetup()
            mayAsk = shouldShowRequestPermissionRationale(WearConstants.PERMISSION_PUSH)
            askedAt = SystemClock.elapsedRealtime()
            askPush.launch(WearConstants.PERMISSION_PUSH)
        }
        Act.WEAR -> askActive.launch(WearConstants.PERMISSION_SET_ACTIVE)
        Act.SETTINGS -> startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null)))
        Act.PHONE -> openPhone()
        Act.DISMISS -> viewModel.dismissReceive()
        Act.CLOSE -> finish()
        Act.LEAVE -> {
            leaving = true
            finishAndRemoveTask() // to the watch face
        }
    }

    /** Only the watch's own link to the phone may open an app there, so this goes through it. */
    private fun openPhone() {
        lookAtPhone = true
        val intent = Intent(Intent.ACTION_VIEW).addCategory(Intent.CATEGORY_BROWSABLE).setData(Uri.parse(WearConstants.PHONE_DEEP_LINK))
        runCatching {
            val sent = RemoteActivityHelper(this).startRemoteActivity(intent, null)
            sent.addListener({ runCatching { sent.get() }.onFailure { failed(it) } }, ContextCompat.getMainExecutor(this))
        }.onFailure { failed(it) }
    }

    private fun failed(e: Throwable) {
        Log.w("DialedWear", "could not open the phone app", e)
        lookAtPhone = false
    }

    companion object {
        const val EXTRA_FROM_TRANSFER = "dialed.from_transfer"
    }
}
