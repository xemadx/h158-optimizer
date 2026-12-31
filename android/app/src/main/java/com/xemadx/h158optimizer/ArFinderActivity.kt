package com.xemadx.h158optimizer

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.SurfaceTexture
import android.graphics.Typeface
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.hardware.camera2.CameraCaptureSession
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraDevice
import android.hardware.camera2.CameraManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.Surface
import android.view.TextureView
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.Executors
import kotlin.math.abs

class ArFinderActivity : AppCompatActivity(), SensorEventListener {
    private lateinit var textureView: TextureView
    private lateinit var overlay: ArOverlayView
    private lateinit var hudText: TextView
    private lateinit var btnAuto: Button
    private lateinit var btnKeepAlive: Button

    private var cameraDevice: CameraDevice? = null
    private var captureSession: CameraCaptureSession? = null
    private lateinit var sensorManager: SensorManager
    private var rotSensor: Sensor? = null
    private val rotMatrix = FloatArray(9)
    private val remapped = FloatArray(9)
    private val orient = FloatArray(3)
    private var smoothAz = 0f
    private var smoothPitch = 0f
    private var hasFirstSensor = false

    private val mainHandler = Handler(Looper.getMainLooper())
    private val ioExec = Executors.newSingleThreadExecutor()
    @Volatile private var alive = true
    @Volatile private var lastSnap: JSONObject? = null
    private var keepAliveOn = true
    private var autoScanOn = false
    private var lastAutoAz = -999f
    private var toneGen: ToneGenerator? = null
    private val pins = mutableListOf<ArPin>()

    private val prefs by lazy { getSharedPreferences("h158_ar", Context.MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        loadPins()

        val root = FrameLayout(this)
        root.setBackgroundColor(Color.parseColor("#060b16"))

        textureView = TextureView(this)
        root.addView(textureView, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))

        overlay = ArOverlayView(this)
        overlay.pins = pins.toList()
        val savedBearing = prefs.getFloat("tower_bearing", -1f)
        if (savedBearing >= 0f) overlay.towerBearingDeg = savedBearing
        root.addView(overlay, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))

