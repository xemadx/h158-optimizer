package com.xemadx.h158optimizer

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.concurrent.thread
import kotlin.math.max
import kotlin.math.roundToInt

class OptimizerEngine(private val ctx: Context, private val client: H158ApiClient) {
    private val lock = Any()
    private val backupFile = File(ctx.filesDir, "backup_baseline.json")
    private val resultsFile = File(ctx.filesDir, "last_scan_results.json")

    @Volatile private var running = false
    @Volatile private var stopFlag = false
    private var progressPct = 0
    private var statusText = "آماده"
    private val logs = mutableListOf<String>()
    private var results = loadSavedResults()
    private var activeRank: Int? = null

    private fun log(msg: String) {
        val ts = SimpleDateFormat("HH:mm:ss", Locale.US).format(Date())
        synchronized(lock) {
            logs.add("[$ts] $msg")
            if (logs.size > 160) logs.removeAt(0)
        }
    }

    fun state(): JSONObject = synchronized(lock) {
        JSONObject()
            .put("running", running)
            .put("progress_pct", progressPct)
            .put("status_text", statusText)
            .put("logs", JSONArray(logs.takeLast(60)))
            .put("results", results)
            .put("active_rank", activeRank ?: JSONObject.NULL)
            .put("has_baseline", backupFile.exists())
    }

    fun stop() {
        stopFlag = true
        synchronized(lock) { statusText = "در حال توقف پس از ترکیب فعلی..." }
    }

    fun saveBaseline(): JSONObject {
        val nm = client.getNetMode()
        val cl = client.getCellLock()
        val data = JSONObject().put("net_mode", nm).put("celllock", cl)
        backupFile.writeText(data.toString(2), Charsets.UTF_8)
        return data
    }

    fun restoreBaseline(): JSONObject {
        if (!backupFile.exists()) throw RuntimeException("بکاپ اولیه پیدا نشد!")
        val base = JSONObject(backupFile.readText(Charsets.UTF_8))
        val nm = base.getJSONObject("net_mode")
        val modeKey = nm.optString("mode_key", "sa_nsa")
        val barr = nm.optJSONArray("lte_bands") ?: JSONArray()
        val bands = (0 until barr.length()).map { barr.getInt(it) }
        client.setNetMode(modeKey, bands)
        return JSONObject().put("ok", true)
    }

    fun applyRank(rank: Int): JSONObject {
        val match = synchronized(lock) {
            (0 until results.length()).map { results.getJSONObject(it) }.firstOrNull { it.optInt("rank") == rank }
        } ?: throw RuntimeException("رتبه #$rank پیدا نشد.")
        val barr = match.getJSONArray("bands")
        val bands = (0 until barr.length()).map { barr.getInt(it) }
        client.setNetMode(match.getString("mode_key"), bands)
        synchronized(lock) { activeRank = rank }
        return JSONObject().put("ok", true).put("applied", match.optString("label"))
    }

    fun start(scanType: String, samplesN: Int, pingHost: String) {
        synchronized(lock) {
            if (running) throw RuntimeException("اسکن در حال اجراست!")
            running = true
            stopFlag = false
            progressPct = 0
            logs.clear()
            results = JSONArray()
            activeRank = null
            statusText = "در حال آماده‌سازی..."
        }
        thread(isDaemon = true) { runScan(scanType, samplesN.coerceIn(2, 8), pingHost.ifEmpty { "1.1.1.1" }) }
    }

