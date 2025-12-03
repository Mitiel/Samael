package com.example.autorestarter

import android.accessibilityservice.AccessibilityService
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.util.Log
import android.view.accessibility.AccessibilityEvent
import androidx.core.content.ContextCompat

class GlobalActionService : AccessibilityService() {

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == ACTION_TRIGGER_REBOOT) {
                Log.d("GlobalActionService", "Received trigger, performing GLOBAL_ACTION_POWER_DIALOG")
                performGlobalAction(GLOBAL_ACTION_POWER_DIALOG)
            }
        }
    }

    override fun onServiceConnected() {
        super.onServiceConnected()
        Log.d("GlobalActionService", "Service Connected")
        val filter = IntentFilter(ACTION_TRIGGER_REBOOT)
        // For Android 13+, usually specific flags are needed, but for local broadcasts ContextCompat works best or explicit export flags in Manifest
        // Using ContextCompat.registerReceiver would be ideal if we were in an Activity, but here standard register is fine.
        // We will specify RECEIVER_EXPORTED or NOT_EXPORTED in the flag if on API 34, but let's stick to standard for now.
        // Actually, since the sender is our own app, we should validatethis.
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.TIRAMISU) {
             registerReceiver(receiver, filter, Context.RECEIVER_EXPORTED)
        } else {
             registerReceiver(receiver, filter)
        }

        // Notify Activity that we are connected (Optional, via prefs or broadcast)
        val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().putBoolean(PREF_ACCESSIBILITY_ENABLED, true).apply()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        // We don't need to listen to events, just perform actions
    }

    override fun onInterrupt() {
        Log.d("GlobalActionService", "Service Interrupted")
    }

    override fun onDestroy() {
        super.onDestroy()
        unregisterReceiver(receiver)
        val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().putBoolean(PREF_ACCESSIBILITY_ENABLED, false).apply()
    }

    companion object {
        const val ACTION_TRIGGER_REBOOT = "com.example.autorestarter.TRIGGER_REBOOT"
        const val PREFS_NAME = "AutoRestarterPrefs"
        const val PREF_ACCESSIBILITY_ENABLED = "accessibility_enabled"
    }
}