        // Top HUD bar
        val topBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(12), dp(14), dp(12), dp(10))
            setBackgroundColor(Color.argb(175, 8, 14, 28))
        }
        val btnClose = makeBtn("✕ بستن", "#1f2a44") { finish() }
        topBar.addView(btnClose)
        hudText = TextView(this).apply {
            text = "در حال دریافت سیگنال زنده از مودم..."
            setTextColor(Color.WHITE)
            textSize = 12.5f
            gravity = Gravity.CENTER
            typeface = Typeface.DEFAULT_BOLD
            setPadding(dp(10), 0, dp(10), 0)
        }
        topBar.addView(hudText, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        val btnTower = makeBtn("🗼 جهت دکل", "#0284c7") { showTowerDialog() }
        topBar.addView(btnTower)
        root.addView(topBar, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.TOP))

        // Bottom Controls
        val bottom = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(10), dp(12), dp(18))
            setBackgroundColor(Color.argb(190, 8, 14, 28))
        }
        val row1 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        val btnPin = makeBtn("📍 ثبت این جهت (AR Pin)", "#059669") { pinCurrentDirection("") }
        row1.addView(btnPin, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.4f).apply { marginEnd = dp(6) })
        btnAuto = makeBtn("اسکن ۳۶۰°: خاموش", "#1f2a44") {
            autoScanOn = !autoScanOn
            overlay.autoScanOn = autoScanOn
            lastAutoAz = -999f
            btnAuto.text = if (autoScanOn) "اسکن ۳۶۰°: روشن" else "اسکن ۳۶۰°: خاموش"
            btnAuto.setBackgroundColor(Color.parseColor(if (autoScanOn) "#0284c7" else "#1f2a44"))
        }
        row1.addView(btnAuto, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        bottom.addView(row1)

        val row2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER; setPadding(0, dp(8), 0, 0) }
        btnKeepAlive = makeBtn("بیدار 5G: روشن", "#0d9488") {
            keepAliveOn = !keepAliveOn
            btnKeepAlive.text = if (keepAliveOn) "بیدار 5G: روشن" else "بیدار 5G: خاموش"
            btnKeepAlive.setBackgroundColor(Color.parseColor(if (keepAliveOn) "#0d9488" else "#1f2a44"))
        }
        row2.addView(btnKeepAlive, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply { marginEnd = dp(6) })
        val btnClear = makeBtn("پاک کردن پین‌ها", "#b91c1c") {
            pins.clear()
            overlay.pins = emptyList()
            savePins()
            overlay.invalidate()
            Toast.makeText(this, "پین‌های AR پاک شدند", Toast.LENGTH_SHORT).show()
        }
        row2.addView(btnClear, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        bottom.addView(row2)

        root.addView(bottom, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM))
        setContentView(root)

        sensorManager = getSystemService(Context.SENSOR_SERVICE) as SensorManager
        rotSensor = sensorManager.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR)
        try { toneGen = ToneGenerator(AudioManager.STREAM_MUSIC, 35) } catch (_: Exception) {}

        textureView.surfaceTextureListener = object : TextureView.SurfaceTextureListener {
            override fun onSurfaceTextureAvailable(surface: SurfaceTexture, width: Int, height: Int) { ensureCameraPermissionAndOpen() }
            override fun onSurfaceTextureSizeChanged(surface: SurfaceTexture, width: Int, height: Int) {}
            override fun onSurfaceTextureDestroyed(surface: SurfaceTexture): Boolean { closeCamera(); return true }
            override fun onSurfaceTextureUpdated(surface: SurfaceTexture) {}
        }

        startModemPolling()
    }

    private fun makeBtn(label: String, hex: String, onClick: () -> Unit): Button = Button(this).apply {
        text = label
        setTextColor(Color.WHITE)
        textSize = 12f
        isAllCaps = false
        setBackgroundColor(Color.parseColor(hex))
        setPadding(dp(10), dp(8), dp(10), dp(8))
        setOnClickListener { onClick() }
    }

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

    private fun showTowerDialog() {
        val inp = EditText(this).apply {
            hint = "زاویه قطب‌نما (0-360) مثلاً 145"
            setText(this@ArFinderActivity.overlay.towerBearingDeg?.toInt()?.toString() ?: "")
            setPadding(dp(16), dp(12), dp(16), dp(12))
        }
        AlertDialog.Builder(this)
            .setTitle("تنظیم جهت دکل (اختیاری)")
            .setMessage("اگر جهت جغرافیایی دکل (0=شمال، 90=شرق، 180=جنوب، 270=غرب) را از CellMapper یا روی نقشه می‌دانید، وارد کنید تا فلش AR مستقیم آن را نشان دهد:")
            .setView(inp)
            .setPositiveButton("ثبت") { _, _ ->
                val v = inp.text.toString().toFloatOrNull()
                if (v != null && v in 0f..360f) {
                    overlay.towerBearingDeg = v
                    prefs.edit().putFloat("tower_bearing", v).apply()
                    overlay.invalidate()
                }
            }
            .setNeutralButton("حذف جهت دکل") { _, _ ->
                overlay.towerBearingDeg = null
                prefs.edit().remove("tower_bearing").apply()
                overlay.invalidate()
            }
            .setNegativeButton("انصراف", null)
            .show()
    }

    private fun pinCurrentDirection(label: String) {
        val sn = lastSnap
        if (sn == null) {
            Toast.makeText(this, "هنوز سیگنال مودم دریافت نشده است.", Toast.LENGTH_SHORT).show()
            return
        }
        val lte = sn.optJSONObject("lte") ?: JSONObject()
        val nr = sn.optJSONObject("nr") ?: JSONObject()
        val sc = sn.optJSONObject("score")?.optInt("score") ?: 0
        val pin = ArPin(
            azimuth = smoothAz,
            pitch = smoothPitch,
            score = sc,
            nrRsrp = nr.optString("rsrp").ifEmpty { "--" },
            nrSinr = nr.optString("sinr").ifEmpty { "--" },
            lteSinr = lte.optString("sinr").ifEmpty { "--" },
            band = sn.optString("band_info").ifEmpty { "LTE" },
            pci = sn.optString("pci").ifEmpty { "-" },
            nrPci = nr.optString("pci").ifEmpty { "-" },
            is5g = sn.optBoolean("is_5g_active", false),
            bwMhz = sn.optDouble("total_bw_mhz", 0.0),
            label = label.ifEmpty { "PCI ${sn.optString("pci")}/${nr.optString("pci")}" }
        )
        // Replace existing pin within 18 degrees if new one is fresher
        pins.removeAll {
            val d = ((it.azimuth - pin.azimuth) % 360f + 540f) % 360f - 180f
            abs(d) < 16f && abs(it.pitch - pin.pitch) < 22f
        }
        pins.add(pin)
        if (pins.size > 24) pins.removeAt(0)
        overlay.pins = pins.toList()
        savePins()
        overlay.invalidate()
        try { toneGen?.startTone(if (sc >= 65) ToneGenerator.TONE_PROP_ACK else ToneGenerator.TONE_PROP_BEEP, 90) } catch (_: Exception) {}
        if (label.isEmpty()) Toast.makeText(this, "ثبت شد: ${smoothAz.toInt()}° | امتیاز $sc", Toast.LENGTH_SHORT).show()
    }

    private fun startModemPolling() {
        ioExec.execute {
            var tick = 0
            while (alive) {
                val c = SharedSession.client
                if (c != null && c.loggedIn) {
                    try {
                        if (keepAliveOn && tick % 2 == 0) c.wakeRrcPing("1.1.1.1")
                        val sn = c.getLiveSnapshot(forceFull = (tick % 5 == 0))
                        lastSnap = sn
                        val sc = sn.optJSONObject("score")?.optInt("score") ?: 0
                        val nr = sn.optJSONObject("nr") ?: JSONObject()
                        val lte = sn.optJSONObject("lte") ?: JSONObject()
                        val is5g = sn.optBoolean("is_5g_active", false)
                        val bw = sn.optDouble("total_bw_mhz", 0.0)
                        mainHandler.post {
                            overlay.liveScore = sc
                            overlay.liveIs5g = is5g
                            overlay.liveNrRsrp = nr.optString("rsrp").ifEmpty { "--" }
                            overlay.liveNrSinr = nr.optString("sinr").ifEmpty { "--" }
                            overlay.liveLteSinr = lte.optString("sinr").ifEmpty { "--" }
                            overlay.liveBw = bw
                            overlay.livePci = sn.optString("pci").ifEmpty { "-" }
                            overlay.liveNrPci = nr.optString("pci").ifEmpty { "-" }
                            overlay.liveBars4 = sn.optInt("signal_icon", 0)
                            overlay.liveBars5 = sn.optInt("signal_icon_nr", 0)
                            hudText.text = (if (is5g) "5G " else "4G ") +
                                "${bw.toInt()}MHz | امتیاز $sc\nNR: ${overlay.liveNrRsrp} / ${overlay.liveNrSinr} | 4G: ${overlay.liveLteSinr}"
                            overlay.invalidate()

                            if (autoScanOn) {
                                val d = if (lastAutoAz < 0f) 999f else abs(((smoothAz - lastAutoAz) % 360f + 540f) % 360f - 180f)
                                if (d >= 26f) {
                                    lastAutoAz = smoothAz
                                    pinCurrentDirection("${smoothAz.toInt()}°")
                                }
                            }
                        }
                    } catch (_: Exception) {
                        mainHandler.post { hudText.text = "ارتباط موقتاً قطع شد..." }
                    }
                } else {
                    mainHandler.post { hudText.text = "ابتدا در صفحه اصلی وارد مودم شوید" }
                }
                tick++
                try { Thread.sleep(1800) } catch (_: InterruptedException) { break }
            }
        }
    }

    private fun ensureCameraPermissionAndOpen() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 101)
            return
        }
        openBackCamera()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 101 && grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
            if (textureView.isAvailable) openBackCamera()
        } else {
            Toast.makeText(this, "بدون دسترسی دوربین، فقط قطب‌نما و رادار AR فعال می‌ماند.", Toast.LENGTH_LONG).show()
        }
    }

    @SuppressLint("MissingPermission")
    private fun openBackCamera() {
        try {
            val mgr = getSystemService(Context.CAMERA_SERVICE) as CameraManager
            val camId = mgr.cameraIdList.firstOrNull {
                mgr.getCameraCharacteristics(it).get(CameraCharacteristics.LENS_FACING) == CameraCharacteristics.LENS_FACING_BACK
            } ?: return
            mgr.openCamera(camId, object : CameraDevice.StateCallback() {
                override fun onOpened(cam: CameraDevice) {
                    cameraDevice = cam
                    val st = textureView.surfaceTexture ?: return
                    val surf = Surface(st)
                    try {
                        val req = cam.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW).apply { addTarget(surf) }
                        @Suppress("DEPRECATION")
                        cam.createCaptureSession(listOf(surf), object : CameraCaptureSession.StateCallback() {
                            override fun onConfigured(session: CameraCaptureSession) {
                                captureSession = session
                                try { session.setRepeatingRequest(req.build(), null, mainHandler) } catch (_: Exception) {}
                            }
                            override fun onConfigureFailed(session: CameraCaptureSession) {}
                        }, mainHandler)
                    } catch (_: Exception) {}
                }
                override fun onDisconnected(cam: CameraDevice) { cam.close(); cameraDevice = null }
                override fun onError(cam: CameraDevice, error: Int) { cam.close(); cameraDevice = null }
            }, mainHandler)
        } catch (_: Exception) {}
    }

    private fun closeCamera() {
        try { captureSession?.close() } catch (_: Exception) {}
        captureSession = null
        try { cameraDevice?.close() } catch (_: Exception) {}
        cameraDevice = null
    }

    override fun onResume() {
        super.onResume()
        rotSensor?.let { sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
        if (textureView.isAvailable && cameraDevice == null) ensureCameraPermissionAndOpen()
    }

    override fun onPause() {
        sensorManager.unregisterListener(this)
        closeCamera()
        super.onPause()
    }

    override fun onDestroy() {
        alive = false
        ioExec.shutdownNow()
        closeCamera()
        try { toneGen?.release() } catch (_: Exception) {}
        super.onDestroy()
    }

    override fun onSensorChanged(event: SensorEvent) {
        if (event.sensor.type == Sensor.TYPE_ROTATION_VECTOR) {
            SensorManager.getRotationMatrixFromVector(rotMatrix, event.values)
            // Remap for portrait camera pointing forward at horizon
            SensorManager.remapCoordinateSystem(rotMatrix, SensorManager.AXIS_X, SensorManager.AXIS_Z, remapped)
            SensorManager.getOrientation(remapped, orient)
            val rawAz = ((Math.toDegrees(orient[0].toDouble()).toFloat() + 360f) % 360f)
            val rawPitch = Math.toDegrees(orient[1].toDouble()).toFloat()
            if (!hasFirstSensor) {
                smoothAz = rawAz
                smoothPitch = rawPitch
                hasFirstSensor = true
            } else {
                val dAz = ((rawAz - smoothAz) % 360f + 540f) % 360f - 180f
                smoothAz = (smoothAz + dAz * 0.22f + 360f) % 360f
                smoothPitch += (rawPitch - smoothPitch) * 0.22f
            }
            overlay.azimuthDeg = smoothAz
            overlay.pitchDeg = smoothPitch
            overlay.invalidate()
        }
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}

    private fun savePins() {
        val arr = JSONArray()
        for (p in pins) {
            arr.put(JSONObject()
                .put("az", p.azimuth).put("pt", p.pitch).put("sc", p.score)
                .put("nrRsrp", p.nrRsrp).put("nrSinr", p.nrSinr).put("lteSinr", p.lteSinr)
                .put("band", p.band).put("pci", p.pci).put("nrPci", p.nrPci)
                .put("is5g", p.is5g).put("bw", p.bwMhz).put("lbl", p.label))
        }
        prefs.edit().putString("pins", arr.toString()).apply()
    }

    private fun loadPins() {
        pins.clear()
        val raw = prefs.getString("pins", "[]") ?: "[]"
        try {
            val arr = JSONArray(raw)
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                pins.add(ArPin(
                    o.optDouble("az").toFloat(), o.optDouble("pt").toFloat(), o.optInt("sc"),
                    o.optString("nrRsrp", "--"), o.optString("nrSinr", "--"), o.optString("lteSinr", "--"),
                    o.optString("band", "LTE"), o.optString("pci", "-"), o.optString("nrPci", "-"),
                    o.optBoolean("is5g", false), o.optDouble("bw", 0.0), o.optString("lbl", "")
                ))
            }
        } catch (_: Exception) {}
    }
}
