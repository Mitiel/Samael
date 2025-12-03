package com.example.autorestarter

import android.accessibilityservice.AccessibilityServiceInfo
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.SharedPreferences
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.accessibility.AccessibilityManager
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.example.autorestarter.databinding.ActivityMainBinding

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var prefs: SharedPreferences

    private val timerReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == RestartTimerService.ACTION_UPDATE_TIMER) {
                val remainingTime = intent.getStringExtra(RestartTimerService.EXTRA_REMAINING_TIME)
                binding.tvStatus.text = getString(R.string.status_running, remainingTime)
                binding.btnStart.isEnabled = false
                binding.btnStop.isEnabled = true

                // Disable inputs while running
                binding.etHours.isEnabled = false
                binding.etMinutes.isEnabled = false
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        prefs = getSharedPreferences(GlobalActionService.PREFS_NAME, Context.MODE_PRIVATE)

        setupButtons()
        restoreState()
    }

    override fun onResume() {
        super.onResume()
        checkAccessibilityService()
        val filter = IntentFilter(RestartTimerService.ACTION_UPDATE_TIMER)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
             registerReceiver(timerReceiver, filter, Context.RECEIVER_EXPORTED)
        } else {
             registerReceiver(timerReceiver, filter)
        }
    }

    override fun onPause() {
        super.onPause()
        unregisterReceiver(timerReceiver)
    }

    private fun setupButtons() {
        binding.btnStart.setOnClickListener {
            if (!isAccessibilityServiceEnabled()) {
                Toast.makeText(this, R.string.accessibility_permission_desc, Toast.LENGTH_LONG).show()
                val intent = Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)
                startActivity(intent)
                return@setOnClickListener
            }

            val hoursStr = binding.etHours.text.toString()
            val minutesStr = binding.etMinutes.text.toString()

            val hours = hoursStr.toLongOrNull() ?: 0
            val minutes = minutesStr.toLongOrNull() ?: 0

            val totalMinutes = (hours * 60) + minutes

            if (totalMinutes <= 0) {
                Toast.makeText(this, R.string.error_invalid_input, Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }

            // Save preference
            prefs.edit().putLong("saved_minutes", totalMinutes).apply()
            prefs.edit().putBoolean("is_running", true).apply()

            startTimerService(totalMinutes)
        }

        binding.btnStop.setOnClickListener {
            stopTimerService()
            prefs.edit().putBoolean("is_running", false).apply()
            binding.tvStatus.text = getString(R.string.status_stopped)
            binding.btnStart.isEnabled = true
            binding.btnStop.isEnabled = false
            binding.etHours.isEnabled = true
            binding.etMinutes.isEnabled = true
        }
    }

    private fun startTimerService(minutes: Long) {
        val intent = Intent(this, RestartTimerService::class.java)
        intent.putExtra(RestartTimerService.EXTRA_MINUTES, minutes)
        ContextCompat.startForegroundService(this, intent)
    }

    private fun stopTimerService() {
        val intent = Intent(this, RestartTimerService::class.java)
        intent.action = RestartTimerService.ACTION_STOP
        startService(intent)
    }

    private fun restoreState() {
        val savedMinutes = prefs.getLong("saved_minutes", 30)
        val hours = savedMinutes / 60
        val minutes = savedMinutes % 60

        binding.etHours.setText(hours.toString())
        binding.etMinutes.setText(minutes.toString())

        val isRunning = prefs.getBoolean("is_running", false)
        if (isRunning) {
            binding.btnStart.isEnabled = false
            binding.btnStop.isEnabled = true
            binding.etHours.isEnabled = false
            binding.etMinutes.isEnabled = false
        } else {
             binding.btnStart.isEnabled = true
             binding.btnStop.isEnabled = false
        }
    }

    private fun checkAccessibilityService() {
        if (isAccessibilityServiceEnabled()) {
            binding.tvAccessibilityStatus.text = "Serviço de Acessibilidade: Ativo"
            binding.tvAccessibilityStatus.setTextColor(getColor(R.color.success_color))
        } else {
            binding.tvAccessibilityStatus.text = "Serviço de Acessibilidade: Desativado"
            binding.tvAccessibilityStatus.setTextColor(getColor(R.color.error_color))
        }
    }

    private fun isAccessibilityServiceEnabled(): Boolean {
        val am = getSystemService(Context.ACCESSIBILITY_SERVICE) as AccessibilityManager
        val enabledServices = am.getEnabledAccessibilityServiceList(AccessibilityServiceInfo.FEEDBACK_ALL_MASK)
        for (service in enabledServices) {
            if (service.id.contains(packageName)) {
                return true
            }
        }
        return false
    }
}