    private fun runScan(scanType: String, samplesN: Int, pingHost: String) {
        try {
            if (!backupFile.exists()) {
                saveBaseline()
                log("بکاپ اولیه ذخیره شد.")
            }
            val sup = client.getSupportedLteBands().toSet()
            val rawCands = when (scanType) {
                "5g_stability" -> listOf(
                    "nsa" to listOf(7), "nsa" to listOf(3, 7), "nsa" to listOf(1, 3, 7),
                    "nsa" to listOf(40), "nsa" to listOf(1, 3, 7, 40), "nsa" to listOf(3), "nsa" to listOf(1)
                )
                "quick" -> listOf(
                    "nsa" to listOf(7), "nsa" to listOf(3, 7), "nsa" to listOf(1, 3, 7),
                    "nsa" to listOf(40), "nsa" to listOf(1, 7), "sa_nsa" to listOf(1, 3, 7)
                )
                else -> listOf(
                    "nsa" to listOf(1), "nsa" to listOf(3), "nsa" to listOf(7), "nsa" to listOf(40),
                    "nsa" to listOf(3, 7), "nsa" to listOf(1, 7), "nsa" to listOf(1, 3, 7),
                    "nsa" to listOf(7, 40), "nsa" to listOf(1, 3, 7, 40), "sa_nsa" to listOf(1, 3, 7, 40),
                    "4g" to listOf(1, 3, 7)
                )
            }.mapNotNull { (m, bs) ->
                val f = bs.filter { it in sup }.sorted().distinct()
                if (f.isEmpty()) null else m to f
            }.distinct()

            log("شروع اسکن با ${rawCands.size} ترکیب و $samplesN نمونه...")
            val list = mutableListOf<JSONObject>()

            rawCands.forEachIndexed { idx, (modeKey, bands) ->
                if (stopFlag) return@forEachIndexed
                val label = "${H158ApiClient.MODE_LABELS[modeKey] ?: modeKey} | ${bands.joinToString("+") { "B$it" }}"
                synchronized(lock) {
                    statusText = "تست (${idx + 1}/${rawCands.size}): $label"
                    progressPct = ((idx.toDouble() / rawCands.size) * 95).roundToInt()
                }
                log(">>> تست $label ...")
                try { client.setNetMode(modeKey, bands) } catch (e: Exception) { log("  خطا: ${e.message}"); return@forEachIndexed }
                Thread.sleep(3200)

                var connOk = 0; var fgOk = 0; var bwSum = 0.0; var n = 0
                val lSinrs = mutableListOf<Double>(); val lRsrps = mutableListOf<Double>()
                val nSinrs = mutableListOf<Double>(); val nRsrps = mutableListOf<Double>()
                val lPcis = sortedSetOf<String>(); val nPcis = sortedSetOf<String>()

                for (s in 0 until samplesN) {
                    if (stopFlag) break
                    client.wakeRrcPing(pingHost)
                    Thread.sleep(2100)
                    val sn = try { client.getLiveSnapshot(forceFull = false) } catch (_: Exception) { continue }
                    n++
                    if (sn.optString("conn_status") == "901") connOk++
                    if (sn.optBoolean("is_5g_active")) fgOk++
                    bwSum += sn.optDouble("total_bw_mhz", 0.0)
                    sn.optString("pci").takeIf { it.isNotEmpty() }?.let { lPcis.add(it) }
                    val lte = sn.optJSONObject("lte") ?: JSONObject()
                    val nr = sn.optJSONObject("nr") ?: JSONObject()
                    nr.optString("pci").takeIf { it.isNotEmpty() }?.let { nPcis.add(it) }
                    if (!lte.isNull("rsrp_num")) lRsrps.add(lte.optDouble("rsrp_num"))
                    if (!lte.isNull("sinr_num")) lSinrs.add(lte.optDouble("sinr_num"))
                    if (!nr.isNull("rsrp_num")) nRsrps.add(nr.optDouble("rsrp_num"))
                    if (!nr.isNull("sinr_num")) nSinrs.add(nr.optDouble("sinr_num"))
                }

                var pAvg: Double? = null; var pJit: Double? = null; var pFail = 0
                if (connOk > 0 && !stopFlag) {
                    val pr = client.ping(pingHost, 2500, 9000L)
                    if (pr.optBoolean("ok")) {
                        if (!pr.isNull("avg_ms")) pAvg = pr.optDouble("avg_ms")
                        if (!pr.isNull("jitter_ms")) pJit = pr.optDouble("jitter_ms")
                        pFail = pr.optInt("fail", 0)
                    } else pFail = 3
                }

                val denom = max(1, n).toDouble()
                val fgPct = (fgOk / denom) * 100.0
                val cnPct = (connOk / denom) * 100.0
                val avgBw = ((bwSum / denom) * 10.0).roundToInt() / 10.0
                val alRsrp = lRsrps.avgOrNull(); val alSinr = lSinrs.avgOrNull()
                val anRsrp = nRsrps.avgOrNull(); val anSinr = nSinrs.avgOrNull()

                var sc = if (cnPct <= 0) 0.0 else {
                    (cnPct / 100.0) * 15.0 + (fgPct / 100.0) * 32.0 + H158ApiClient.clamp(avgBw / 140.0, 0.0, 1.0) * 12.0 +
                        (anRsrp?.let { H158ApiClient.clamp((it + 115) / 40, 0.0, 1.0) * 9.0 } ?: 0.0) +
                        (anSinr?.let { H158ApiClient.clamp((it + 10) / 35, 0.0, 1.0) * 12.0 } ?: 0.0) +
                        (alRsrp?.let { H158ApiClient.clamp((it + 115) / 40, 0.0, 1.0) * 4.0 } ?: 0.0) +
                        (alSinr?.let { H158ApiClient.clamp((it + 15) / 35, 0.0, 1.0) * 8.0 } ?: 0.0) +
                        (pAvg?.let { H158ApiClient.clamp((180.0 - it) / 150.0, 0.0, 1.0) * 8.0 } ?: 0.0) -
                        (pJit?.let { H158ApiClient.clamp(it / 120.0, 0.0, 1.0) * 8.0 } ?: 0.0) -
                        pFail * 4.0 - max(0, lPcis.size - 1) * 2.5 - max(0, nPcis.size - 1) * 3.0
                }
                sc = (H158ApiClient.clamp(sc, 0.0, 100.0) * 10.0).roundToInt() / 10.0

                val note = buildString {
                    append(if (fgPct == 100.0) "5G ثابت" else if (fgPct > 0) "5G ${fgPct.roundToInt()}%" else "فقط 4G")
                    if (nPcis.size > 1) append(" | پرش NR")
                }

                list.add(JSONObject()
                    .put("mode_key", modeKey)
                    .put("bands", JSONArray(bands))
                    .put("label", label)
                    .put("fiveg_ratio", "$fgOk/$n")
                    .put("avg_bw_mhz", avgBw)
                    .put("avg_nr_rsrp", anRsrp ?: JSONObject.NULL)
                    .put("avg_nr_sinr", anSinr ?: JSONObject.NULL)
                    .put("avg_lte_sinr", alSinr ?: JSONObject.NULL)
                    .put("ping_avg_ms", pAvg ?: JSONObject.NULL)
                    .put("ping_jitter_ms", pJit ?: JSONObject.NULL)
                    .put("lte_pcis", JSONArray(lPcis.toList()))
                    .put("nr_pcis", JSONArray(nPcis.toList()))
                    .put("stability_note", note)
                    .put("score", sc))
                log("  امتیاز=$sc | 5G=$fgOk/$n | BW=${avgBw}MHz | NR=$anRsrp/$anSinr | Ping=${pAvg}ms")
            }

            list.sortByDescending { it.optDouble("score", 0.0) }
            val arr = JSONArray()
            list.forEachIndexed { i, obj -> obj.put("rank", i + 1); arr.put(obj) }
            resultsFile.writeText(arr.toString(), Charsets.UTF_8)
            synchronized(lock) { results = arr }

            if (list.isNotEmpty()) {
                val top = list[0]
                val barr = top.getJSONArray("bands")
                client.setNetMode(top.getString("mode_key"), (0 until barr.length()).map { barr.getInt(it) })
                synchronized(lock) { activeRank = 1 }
                log("بهترین ترکیب (#1) اعمال شد: ${top.optString("label")}")
            }
            synchronized(lock) { progressPct = 100; statusText = if (stopFlag) "متوقف شد" else "اسکن کامل شد!" }
        } catch (e: Exception) {
            log("خطا: ${e.message}")
            synchronized(lock) { statusText = "خطا: ${e.message}" }
        } finally {
            synchronized(lock) { running = false }
        }
    }

    private fun loadSavedResults(): JSONArray = try {
        if (resultsFile.exists()) JSONArray(resultsFile.readText(Charsets.UTF_8)) else JSONArray()
    } catch (_: Exception) { JSONArray() }

    private fun List<Double>.avgOrNull(): Double? =
        if (isEmpty()) null else ((sum() / size) * 10.0).roundToInt() / 10.0
}
