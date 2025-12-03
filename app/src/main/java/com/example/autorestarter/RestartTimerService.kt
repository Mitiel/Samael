package com.example.autorestarter

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.CountDownTimer
import android.os.IBinder
import android.util.Log
import androidx.core.app.NotificationCompat

class RestartTimerService : Service() {

    private var timer: CountDownTimer? = null
    private var notificationManager: NotificationManager? = null

    override fun onCreate() {
        super.onCreate()
        notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        createNotificationChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
            return START_NOT_STICKY
        }

        val totalMinutes = intent?.getLongExtra(EXTRA_MINUTES, 30) ?: 30
        val totalMillis = totalMinutes * 60 * 1000

        startForeground(NOTIFICATION_ID, createNotification("Iniciando contagem..."))

        timer?.cancel()
        timer = object : CountDownTimer(totalMillis, 1000) {
            override fun onTick(millisUntilFinished: Long) {
                val hours = millisUntilFinished / 1000 / 3600
                val minutes = (millisUntilFinished / 1000 % 3600) / 60
                val seconds = (millisUntilFinished / 1000) % 60

                val timeString = String.format("%02d:%02d:%02d", hours, minutes, seconds)

                // Update notification every minute or so to save battery/resources,
                // but for this request we can update frequently or just show "Running"
                // Updating every second might be too much for notification tray,
                // let's update every minute or if it's the last minute.
                if (seconds == 0L || millisUntilFinished < 60000) {
                    notificationManager?.notify(NOTIFICATION_ID, createNotification("Reinício em: $timeString"))
                }

                // Broadcast updates to UI
                val updateIntent = Intent(ACTION_UPDATE_TIMER)
                updateIntent.putExtra(EXTRA_REMAINING_TIME, timeString)
                sendBroadcast(updateIntent)
            }

            override fun onFinish() {
                // Trigger Reboot
                Log.d("RestartTimerService", "Timer finished. Sending reboot trigger.")
                sendBroadcast(Intent(GlobalActionService.ACTION_TRIGGER_REBOOT))
                stopSelf()
            }
        }.start()

        return START_STICKY
    }

    private fun createNotification(content: String): Notification {
        val intent = Intent(this, MainActivity::class.java)
        val pendingIntent = PendingIntent.getActivity(
            this, 0, intent,
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("Auto Restarter")
            .setContentText(content)
            .setSmallIcon(android.R.drawable.ic_menu_rotate) // Default system icon
            .setContentIntent(pendingIntent)
            .setOngoing(true)
            .setOnlyAlertOnce(true) // Don't vibrate/sound on every update
            .build()
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val serviceChannel = NotificationChannel(
                CHANNEL_ID,
                "Auto Restarter Service Channel",
                NotificationManager.IMPORTANCE_LOW // Low importance to avoid sound/popup on every update
            )
            notificationManager?.createNotificationChannel(serviceChannel)
        }
    }

    override fun onDestroy() {
        timer?.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? {
        return null
    }

    companion object {
        const val CHANNEL_ID = "AutoRestarterChannel"
        const val NOTIFICATION_ID = 1
        const val EXTRA_MINUTES = "extra_minutes"
        const val ACTION_STOP = "action_stop"
        const val ACTION_UPDATE_TIMER = "com.example.autorestarter.UPDATE_TIMER"
        const val EXTRA_REMAINING_TIME = "extra_remaining_time"
    }
}
