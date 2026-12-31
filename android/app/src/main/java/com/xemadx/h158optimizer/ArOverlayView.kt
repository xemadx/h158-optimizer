package com.xemadx.h158optimizer

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Shader
import android.view.View
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin

data class ArPin(
    val azimuth: Float,
    val pitch: Float,
    val score: Int,
    val nrRsrp: String,
    val nrSinr: String,
    val lteSinr: String,
    val band: String,
    val pci: String,
    val nrPci: String,
    val is5g: Boolean,
    val bwMhz: Double,
    val label: String
)

class ArOverlayView(context: Context) : View(context) {
    var azimuthDeg: Float = 0f
    var pitchDeg: Float = 0f
    var liveScore: Int = 0
    var liveIs5g: Boolean = false
    var liveNrRsrp: String = "--"
    var liveNrSinr: String = "--"
    var liveLteSinr: String = "--"
    var liveBw: Double = 0.0
    var livePci: String = "-"
    var liveNrPci: String = "-"
    var liveBars4: Int = 0
    var liveBars5: Int = 0
    var pins: List<ArPin> = emptyList()
    var towerBearingDeg: Float? = null
    var autoScanOn: Boolean = false

    private val pLine = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val pFill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val pText = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        textAlign = Paint.Align.CENTER
        isFakeBoldText = true
    }
    private val rect = RectF()
    private val path = Path()

    private fun angleDiff(target: Float, current: Float): Float {
        var d = ((target - current) % 360f + 540f) % 360f - 180f
        if (d < -180f) d += 360f
        return d
    }

    private fun scoreColor(score: Int): Int = when {
        score >= 78 -> Color.rgb(16, 185, 129)
        score >= 60 -> Color.rgb(56, 189, 248)
        score >= 42 -> Color.rgb(245, 158, 11)
        else -> Color.rgb(239, 68, 68)
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return
        val density = resources.displayMetrics.density
        val cx = w / 2f
        val cy = h / 2f
        // Horizontal and vertical camera FOV approximation (portrait smartphone)
        val hFov = 58f
        val vFov = 78f

        // Subtle atmospheric vignette so overlays pop on bright windows
        pFill.shader = LinearGradient(0f, 0f, 0f, h * 0.25f, Color.argb(170, 6, 11, 22), Color.TRANSPARENT, Shader.TileMode.CLAMP)
        canvas.drawRect(0f, 0f, w, h * 0.25f, pFill)
        pFill.shader = LinearGradient(0f, h * 0.72f, 0f, h, Color.TRANSPARENT, Color.argb(190, 6, 11, 22), Shader.TileMode.CLAMP)
        canvas.drawRect(0f, h * 0.72f, w, h, pFill)
        pFill.shader = null

        // 3D Horizon Curve & Compass Ticks
        val horizonY = cy + (pitchDeg / vFov) * h
        pLine.strokeWidth = 1.6f * density
        pLine.color = Color.argb(120, 56, 189, 248)
        canvas.drawLine(0f, horizonY, w, horizonY, pLine)

        val cardinals = mapOf(0 to "شمال N", 45 to "NE", 90 to "شرق E", 135 to "SE", 180 to "جنوب S", 225 to "SW", 270 to "غرب W", 315 to "NW")
        for (deg in 0 until 360 step 15) {
            val dAz = angleDiff(deg.toFloat(), azimuthDeg)
            if (abs(dAz) > hFov * 0.65f) continue
            val sx = cx + (dAz / (hFov / 2f)) * (w / 2f)
            val major = deg % 45 == 0
            pLine.color = if (major) Color.argb(210, 226, 232, 240) else Color.argb(95, 148, 163, 184)
            pLine.strokeWidth = (if (major) 2.2f else 1.2f) * density
            val tickH = (if (major) 12f else 6f) * density
            canvas.drawLine(sx, horizonY - tickH, sx, horizonY + tickH, pLine)
            if (major) {
                pText.textSize = 11.5f * density
                pText.color = if (deg == 0) Color.rgb(56, 189, 248) else Color.argb(220, 241, 245, 255)
                canvas.drawText(cardinals[deg] ?: "$deg°", sx, horizonY - 18f * density, pText)
            }
        }

        // Draw optional Tower Bearing AR Marker
        towerBearingDeg?.let { tb ->
            val dAz = angleDiff(tb, azimuthDeg)
            if (abs(dAz) <= hFov * 0.65f) {
                val tx = cx + (dAz / (hFov / 2f)) * (w / 2f)
                val ty = horizonY - 58f * density
                pFill.color = Color.argb(220, 14, 165, 233)
                canvas.drawCircle(tx, ty, 22f * density, pFill)
                pLine.color = Color.WHITE
                pLine.strokeWidth = 2f * density
                canvas.drawCircle(tx, ty, 22f * density, pLine)
                pText.textSize = 10f * density
                pText.color = Color.WHITE
                canvas.drawText("TOWER", tx, ty + 4f * density, pText)
                canvas.drawText("${tb.roundToInt()}°", tx, ty + 35f * density, pText)
            }
        }

        // Best Pin (Starlink target!)
        val bestPin = pins.maxByOrNull { it.score }

        // Draw 3D Pinned Signal Spheres in AR space
        for (pin in pins) {
            val dAz = angleDiff(pin.azimuth, azimuthDeg)
            val dPt = pin.pitch - pitchDeg
            if (abs(dAz) > hFov * 0.7f || abs(dPt) > vFov * 0.7f) continue

            val px = cx + (dAz / (hFov / 2f)) * (w / 2f)
            val py = cy + ((pitchDeg - pin.pitch) / (vFov / 2f)) * (h / 2f)
            val isBest = pin === bestPin
            val col = scoreColor(pin.score)
            val r = (if (isBest) 32f else 22f) * density

            // Outer glow ring
            pFill.color = Color.argb(if (isBest) 80 else 48, Color.red(col), Color.green(col), Color.blue(col))
            canvas.drawCircle(px, py, r * 1.45f, pFill)

            // Main sphere badge
            pFill.color = Color.argb(215, 9, 15, 29)
            canvas.drawCircle(px, py, r, pFill)
            pLine.color = col
            pLine.strokeWidth = (if (isBest) 3.5f else 2.2f) * density
            canvas.drawCircle(px, py, r, pLine)

            // Score text inside sphere
            pText.color = col
            pText.textSize = (if (isBest) 17f else 13f) * density
            canvas.drawText("${pin.score}", px, py + 5f * density, pText)

            // Sub-label under pin
            val sub = (if (pin.is5g) "5G " else "4G ") + (if (pin.nrSinr.isNotEmpty() && pin.nrSinr != "--") pin.nrSinr else pin.lteSinr)
            pText.color = Color.WHITE
            pText.textSize = 10.5f * density
            canvas.drawText(if (isBest) "★ بهترین • $sub" else sub, px, py + r + 15f * density, pText)
            if (pin.label.isNotEmpty()) {
                pText.color = Color.argb(200, 203, 213, 225)
                pText.textSize = 9.5f * density
                canvas.drawText(pin.label, px, py + r + 28f * density, pText)
            }
        }

        // Starlink-style Center Alignment Reticle
        val liveCol = scoreColor(liveScore)
        val retR = 38f * density
        pLine.color = Color.argb(185, Color.red(liveCol), Color.green(liveCol), Color.blue(liveCol))
        pLine.strokeWidth = 2.4f * density
        canvas.drawCircle(cx, cy, retR, pLine)
        // Crosshairs
        val gap = 12f * density
        canvas.drawLine(cx - retR - 10f * density, cy, cx - gap, cy, pLine)
        canvas.drawLine(cx + gap, cy, cx + retR + 10f * density, cy, pLine)
        canvas.drawLine(cx, cy - retR - 10f * density, cx, cy - gap, pLine)
        canvas.drawLine(cx, cy + gap, cx, cy + retR + 10f * density, pLine)

        // Live Score inside reticle
        pText.color = Color.WHITE
        pText.textSize = 11f * density
        canvas.drawText("${azimuthDeg.roundToInt()}°", cx, cy + retR + 22f * density, pText)

        // Starlink Directional Arrow pointing to #1 Best Pin (or Tower if no pins yet)
        val targetAz = bestPin?.azimuth ?: towerBearingDeg
        val targetPitch = bestPin?.pitch ?: 0f
        if (targetAz != null) {
            val dAz = angleDiff(targetAz, azimuthDeg)
            val dPt = targetPitch - pitchDeg
            val distDeg = kotlin.math.sqrt(dAz * dAz + dPt * dPt)
            if (distDeg <= 10f) {
                pFill.color = Color.argb(225, 16, 185, 129)
                rect.set(cx - 110f * density, cy - 102f * density, cx + 110f * density, cy - 68f * density)
                canvas.drawRoundRect(rect, 18f * density, 18f * density, pFill)
                pText.color = Color.WHITE
                pText.textSize = 13f * density
                canvas.drawText("✓ روی بهترین جهت هستی!", cx, cy - 80f * density, pText)
            } else {
                // Edge guiding arrow
                val rad = kotlin.math.atan2(-dPt.toDouble(), dAz.toDouble())
                val orbitR = 112f * density
                val ax = cx + (cos(rad) * orbitR).toFloat()
                val ay = cy + (sin(rad) * orbitR).toFloat()
                val tCol = bestPin?.let { scoreColor(it.score) } ?: Color.rgb(56, 189, 248)
                path.reset()
                path.moveTo(ax + (cos(rad) * 18f * density).toFloat(), ay + (sin(rad) * 18f * density).toFloat())
                path.lineTo(ax + (cos(rad + 2.4) * 14f * density).toFloat(), ay + (sin(rad + 2.4) * 14f * density).toFloat())
                path.lineTo(ax + (cos(rad - 2.4) * 14f * density).toFloat(), ay + (sin(rad - 2.4) * 14f * density).toFloat())
                path.close()
                pFill.color = tCol
                canvas.drawPath(path, pFill)

                val turnTxt = if (dAz > 0) "بچرخ به راست ${abs(dAz).roundToInt()}°" else "بچرخ به چپ ${abs(dAz).roundToInt()}°"
                pFill.color = Color.argb(200, 9, 15, 29)
                rect.set(cx - 105f * density, cy - 102f * density, cx + 105f * density, cy - 68f * density)
                canvas.drawRoundRect(rect, 18f * density, 18f * density, pFill)
                pLine.color = tCol
                pLine.strokeWidth = 1.6f * density
                canvas.drawRoundRect(rect, 18f * density, 18f * density, pLine)
                pText.color = Color.WHITE
                pText.textSize = 12.5f * density
                canvas.drawText(turnTxt, cx, cy - 80f * density, pText)
            }
        }

        // Top-Left 360° Mini-Radar Compass!
        val mr = 50f * density
        val mcx = 16f * density + mr
        val mcy = 96f * density + mr
        pFill.color = Color.argb(185, 8, 14, 28)
        canvas.drawCircle(mcx, mcy, mr, pFill)
        pLine.color = Color.argb(140, 56, 189, 248)
        pLine.strokeWidth = 1.4f * density
        canvas.drawCircle(mcx, mcy, mr, pLine)
        pLine.color = Color.argb(65, 148, 163, 184)
        canvas.drawCircle(mcx, mcy, mr * 0.55f, pLine)

        // Viewing cone rotated relative to North (up)
        pFill.color = Color.argb(65, 56, 189, 248)
        rect.set(mcx - mr, mcy - mr, mcx + mr, mcy + mr)
        canvas.drawArc(rect, azimuthDeg - 90f - hFov / 2f, hFov, true, pFill)

        // Plot pins on radar
        for (pin in pins) {
            val rad = ((pin.azimuth - 90f) * PI / 180.0)
            val dist = mr * (0.86f - (pin.score / 100f) * 0.30f)
            val rx = mcx + (cos(rad) * dist).toFloat()
            val ry = mcy + (sin(rad) * dist).toFloat()
            pFill.color = scoreColor(pin.score)
            canvas.drawCircle(rx, ry, (if (pin === bestPin) 6f else 4f) * density, pFill)
        }
        towerBearingDeg?.let { tb ->
            val rad = ((tb - 90f) * PI / 180.0)
            val rx = mcx + (cos(rad) * mr * 0.90f).toFloat()
            val ry = mcy + (sin(rad) * mr * 0.90f).toFloat()
            pFill.color = Color.rgb(56, 189, 248)
            canvas.drawCircle(rx, ry, 5f * density, pFill)
        }
        pText.color = Color.rgb(125, 211, 252)
        pText.textSize = 9.5f * density
        canvas.drawText("N", mcx, mcy - mr + 12f * density, pText)

        // Auto-scan indicator badge
        if (autoScanOn) {
            pFill.color = Color.argb(210, 16, 185, 129)
            rect.set(w - 138f * density, 98f * density, w - 14f * density, 126f * density)
            canvas.drawRoundRect(rect, 14f * density, 14f * density, pFill)
            pText.color = Color.WHITE
            pText.textSize = 10.5f * density
            canvas.drawText("● اسکن ۳۶۰° فعال", rect.centerX(), rect.centerY() + 4f * density, pText)
        }
    }
}
