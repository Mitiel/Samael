package com.example.autorestarter

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log
import androidx.core.content.ContextCompat

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            Log.d("BootReceiver", "Boot completed detected")
            val prefs = context.getSharedPreferences(GlobalActionService.PREFS_NAME, Context.MODE_PRIVATE)
            val isRunning = prefs.getBoolean("is_running", false)

            if (isRunning) {
                val savedMinutes = prefs.getLong("saved_minutes", 30)
                Log.d("BootReceiver", "Restarting service with $savedMinutes minutes")

                val serviceIntent = Intent(context, RestartTimerService::class.java)
                serviceIntent.putExtra(RestartTimerService.EXTRA_MINUTES, savedMinutes)
                ContextCompat.startForegroundService(context, serviceIntent)
            }
        }
    }
}
