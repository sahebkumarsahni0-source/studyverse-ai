package com.studyverseai

import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.provider.MediaStore
import android.speech.RecognizerIntent
import android.speech.tts.TextToSpeech
import android.util.Base64
import com.facebook.react.bridge.Arguments
import com.facebook.react.bridge.BaseActivityEventListener
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import java.io.ByteArrayOutputStream
import java.util.Locale

class StudyVerseDeviceModule(private val reactCtx: ReactApplicationContext) :
    ReactContextBaseJavaModule(reactCtx) {

    companion object {
        private const val PREFS_NAME = "studyverse_secure_prefs"
        private const val CHANNEL_ID = "studyverse_study_alerts"
        private const val CHANNEL_NAME = "STUDYVERSE AI Study Alerts"
        private const val REQ_CAMERA_DOUBT = 4101
        private const val REQ_GALLERY_DOUBT = 4102
        private const val REQ_VOICE_INPUT = 4103
        private const val MAX_IMAGE_DIM = 1024
    }

    private var pendingPhotoPromise: Promise? = null
    private var pendingVoicePromise: Promise? = null
    private var pendingVoiceLang: String = "en-IN"

    private var tts: TextToSpeech? = null
    private var ttsReady: Boolean = false
    private var queuedSpeechText: String? = null
    private var queuedSpeechLang: String = "hi-IN"

    private val activityListener = object : BaseActivityEventListener() {
        override fun onActivityResult(activity: Activity?, requestCode: Int, resultCode: Int, data: Intent?) {
            if (requestCode == REQ_VOICE_INPUT) {
                val vPromise = pendingVoicePromise ?: return
                pendingVoicePromise = null
                if (resultCode != Activity.RESULT_OK || data == null) {
                    vPromise.resolve(null)
                    return
                }
                try {
                    val matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                    val spoken = matches?.firstOrNull()?.trim()
                    if (spoken.isNullOrEmpty()) {
                        vPromise.resolve(null)
                        return
                    }
                    val res = Arguments.createMap().apply {
                        putString("text", spoken)
                        putString("lang", pendingVoiceLang)
                    }
                    vPromise.resolve(res)
                } catch (e: Exception) {
                    vPromise.resolve(null)
                }
                return
            }

            if (requestCode != REQ_CAMERA_DOUBT && requestCode != REQ_GALLERY_DOUBT) return
            val promise = pendingPhotoPromise ?: return
            pendingPhotoPromise = null

            if (resultCode != Activity.RESULT_OK || data == null) {
                promise.resolve(null)
                return
            }

            try {
                val bitmap: Bitmap? = when (requestCode) {
                    REQ_CAMERA_DOUBT -> {
                        @Suppress("DEPRECATION")
                        data.extras?.get("data") as? Bitmap
                    }
                    REQ_GALLERY_DOUBT -> {
                        val uri: Uri? = data.data
                        if (uri != null) decodeSampledBitmap(uri) else null
                    }
                    else -> null
                }

                if (bitmap == null) {
                    promise.resolve(null)
                    return
                }

                val scaled = scaleBitmapIfNeeded(bitmap)
                val out = ByteArrayOutputStream()
                scaled.compress(Bitmap.CompressFormat.JPEG, 78, out)
                val b64 = Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)

                val result = Arguments.createMap().apply {
                    putString("base64", b64)
                    putString("mimeType", "image/jpeg")
                    putInt("width", scaled.width)
                    putInt("height", scaled.height)
                }
                promise.resolve(result)
            } catch (e: Exception) {
                promise.resolve(null)
            }
        }
    }

    init {
        reactCtx.addActivityEventListener(activityListener)
    }

    override fun getName(): String = "StudyVerseDevice"

    override fun invalidate() {
        try {
            tts?.stop()
            tts?.shutdown()
        } catch (_: Exception) {
        }
        tts = null
        ttsReady = false
        super.invalidate()
    }

    private fun prefs() = reactCtx.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

    private fun resolveLocale(langTag: String): Locale {
        val clean = langTag.trim().ifEmpty { "hi-IN" }
        return try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                Locale.forLanguageTag(clean)
            } else {
                val parts = clean.split("-", "_")
                if (parts.size >= 2) Locale(parts[0], parts[1]) else Locale(parts[0], "IN")
            }
        } catch (_: Exception) {
            Locale("hi", "IN")
        }
    }

    private fun sanitizeForSpeech(raw: String): String {
        return raw
            .replace(Regex("[*_#`~>]"), " ")
            .replace(Regex("\\s+"), " ")
            .trim()
            .take(3500)
    }

    private fun performSpeak(text: String, langTag: String) {
        val engine = tts ?: return
        val clean = sanitizeForSpeech(text)
        if (clean.isEmpty()) return
        try {
            val targetLocale = resolveLocale(langTag)
            val res = engine.setLanguage(targetLocale)
            if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
                engine.setLanguage(Locale("en", "IN"))
            }
            engine.setSpeechRate(0.95f)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                engine.speak(clean, TextToSpeech.QUEUE_FLUSH, null, "sv_tts_${System.currentTimeMillis()}")
            } else {
                @Suppress("DEPRECATION")
                engine.speak(clean, TextToSpeech.QUEUE_FLUSH, null)
            }
        } catch (_: Exception) {
        }
    }

    private fun decodeSampledBitmap(uri: Uri): Bitmap? {
        val opts = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        reactCtx.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opts) }
        var inSample = 1
        while (opts.outWidth / inSample > MAX_IMAGE_DIM || opts.outHeight / inSample > MAX_IMAGE_DIM) {
            inSample *= 2
        }
        val loadOpts = BitmapFactory.Options().apply { inSampleSize = inSample }
        return reactCtx.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, loadOpts) }
    }

    private fun scaleBitmapIfNeeded(src: Bitmap): Bitmap {
        val maxSide = maxOf(src.width, src.height)
        if (maxSide <= MAX_IMAGE_DIM) return src
        val ratio = MAX_IMAGE_DIM.toFloat() / maxSide.toFloat()
        return Bitmap.createScaledBitmap(
            src,
            (src.width * ratio).toInt().coerceAtLeast(1),
            (src.height * ratio).toInt().coerceAtLeast(1),
            true
        )
    }

    @ReactMethod
    fun setItem(key: String, value: String, promise: Promise) {
        try {
            prefs().edit().putString(key, value).apply()
            promise.resolve(true)
        } catch (e: Exception) {
            promise.resolve(false)
        }
    }

    @ReactMethod
    fun getItem(key: String, promise: Promise) {
        try {
            val value = prefs().getString(key, null)
            promise.resolve(value)
        } catch (e: Exception) {
            promise.resolve(null)
        }
    }

    @ReactMethod
    fun removeItem(key: String, promise: Promise) {
        try {
            prefs().edit().remove(key).apply()
            promise.resolve(true)
        } catch (e: Exception) {
            promise.resolve(false)
        }
    }

    @ReactMethod
    fun startVoiceInput(langTag: String, prompt: String, promise: Promise) {
        val activity = currentActivity
        if (activity == null) {
            promise.resolve(null)
            return
        }
        pendingVoicePromise?.resolve(null)
        pendingVoicePromise = promise
        pendingVoiceLang = langTag.trim().ifEmpty { "en-IN" }
        try {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, pendingVoiceLang)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, pendingVoiceLang)
                putExtra(RecognizerIntent.EXTRA_PROMPT, prompt.ifEmpty { "Boliye — STUDYVERSE AI sun raha hai..." })
                putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            }
            activity.startActivityForResult(intent, REQ_VOICE_INPUT)
        } catch (e: Exception) {
            pendingVoicePromise = null
            promise.resolve(null)
        }
    }

    @ReactMethod
    fun speakText(text: String, langTag: String, promise: Promise) {
        try {
            val clean = sanitizeForSpeech(text)
            if (clean.isEmpty()) {
                promise.resolve(false)
                return
            }
            val targetLang = langTag.trim().ifEmpty { "hi-IN" }
            if (tts == null) {
                queuedSpeechText = clean
                queuedSpeechLang = targetLang
                tts = TextToSpeech(reactCtx) { status ->
                    if (status == TextToSpeech.SUCCESS) {
                        ttsReady = true
                        val qText = queuedSpeechText
                        val qLang = queuedSpeechLang
                        queuedSpeechText = null
                        if (!qText.isNullOrEmpty()) {
                            performSpeak(qText, qLang)
                        }
                    }
                }
                promise.resolve(true)
                return
            }
            if (!ttsReady) {
                queuedSpeechText = clean
                queuedSpeechLang = targetLang
                promise.resolve(true)
                return
            }
            performSpeak(clean, targetLang)
            promise.resolve(true)
        } catch (e: Exception) {
            promise.resolve(false)
        }
    }

    @ReactMethod
    fun stopSpeaking(promise: Promise) {
        try {
            queuedSpeechText = null
            tts?.stop()
            promise.resolve(true)
        } catch (e: Exception) {
            promise.resolve(false)
        }
    }

    @ReactMethod
    fun pickDoubtPhoto(source: String, promise: Promise) {
        val activity = currentActivity
        if (activity == null) {
            promise.resolve(null)
            return
        }
        pendingPhotoPromise?.resolve(null)
        pendingPhotoPromise = promise
        try {
            if (source == "camera") {
                val intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE)
                activity.startActivityForResult(intent, REQ_CAMERA_DOUBT)
            } else {
                val intent = Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI).apply {
                    type = "image/*"
                }
                activity.startActivityForResult(intent, REQ_GALLERY_DOUBT)
            }
        } catch (e: Exception) {
            pendingPhotoPromise = null
            promise.resolve(null)
        }
    }

    @ReactMethod
    fun showNotification(title: String, body: String, notifId: Int, promise: Promise) {
        try {
            val manager = reactCtx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val channel = NotificationChannel(
                    CHANNEL_ID,
                    CHANNEL_NAME,
                    NotificationManager.IMPORTANCE_HIGH
                ).apply {
                    description = "Daily study reminders, mock test alerts & VIP Live Class updates"
                    enableVibration(true)
                }
                manager.createNotificationChannel(channel)
            }

            val launchIntent = Intent(reactCtx, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            }
            val pendingFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            } else {
                PendingIntent.FLAG_UPDATE_CURRENT
            }
            val pendingIntent = PendingIntent.getActivity(reactCtx, notifId, launchIntent, pendingFlags)

            val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                Notification.Builder(reactCtx, CHANNEL_ID)
            } else {
                @Suppress("DEPRECATION")
                Notification.Builder(reactCtx)
                    .setPriority(Notification.PRIORITY_HIGH)
                    .setDefaults(Notification.DEFAULT_ALL)
            }

            val smallIcon = reactCtx.applicationInfo.icon
            val notification = builder
                .setSmallIcon(if (smallIcon != 0) smallIcon else android.R.drawable.ic_dialog_info)
                .setContentTitle(title)
                .setContentText(body)
                .setStyle(Notification.BigTextStyle().bigText(body))
                .setAutoCancel(true)
                .setContentIntent(pendingIntent)
                .build()

            manager.notify(notifId, notification)
            promise.resolve(true)
        } catch (e: Exception) {
            promise.resolve(false)
        }
    }
}
