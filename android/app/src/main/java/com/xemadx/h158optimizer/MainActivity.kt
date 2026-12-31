package com.xemadx.h158optimizer

import android.annotation.SuppressLint
import android.content.Intent
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.net.URLDecoder
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {
    private lateinit var webView: WebView
    private val executor = Executors.newCachedThreadPool()

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        webView = WebView(this)
        setContentView(webView)

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            cacheMode = WebSettings.LOAD_DEFAULT
            allowFileAccess = false
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        }

        webView.addJavascriptInterface(AndroidBridge(), "AndroidBridge")
        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
                val path = request.url.path ?: return null
                if (path == "/fonts/Vazirmatn.woff2") {
                    return try {
                        val s = assets.open("Vazirmatn.woff2")
                        WebResourceResponse("font/woff2", null, s)
                    } catch (_: Exception) { null }
                }
                return null
            }
        }
        webView.loadUrl("file:///android_asset/index.html")
    }

    override fun onDestroy() {
        executor.shutdownNow()
        super.onDestroy()
    }

    inner class AndroidBridge {
        @JavascriptInterface
        fun call(reqId: String, method: String, fullPath: String, bodyJson: String) {
            executor.execute {
                val (status, respJson) = handleApi(method, fullPath, bodyJson)
                val safeJson = JSONObject.quote(respJson)
                runOnUiThread {
                    webView.evaluateJavascript("window.__onAndroidResp && window.__onAndroidResp('$reqId', $status, $safeJson);", null)
                }
            }
        }
    }

    private fun handleApi(method: String, fullPath: String, bodyJson: String): Pair<Int, String> {
        return try {
            val parts = fullPath.split('?', limit = 2)
            val p = parts[0]
            val query = if (parts.size > 1) parts[1] else ""
            val body = if (bodyJson.isNotEmpty() && bodyJson != "null") JSONObject(bodyJson) else JSONObject()

            when {
                p == "/api/detect" -> 200 to JSONObject().put("url", H158ApiClient.probeModemIp() ?: JSONObject.NULL).toString()
                p == "/api/login" -> {
                    val host = body.optString("host").trim().ifEmpty { H158ApiClient.probeModemIp() ?: "https://192.168.70.1" }
                    val user = body.optString("username", "Admin").trim()
                    val pwd = body.optString("password", "")
                    SharedSession.client?.logout()
                    val c = H158ApiClient(host)
                    val res = c.login(user, pwd)
                    SharedSession.client = c
                    SharedSession.optimizer = OptimizerEngine(applicationContext, c)
                    200 to res.toString()
                }
                p == "/api/logout" -> {
                    SharedSession.optimizer?.stop()
                    SharedSession.client?.logout()
                    SharedSession.client = null
                    SharedSession.optimizer = null
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/ar/open" -> {
                    runOnUiThread {
                        startActivity(Intent(this@MainActivity, ArFinderActivity::class.java))
                    }
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/meta" -> {
                    val c = requireClient()
                    200 to JSONObject()
                        .put("supported_bands", JSONArray(c.getSupportedLteBands()))
                        .put("endpoints", JSONArray(H158ApiClient.INSPECTOR_ENDPOINTS))
                        .toString()
                }
                p == "/api/live" -> 200 to requireClient().getLiveSnapshot().toString()
                p == "/api/wake" -> {
                    requireClient().wakeRrcPing(body.optString("host", "1.1.1.1"))
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/ping" -> 200 to requireClient().ping(body.optString("host", "1.1.1.1")).toString()
                p == "/api/opt/state" -> 200 to requireOpt().state().toString()
                p == "/api/opt/start" -> {
                    requireOpt().start(
                        body.optString("scan_type", "5g_stability"),
                        body.optInt("samples", 4),
                        body.optString("ping_host", "1.1.1.1")
                    )
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/opt/stop" -> { requireOpt().stop(); 200 to JSONObject().put("ok", true).toString() }
                p == "/api/opt/apply" -> 200 to requireOpt().applyRank(body.optInt("rank", 1)).toString()
                p == "/api/baseline/save" -> 200 to JSONObject().put("ok", true).put("baseline", requireOpt().saveBaseline()).toString()
                p == "/api/baseline/restore" -> 200 to requireOpt().restoreBaseline().toString()
                p == "/api/lock/state" -> {
                    val c = requireClient()
                    200 to JSONObject().put("net_mode", c.getNetMode()).put("celllock", c.getCellLock()).toString()
                }
                p == "/api/lock/bands" -> {
                    val barr = body.getJSONArray("bands")
                    val bands = (0 until barr.length()).map { barr.getInt(it) }
                    200 to requireClient().setNetMode(body.getString("mode_key"), bands).toString()
                }
                p == "/api/lock/cell/add" -> {
                    val c = requireClient()
                    c.setCellLockSwitch(true)
                    c.addManualCell(body.getString("type"), body.getInt("band"), body.getInt("pci"), body.getInt("tac"), body.getLong("cid"))
                    if (body.optBoolean("activate", true)) c.activateCellLock()
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/lock/cell/remove" -> {
                    val carr = body.getJSONArray("cids")
                    requireClient().removeTrustCells((0 until carr.length()).map { carr.getString(it) })
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/lock/cell/unlock" -> { requireClient().unlockAllCells(); 200 to JSONObject().put("ok", true).toString() }
                p == "/api/lab/state" -> {
                    val c = requireClient()
                    200 to JSONObject().put("profiles", c.getProfiles()).put("wifi", c.getWifiSettings()).put("cwmp", c.getCwmp()).toString()
                }
                p == "/api/lab/apn/add" -> 200 to requireClient().createAndSetApn(body.getString("name"), body.getString("apn")).toString()
                p == "/api/lab/apn/set" -> { requireClient().setDefaultProfile(body.getString("index")); 200 to JSONObject().put("ok", true).toString() }
                p == "/api/lab/wifi" -> {
                    requireClient().setWifiChannels(body.getString("ch2"), body.getString("bw2"), body.getString("ch5"), body.getString("bw5"))
                    200 to JSONObject().put("ok", true).toString()
                }
                p == "/api/lab/cwmp" -> { requireClient().setCwmpEnabled(body.getBoolean("enabled")); 200 to JSONObject().put("ok", true).toString() }
                p == "/api/inspect" -> {
                    val target = Regex("path=([^&]+)").find(query)?.groupValues?.get(1)?.let { URLDecoder.decode(it, "UTF-8") }.orEmpty()
                    200 to JSONObject().put("path", target).put("body", requireClient().inspectEndpoint(target)).toString()
                }
                else -> 404 to JSONObject().put("error", "Not found: $p").toString()
            }
        } catch (e: Exception) {
            400 to JSONObject().put("error", e.message ?: "خطای ناشناخته").toString()
        }
    }

    private fun requireClient(): H158ApiClient = SharedSession.client?.takeIf { it.loggedIn } ?: throw RuntimeException("ابتدا وارد مودم شوید.")
    private fun requireOpt(): OptimizerEngine = SharedSession.optimizer ?: throw RuntimeException("ابتدا وارد مودم شوید.")
}
