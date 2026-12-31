package com.xemadx.h158optimizer

import org.json.JSONArray
import org.json.JSONObject
import org.w3c.dom.Element
import org.xml.sax.InputSource
import java.io.StringReader
import java.math.BigInteger
import java.net.HttpURLConnection
import java.net.URI
import java.net.URL
import java.security.MessageDigest
import java.security.SecureRandom
import java.security.cert.X509Certificate
import android.util.Base64
import java.util.Locale
import java.util.regex.Pattern
import javax.crypto.Mac
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec
import javax.crypto.spec.SecretKeySpec
import javax.net.ssl.HostnameVerifier
import javax.net.ssl.HttpsURLConnection
import javax.net.ssl.SSLContext
import javax.net.ssl.TrustManager
import javax.net.ssl.X509TrustManager
import javax.xml.parsers.DocumentBuilderFactory
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

class H158ApiClient(rawUrl: String) {
    val baseUrl: String
    private val hostIp: String
    private val lock = Any()
    private val cookies = LinkedHashMap<String, String>()
    @Volatile private var token: String = ""
    @Volatile var loggedIn: Boolean = false
        private set
    private var username: String = ""
    private var password: String = ""
    var deviceName: String = "H158-381"
        private set
    var wanServiceName: String = "INTERNET"
        private set

    private var slowCache: Map<String, Map<String, String>>? = null
    private var slowCacheTs: Long = 0L

    private val lanSslFactory by lazy {
        val tm = arrayOf<TrustManager>(object : X509TrustManager {
            override fun checkClientTrusted(chain: Array<X509Certificate>, authType: String) {}
            override fun checkServerTrusted(chain: Array<X509Certificate>, authType: String) {}
            override fun getAcceptedIssuers(): Array<X509Certificate> = arrayOf()
        })
        val sc = SSLContext.getInstance("TLS")
        sc.init(null, tm, SecureRandom())
        sc.socketFactory
    }

    init {
        var u = rawUrl.trim().trimEnd('/')
        if (!u.startsWith("http://") && !u.startsWith("https://")) u = "https://$u"
        baseUrl = u
        hostIp = URI(u).host ?: ""
    }

    private fun isPrivateLan(host: String): Boolean {
        val m = Regex("^(\\d+)\\.(\\d+)\\.(\\d+)\\.(\\d+)$").matchEntire(host) ?: return false
        val a = m.groupValues[1].toInt()
        val b = m.groupValues[2].toInt()
        return a == 10 || (a == 192 && b == 168) || (a == 172 && b in 16..31)
    }

    private fun openConn(path: String, timeoutMs: Int = 12000): HttpURLConnection {
        val url = URL(baseUrl + path)
        val conn = url.openConnection() as HttpURLConnection
        if (conn is HttpsURLConnection && isPrivateLan(hostIp)) {
            conn.sslSocketFactory = lanSslFactory
            conn.hostnameVerifier = HostnameVerifier { h, _ -> h == hostIp }
        }
        conn.connectTimeout = timeoutMs
        conn.readTimeout = timeoutMs
        conn.instanceFollowRedirects = false
        conn.setRequestProperty("X-Requested-With", "XMLHttpRequest")
        conn.setRequestProperty("_ResponseSource", "Broswer")
        conn.setRequestProperty("Connection", "keep-alive")
        if (token.isNotEmpty()) conn.setRequestProperty("__RequestVerificationToken", token)
        if (cookies.isNotEmpty()) {
            conn.setRequestProperty("Cookie", cookies.entries.joinToString("; ") { "${it.key}=${it.value}" })
        }
        return conn
    }

    private fun storeCookies(conn: HttpURLConnection) {
        val hdrs = conn.headerFields ?: return
        for ((k, vals) in hdrs) {
            if (k != null && k.equals("Set-Cookie", ignoreCase = true) && vals != null) {
                for (v in vals) {
                    val first = v.substringBefore(';').trim()
                    val eq = first.indexOf('=')
                    if (eq > 0) cookies[first.substring(0, eq).trim()] = first.substring(eq + 1).trim()
                }
            }
        }
    }

    private fun headerCi(conn: HttpURLConnection, name: String): String? {
        for ((k, vals) in conn.headerFields ?: return null) {
            if (k != null && k.equals(name, ignoreCase = true) && !vals.isNullOrEmpty()) return vals[0]
        }
        return null
    }

    private fun httpGet(path: String, timeoutMs: Int = 12000): Pair<String, HttpURLConnection> {
        val conn = openConn(path, timeoutMs)
        conn.requestMethod = "GET"
        val stream = try { conn.inputStream } catch (_: Exception) { conn.errorStream }
        val body = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
        storeCookies(conn)
        conn.disconnect()
        return body to conn
    }

    private fun httpPostXml(path: String, xmlBody: String, timeoutMs: Int = 15000): String {
        val conn = openConn(path, timeoutMs)
        conn.requestMethod = "POST"
        conn.doOutput = true
        conn.setRequestProperty("Content-Type", "application/xml")
        val bytes = xmlBody.toByteArray(Charsets.UTF_8)
        conn.outputStream.use { it.write(bytes) }
        val stream = try { conn.inputStream } catch (_: Exception) { conn.errorStream }
        val body = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
        storeCookies(conn)
        val newTok = headerCi(conn, "__RequestVerificationTokenone")
            ?: headerCi(conn, "__RequestVerificationToken")
        if (!newTok.isNullOrEmpty()) token = newTok.substringBefore('#')
        conn.disconnect()
        return body
    }

    private fun refreshToken() {
        val (body, _) = httpGet("/api/webserver/SesTokInfo")
        val tok = xmlToMap(body)["TokInfo"]
        if (!tok.isNullOrEmpty()) token = tok
    }

    fun getRaw(path: String, retryAuth: Boolean = true): String = synchronized(lock) {
        var body = httpGet(path).first
        if (retryAuth && loggedIn && (body.contains("<code>125002</code>") || body.contains("<code>125003</code>"))) {
            loginInternal(username, password)
            body = httpGet(path).first
        }
        body
    }

    fun getXml(path: String): Map<String, String> = xmlToMap(getRaw(path))

    fun postXml(path: String, xmlBody: String, timeoutMs: Int = 15000): String = synchronized(lock) {
        try { refreshToken() } catch (_: Exception) {}
        var body = httpPostXml(path, xmlBody, timeoutMs)
        if (loggedIn && (body.contains("<code>125002</code>") || body.contains("<code>125003</code>"))) {
            loginInternal(username, password)
            try { refreshToken() } catch (_: Exception) {}
            body = httpPostXml(path, xmlBody, timeoutMs)
        }
        body
    }

    fun login(user: String, pwd: String): JSONObject = synchronized(lock) {
        loginInternal(user, pwd)
    }

    private fun loginInternal(user: String, pwd: String): JSONObject {
        cookies.clear()
        token = ""
        slowCache = null
        slowCacheTs = 0L
        username = user
        password = pwd

        val (html, _) = httpGet("/")
        val m = Pattern.compile("name=\"csrf_token\" content=\"([^\"]+)\"").matcher(html)
        if (m.find()) token = m.group(1) ?: "" else refreshToken()

        val stateXml = httpGet("/api/user/state-login").first
        val state = xmlToMap(stateXml)
        val waitT = state["remainwaittime"]?.toIntOrNull() ?: 0
        if (waitT > 0) throw RuntimeException("مودم موقتاً قفل شده است. $waitT ثانیه صبر کنید.")

        val cnonceBytes = ByteArray(32).also { SecureRandom().nextBytes(it) }
        val cnonce = cnonceBytes.toHex()
        val chalXml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><username>${esc(user)}</username><firstnonce>$cnonce</firstnonce><mode>1</mode></request>"
        val chalRes = httpPostXml("/api/user/challenge_login", chalXml)

        if (chalRes.contains("<error>")) {
            if (chalRes.contains("<code>100002</code>") || chalRes.contains("<code>100004</code>")) {
                val p1 = Base64.encodeToString(sha256Hex(pwd.toByteArray(Charsets.UTF_8)).toByteArray(Charsets.UTF_8), Base64.NO_WRAP)
                val p2 = Base64.encodeToString(sha256Hex((user + p1 + token).toByteArray(Charsets.UTF_8)).toByteArray(Charsets.UTF_8), Base64.NO_WRAP)
                val loginXml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><Username>${esc(user)}</Username><Password>$p2</Password><password_type>4</password_type></request>"
                val res = httpPostXml("/api/user/login", loginXml)
                if (!res.contains("<response>OK</response>")) {
                    throw RuntimeException("ورود ناموفق بود: ${extractError(res)}")
                }
            } else {
                throw RuntimeException("خطای ورود SCRAM: ${extractError(chalRes)}")
            }
        } else {
            val cr = xmlToMap(chalRes)
            val proof = computeScramProof(
                pwd,
                cr["salt"] ?: "",
                cr["iterations"]?.toIntOrNull() ?: 1000,
                cnonce,
                cr["servernonce"] ?: ""
            )
            val snonce = cr["servernonce"] ?: ""
            val authXml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><clientproof>$proof</clientproof><finalnonce>$snonce</finalnonce></request>"
            val authRes = httpPostXml("/api/user/authentication_login", authXml)
            if (!authRes.contains("<serversignature>")) {
                throw RuntimeException(extractError(authRes))
            }
        }

        loggedIn = true
        val basic = getXml("/api/device/basic_information")
        deviceName = basic["devicename"].orEmpty().ifEmpty { "H158-381" }
        try {
            val sn = getXml("/api/diagnosis/get-wan-service-name")["service_name"].orEmpty()
            if (sn.isNotEmpty()) wanServiceName = sn.split(',')[0].trim().ifEmpty { "INTERNET" }
        } catch (_: Exception) {}

        val infoMap = getXml("/api/device/information")
        val infoJson = JSONObject()
        infoMap.forEach { (k, v) -> infoJson.put(k, v) }
        infoJson.put("operator_name", operatorName(infoMap["Mccmnc"].orEmpty()))

        return JSONObject()
            .put("ok", true)
            .put("base_url", baseUrl)
            .put("device_name", deviceName)
            .put("spread_name", basic["spreadname_en"].orEmpty().ifEmpty { "5G CPE Pro 5" })
            .put("info", infoJson)
    }

    fun logout() = synchronized(lock) {
        if (!loggedIn) return
        try {
            refreshToken()
            httpPostXml("/api/user/logout", "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><Logout>1</Logout></request>")
        } catch (_: Exception) {}
        loggedIn = false
    }

    fun getSupportedLteBands(): List<Int> {
        return try {
            val raw = getRaw("/api/net/net-mode-list")
            val doc = parseDoc(raw)
            val nodes = doc.getElementsByTagName("LTEBand")
            var best = emptyList<Int>()
            for (i in 0 until nodes.length) {
                val el = nodes.item(i) as? Element ?: continue
                val valText = el.getElementsByTagName("Value").item(0)?.textContent?.trim() ?: continue
                if (valText.equals("7fffffffffffffff", ignoreCase = true)) continue
                val bs = hexToBands(valText)
                if (bs.size > best.size) best = bs
            }
            if (best.isNotEmpty()) best else listOf(1, 3, 7, 8, 20, 28, 38, 40, 41, 42)
        } catch (_: Exception) {
            listOf(1, 3, 7, 8, 20, 28, 38, 40, 41, 42)
        }
    }

    fun getNetMode(): JSONObject {
        val d = getXml("/api/net/net-mode")
        val nm = d["NetworkMode"] ?: "00"
        val no = d["networkOption"] ?: "0"
        val lo = d["LTEBandOption"] ?: "0"
        val lh = d["LTEBand"] ?: "0"
        val key = modeKeyFromState(nm, no, lo)
        return JSONObject()
            .put("network_mode", nm)
            .put("network_option", no)
            .put("lte_band_option", lo)
            .put("lte_band_hex", lh)
            .put("lte_bands", JSONArray(hexToBands(lh)))
            .put("mode_key", key)
            .put("mode_label", MODE_LABELS[key] ?: key)
    }

    fun setNetMode(modeKey: String, bands: List<Int>): JSONObject {
        val tuple = NETWORK_MODES[modeKey] ?: throw IllegalArgumentException("حالت شبکه نامعتبر: $modeKey")
        val hex = if (bands.isNotEmpty()) bandsToHex(bands) else "7E28A0E00D5"
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request>" +
            "<NetworkMode>${tuple.first}</NetworkMode>" +
            "<NetworkBand>0</NetworkBand>" +
            "<LTEBand>$hex</LTEBand>" +
            "<networkOption>${tuple.second}</networkOption>" +
            "<LTEBandOption>${tuple.third}</LTEBandOption>" +
            "</request>"
        val res = postXml("/api/net/net-mode", xml)
        if (res.contains("<error>")) throw RuntimeException("خطا در تنظیم حالت/باند: ${extractError(res)}")
        slowCache = null
        return JSONObject()
            .put("ok", true)
            .put("mode_key", modeKey)
            .put("lte_bands", JSONArray(bands.sorted()))
            .put("lte_band_hex", hex)
    }

    fun getLiveSnapshot(forceFull: Boolean = false): JSONObject {
        val now = System.currentTimeMillis()
        val st = getXml("/api/monitoring/status")
        val sg = getXml("/api/device/signal")
        val nbrD = getXml("/api/device/nbrcellinfo")

        val cache = if (forceFull || slowCache == null || (now - slowCacheTs) >= 10_000L) {
            val fresh = mapOf(
                "sec_d" to getXml("/api/device/seccellinfo"),
                "plmn" to getXml("/api/net/current-plmn"),
                "tr" to getXml("/api/monitoring/traffic-statistics"),
                "cl" to getXml("/api/ntwk/celllock"),
            )
            slowCache = fresh
            slowCacheTs = now
            fresh
        } else slowCache!!

        val plmn = cache["plmn"] ?: emptyMap()
        val tr = cache["tr"] ?: emptyMap()
        val cl = cache["cl"] ?: emptyMap()

        val bandStr = sg["band"].orEmpty()
        val carriers = parseCarriers(bandStr)
        val totalBw = parseTotalBwMhz(bandStr)
        val nbrLte = parseNbrList(nbrD["nbrcell_ltelist"].orEmpty())

        val dlEarfcn = Regex("DL:(\\d+)").find(sg["earfcn"].orEmpty())?.groupValues?.get(1).orEmpty()
        val rsrpNum = parseNum(sg["rsrp"])
        val rsrqNum = parseNum(sg["rsrq"])
        val sinrNum = parseNum(sg["sinr"])
        val nrRsrpNum = parseNum(sg["nrrsrp"])
        val nrRsrqNum = parseNum(sg["nrrsrq"])
        val nrSinrNum = parseNum(sg["nrsinr"])
        val nrRankNum = parseNum(sg["nrrank"])
        val nrCqiNum = parseNum(sg["nrcqi0"])
        val lteCqiNum = parseNum(sg["cqi0"])

        val endc = st["EndcStatus"] == "1"
        val is5g = endc || !sg["nrrsrp"].isNullOrEmpty()
        var lteBars = parseNum(st["SignalIcon"])?.toInt() ?: 0
        var nrBars = parseNum(st["SignalIconNr"])?.toInt() ?: 0
        if (nrBars == 0 && nrRsrpNum != null) nrBars = rsrpToBars(nrRsrpNum)
        if (lteBars == 0 && rsrpNum != null) lteBars = rsrpToBars(rsrpNum)

        val servingPci = sg["pci"].orEmpty()
        var alertJson: Any = JSONObject.NULL
        if (rsrpNum != null) {
            var strongestPci = ""
            var strongestRsrp = -999.0
            for (i in 0 until nbrLte.length()) {
                val n = nbrLte.getJSONObject(i)
                if (n.optString("earfcn") == dlEarfcn && n.optString("pci") != servingPci && !n.isNull("rsrp_num")) {
                    val nr = n.optDouble("rsrp_num", -999.0)
                    if (nr > strongestRsrp) {
                        strongestRsrp = nr
                        strongestPci = n.optString("pci")
                    }
                }
            }
            if (strongestPci.isNotEmpty()) {
                val gap = ((rsrpNum - strongestRsrp) * 10.0).roundToInt() / 10.0
                if (gap <= 4.0) {
                    val lvl = if (gap <= 2.0) "danger" else "warn"
                    alertJson = JSONObject()
                        .put("level", lvl)
                        .put("serving_pci", servingPci)
                        .put("interferer_pci", strongestPci)
                        .put("gap_db", gap)
                        .put("message", "تداخل هم‌فرکانس شدید! دکل فعلی PCI $servingPci (${rsrpNum.toInt()} dBm) و دکل مزاحم PCI $strongestPci (${strongestRsrp.toInt()} dBm) فقط $gap dB اختلاف دارن!")
                }
            }
        }

        val lteObj = JSONObject()
            .put("rsrp", sg["rsrp"].orEmpty()).put("rsrp_num", rsrpNum ?: JSONObject.NULL)
            .put("rsrq", sg["rsrq"].orEmpty()).put("rsrq_num", rsrqNum ?: JSONObject.NULL)
            .put("sinr", sg["sinr"].orEmpty()).put("sinr_num", sinrNum ?: JSONObject.NULL)
            .put("rssi", sg["rssi"].orEmpty())
            .put("cqi0", sg["cqi0"].orEmpty()).put("cqi1", sg["cqi1"].orEmpty())
            .put("cqi_num", lteCqiNum ?: JSONObject.NULL)
            .put("dl_bw", sg["dlbandwidth"].orEmpty()).put("ul_bw", sg["ulbandwidth"].orEmpty())
            .put("dl_mcs", sg["dl_mcs"].orEmpty()).put("ul_mcs", sg["ul_mcs"].orEmpty())
            .put("transmode", sg["transmode"].orEmpty())

        val nrObj = JSONObject()
            .put("pci", sg["scc_pci"].orEmpty()).put("earfcn", sg["nrearfcn"].orEmpty())
            .put("dl_bw", sg["nrdlbandwidth"].orEmpty()).put("ul_bw", sg["nrulbandwidth"].orEmpty())
            .put("rsrp", sg["nrrsrp"].orEmpty()).put("rsrp_num", nrRsrpNum ?: JSONObject.NULL)
            .put("rsrq", sg["nrrsrq"].orEmpty()).put("rsrq_num", nrRsrqNum ?: JSONObject.NULL)
            .put("sinr", sg["nrsinr"].orEmpty()).put("sinr_num", nrSinrNum ?: JSONObject.NULL)
            .put("rank", sg["nrrank"].orEmpty()).put("rank_num", nrRankNum ?: JSONObject.NULL)
            .put("cqi", sg["nrcqi0"].orEmpty()).put("cqi_num", nrCqiNum ?: JSONObject.NULL)
            .put("dl_mcs", sg["nrdlmcs"].orEmpty()).put("ul_mcs", sg["nrulmcs"].orEmpty())
            .put("bler", sg["nrbler"].orEmpty())

        val trafficObj = JSONObject()
            .put("dl_total_mb", (((parseNum(tr["TotalDownload"]) ?: 0.0) / 1048576.0) * 10).roundToInt() / 10.0)
            .put("ul_total_mb", (((parseNum(tr["TotalUpload"]) ?: 0.0) / 1048576.0) * 10).roundToInt() / 10.0)

        val dnsV4 = JSONArray()
        listOf(st["PrimaryDns"], st["SecondaryDns"]).forEach { if (!it.isNullOrEmpty()) dnsV4.put(it) }

        val snap = JSONObject()
            .put("timestamp", now / 1000.0)
            .put("conn_status", st["ConnectionStatus"].orEmpty())
            .put("service_status", st["ServiceStatus"].orEmpty())
            .put("type_ex", st["CurrentNetworkTypeEx"].orEmpty())
            .put("endc", endc)
            .put("is_5g_active", is5g)
            .put("signal_icon", lteBars)
            .put("signal_icon_nr", nrBars)
            .put("rrc_status", sg["rrc_status"] ?: "0")
            .put("operator", operatorName(plmn["Numeric"].orEmpty()))
            .put("plmn", plmn["Numeric"].orEmpty())
            .put("band_str", bandStr)
            .put("band_info", sg["bandInfo"].orEmpty())
            .put("band_num", parseNum(sg["bandInfo"])?.toInt() ?: 0)
            .put("carriers", carriers)
            .put("total_bw_mhz", totalBw)
            .put("ca_count", carriers.length())
            .put("pci", servingPci)
            .put("enb_id", sg["enodeb_id"].orEmpty())
            .put("cell_id", sg["cell_id"].orEmpty())
            .put("tac", sg["tac"].orEmpty())
            .put("earfcn_dl", dlEarfcn)
            .put("lte", lteObj)
            .put("nr", nrObj)
            .put("nbr_lte", nbrLte)
            .put("interference_alert", alertJson)
            .put("dns", JSONObject().put("ipv4", dnsV4))
            .put("traffic", trafficObj)
            .put("celllock", JSONObject().put("enabled", cl["celllockEnable"] ?: "0").put("status", cl["celllockStatus"] ?: "0"))

        snap.put("score", computePositionScore(snap))
        return snap
    }

    fun wakeRrcPing(host: String = "1.1.1.1") {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><ServiceName>${esc(wanServiceName)}</ServiceName><Host>${esc(host)}</Host><Timeout>2000</Timeout></request>"
        try { postXml("/api/diagnosis/diagnose_ping", xml, 6000) } catch (_: Exception) {}
    }

    fun ping(host: String = "1.1.1.1", timeoutMs: Int = 3000, waitMs: Long = 11_000L): JSONObject {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><ServiceName>${esc(wanServiceName)}</ServiceName><Host>${esc(host)}</Host><Timeout>$timeoutMs</Timeout></request>"
        val res = postXml("/api/diagnosis/diagnose_ping", xml)
        if (res.contains("<error>")) return JSONObject().put("ok", false).put("host", host).put("error", extractError(res))
        val deadline = System.currentTimeMillis() + waitMs
        while (System.currentTimeMillis() < deadline) {
            Thread.sleep(1200)
            val d = getXml("/api/diagnosis/diagnose_ping")
            val st = d["DiagnosticsState"].orEmpty()
            if (st.isNotEmpty() && st != "Requested") {
                val okCnt = parseNum(d["SuccessCount"])?.toInt() ?: 0
                val failCnt = parseNum(d["FailureCount"])?.toInt() ?: 0
                val minMs = parseNum(d["MinimumResponseTime"])
                val avgMs = parseNum(d["AverageResponseTime"])
                val maxMs = parseNum(d["MaximumResponseTime"])
                val jit = if (minMs != null && maxMs != null) ((maxMs - minMs) * 10.0).roundToInt() / 10.0 else null
                return JSONObject()
                    .put("ok", st == "Complete" && okCnt > 0)
                    .put("state", st).put("host", host)
                    .put("success", okCnt).put("fail", failCnt)
                    .put("min_ms", minMs ?: JSONObject.NULL)
                    .put("avg_ms", avgMs ?: JSONObject.NULL)
                    .put("max_ms", maxMs ?: JSONObject.NULL)
                    .put("jitter_ms", jit ?: JSONObject.NULL)
            }
        }
        return JSONObject().put("ok", false).put("host", host).put("state", "Timeout").put("error", "پاسخی از پینگ دریافت نشد")
    }

    fun getCellLock(): JSONObject {
        val cl = getXml("/api/ntwk/celllock")
        val hc = getXml("/api/net/handle-cell")
        val trust = JSONArray()
        for (entry in hc["trust_list"].orEmpty().split(';')) {
            val e = entry.trim()
            if (e.isEmpty()) continue
            val p = e.split(',').map { it.trim() }
            if (p.size >= 5) {
                trust.put(JSONObject().put("type", p[0]).put("type_label", when (p[0]) { "2" -> "LTE"; "3" -> "NR"; else -> p[0] }).put("band", p[1]).put("pci", p[2]).put("tac", p[3]).put("cid", p[4]))
            }
        }
        val status = cl["celllockStatus"] ?: "0"
        return JSONObject()
            .put("enabled", cl["celllockEnable"] == "1")
            .put("status", status)
            .put("status_label", when (status) { "0" -> "غیرفعال"; "1" -> "آماده قفل"; "2" -> "قفل‌شده"; "3" -> "خطا"; else -> status })
            .put("trust_list", trust)
    }

    fun setCellLockSwitch(enabled: Boolean) {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><operate-type>1</operate-type><control-cell>${if (enabled) "1" else "0"}</control-cell></request>"
        val res = postXml("/api/net/handle-cell", xml)
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun addManualCell(type: String, band: Int, pci: Int, tac: Int, cid: Long) {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><operate-type>3</operate-type><manual-add-cell>$type,$band,$pci,$tac,$cid;</manual-add-cell></request>"
        val res = postXml("/api/net/handle-cell", xml)
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun removeTrustCells(cids: List<String>) {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><operate-type>4</operate-type><cell-nums>${cids.size}</cell-nums><cell-info>${esc(cids.joinToString(";"))}</cell-info></request>"
        val res = postXml("/api/net/handle-cell", xml)
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun activateCellLock() {
        val res = postXml("/api/ntwk/celllock", "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><celllockStatus>5</celllockStatus></request>")
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun unlockAllCells() {
        val cur = getCellLock().getJSONArray("trust_list")
        val cids = (0 until cur.length()).mapNotNull { cur.getJSONObject(it).optString("cid").takeIf { s -> s.isNotEmpty() } }
        if (cids.isNotEmpty()) try { removeTrustCells(cids) } catch (_: Exception) {}
        setCellLockSwitch(false)
    }

    fun getProfiles(): JSONObject {
        val raw = getRaw("/api/dialup/profiles")
        val doc = parseDoc(raw)
        val cur = doc.getElementsByTagName("CurrentProfile").item(0)?.textContent.orEmpty()
        val arr = JSONArray()
        val nodes = doc.getElementsByTagName("Profile")
        for (i in 0 until nodes.length) {
            val el = nodes.item(i) as? Element ?: continue
            val idx = el.childText("Index")
            arr.put(JSONObject().put("index", idx).put("name", el.childText("Name")).put("apn", el.childText("ApnName")).put("iptype", el.childText("iptype").ifEmpty { "2" }).put("is_active", idx == cur))
        }
        return JSONObject().put("current", cur).put("profiles", arr)
    }

    fun setDefaultProfile(index: String) {
        val res = postXml("/api/dialup/profiles", "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><Delete>0</Delete><SetDefault>${esc(index)}</SetDefault><Modify>0</Modify></request>")
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun createAndSetApn(name: String, apn: String, iptype: String = "2"): JSONObject {
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><Delete>0</Delete><SetDefault>0</SetDefault><Modify>1</Modify>" +
            "<Profile><Index></Index><IsValid>1</IsValid><Name>${esc(name)}</Name><ApnIsStatic>1</ApnIsStatic>" +
            "<ApnName>${esc(apn)}</ApnName><DialupNum>*99#</DialupNum><Username></Username><Password></Password>" +
            "<AuthMode>0</AuthMode><IpIsStatic>0</IpIsStatic><IpAddress></IpAddress><Ipv6Address></Ipv6Address>" +
            "<DnsIsStatic>0</DnsIsStatic><PrimaryDns></PrimaryDns><PrimaryIpv6Dns></PrimaryIpv6Dns>" +
            "<SecondaryDns></SecondaryDns><SecondaryIpv6Dns></SecondaryIpv6Dns><ReadOnly>0</ReadOnly><iptype>${esc(iptype)}</iptype></Profile></request>"
        val res = postXml("/api/dialup/profiles", xml)
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
        Thread.sleep(900)
        val profs = getProfiles()
        val arr = profs.getJSONArray("profiles")
        for (i in 0 until arr.length()) {
            val p = arr.getJSONObject(i)
            if (p.optString("apn").equals(apn, true) && p.optString("name").equals(name, true)) {
                setDefaultProfile(p.optString("index"))
                break
            }
        }
        return getProfiles()
    }

    fun getWifiSettings(): JSONObject {
        val sr = parseDoc(getRaw("/api/wlan/multi-security-settings-ex"))
        val hr = parseDoc(getRaw("/api/wlan/host-list"))
        val radios = JSONArray()
        val snodes = sr.getElementsByTagName("ssid")
        for (i in 0 until snodes.length) {
            val el = snodes.item(i) as? Element ?: continue
            val idx = el.childText("Index")
            if (idx == "0" || idx == "5" || idx == "8") {
                radios.put(JSONObject().put("index", idx).put("channel", el.childText("WifiChannel")).put("bandwidth", el.childText("wifibandwidth")).put("mode", el.childText("WifiMode")))
            }
        }
        val hosts = JSONArray()
        val hnodes = hr.getElementsByTagName("Host")
        for (i in 0 until hnodes.length) {
            val el = hnodes.item(i) as? Element ?: continue
            hosts.put(JSONObject().put("name", el.childText("HostName").ifEmpty { "Device" }).put("ip", el.childText("IpAddress").substringBefore(';')).put("freq", el.childText("Frequency")))
        }
        return JSONObject().put("radios", radios).put("hosts", hosts)
    }

    fun setWifiChannels(ch2: String, bw2: String, ch5: String, bw5: String) {
        val sr = parseDoc(getRaw("/api/wlan/multi-security-settings-ex"))
        val sb = StringBuilder()
        val snodes = sr.getElementsByTagName("ssid")
        for (i in 0 until snodes.length) {
            val el = snodes.item(i) as? Element ?: continue
            val id = el.childText("ID")
            val is5 = id.contains("Radio.2.")
            sb.append("<ssid>")
                .append("<WifiIsolationBetween>${el.childText("WifiIsolationBetween").ifEmpty { "1" }}</WifiIsolationBetween>")
                .append("<Index>${el.childText("Index")}</Index>")
                .append("<Wifiofftime>${el.childText("Wifiofftime").ifEmpty { "0" }}</Wifiofftime>")
                .append("<WifiIsolate>${el.childText("WifiIsolate").ifEmpty { "0" }}</WifiIsolate>")
                .append("<WifiCode>${el.childText("WifiCode").ifEmpty { "DE" }}</WifiCode>")
                .append("<WifiChannel>${esc(if (is5) ch5 else ch2)}</WifiChannel>")
                .append("<WifiMode>${if (is5) "a/n/ac/ax" else "b/g/n/ax"}</WifiMode>")
                .append("<pmf_switch>${el.childText("pmf_switch").ifEmpty { "0" }}</pmf_switch>")
                .append("<Wifioffenable>${el.childText("Wifioffenable").ifEmpty { "1" }}</Wifioffenable>")
                .append("<wifibandwidth>${esc(if (is5) bw5 else bw2)}</wifibandwidth>")
                .append("<wifi11renable>${el.childText("wifi11renable").ifEmpty { "0" }}</wifi11renable>")
                .append("<WifiChannelAutoOptimize>0</WifiChannelAutoOptimize>")
                .append("<ID>$id</ID>")
                .append("<WifiEnable>${el.childText("WifiEnable").ifEmpty { "0" }}</WifiEnable>")
                .append("</ssid>")
        }
        val res = postXml("/api/wlan/multi-security-settings-ex", "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request><ssids>$sb</ssids></request>")
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun getCwmp(): JSONObject {
        val d = getXml("/api/cwmp/basic-info")
        val o = JSONObject()
        d.forEach { (k, v) -> if (k != "acspwd" && k != "conpwd") o.put(k, v) }
        return o
    }

    fun setCwmpEnabled(enabled: Boolean) {
        val cur = getXml("/api/cwmp/basic-info")
        val xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><request>" +
            "<enable>${if (enabled) "1" else "0"}</enable>" +
            "<interval>${cur["interval"] ?: "300"}</interval>" +
            "<acsurl>${esc(cur["acsurl"].orEmpty())}</acsurl>" +
            "<acsname>${esc(cur["acsname"].orEmpty())}</acsname>" +
            "<inform>${cur["inform"] ?: "1"}</inform>" +
            "<conport>${cur["conport"] ?: "30005"}</conport>" +
            "<conname>${esc(cur["conname"] ?: "admin")}</conname>" +
            "<authmode>${cur["authmode"] ?: "2"}</authmode></request>"
        val res = postXml("/api/cwmp/basic-info", xml)
        if (res.contains("<error>")) throw RuntimeException(extractError(res))
    }

    fun inspectEndpoint(path: String): String {
        if (!path.startsWith("/api/") && !path.startsWith("/config/")) throw IllegalArgumentException("مسیر نامعتبر")
        return getRaw(path)
    }

    companion object {
        val NETWORK_MODES = mapOf(
            "nsa" to Triple("00", "0", "0"),
            "sa" to Triple("00", "1", "0"),
            "sa_nsa" to Triple("00", "2", "0"),
            "4g" to Triple("03", "0", "0"),
            "4g_fdd" to Triple("03", "0", "1"),
            "4g_tdd" to Triple("03", "0", "2"),
        )
        val MODE_LABELS = mapOf(
            "nsa" to "5G NSA فقط",
            "sa" to "5G SA فقط",
            "sa_nsa" to "5G SA + NSA",
            "4g" to "4G LTE فقط",
            "4g_fdd" to "4G FDD فقط",
            "4g_tdd" to "4G TDD فقط",
        )
        val INSPECTOR_ENDPOINTS = listOf(
            "/api/device/basic_information", "/api/device/information", "/api/device/signal",
            "/api/device/seccellinfo", "/api/device/nbrcellinfo", "/api/monitoring/status",
            "/api/monitoring/traffic-statistics", "/api/net/net-mode", "/api/net/net-mode-list",
            "/api/net/current-plmn", "/api/net/handle-cell", "/api/ntwk/celllock",
            "/api/dialup/profiles", "/api/dialup/connection", "/api/dhcp/settings",
            "/api/wlan/multi-security-settings-ex", "/api/wlan/host-list", "/api/cwmp/basic-info",
            "/api/developer/developermode-featureswitch", "/api/net/net-feature-switch",
            "/api/global/module-switch", "/config/network/net-mode.xml",
        )

        fun probeModemIp(): String? {
            for (h in listOf("192.168.70.1", "192.168.8.1", "192.168.1.1")) {
                for (sc in listOf("https", "http")) {
                    try {
                        val c = H158ApiClient("$sc://$h")
                        val body = c.httpGet("/api/device/basic_information", 1800).first
                        if (body.lowercase(Locale.US).contains("devicename")) return "$sc://$h"
                    } catch (_: Exception) {}
                }
            }
            return null
        }

        fun bandsToHex(bands: List<Int>): String {
            var mask = 0L
            for (b in bands) if (b in 1..62) mask = mask or (1L shl (b - 1))
            return if (mask == 0L) "0" else java.lang.Long.toHexString(mask).uppercase(Locale.US)
        }

        fun hexToBands(hex: String): List<Int> {
            return try {
                val mask = BigInteger(hex.trim(), 16)
                (1..63).filter { mask.testBit(it - 1) }
            } catch (_: Exception) { emptyList() }
        }

        fun modeKeyFromState(nm: String, no: String, lo: String): String = when {
            nm == "00" && no == "0" -> "nsa"
            nm == "00" && no == "1" -> "sa"
            nm == "00" -> "sa_nsa"
            nm == "03" && lo == "1" -> "4g_fdd"
            nm == "03" && lo == "2" -> "4g_tdd"
            nm == "03" -> "4g"
            else -> "sa_nsa"
        }

        fun operatorName(plmn: String): String = when (plmn) {
            "43211" -> "همراه اول (MCI)"
            "43235" -> "ایرانسل (MTN Irancell)"
            "43220" -> "رایتل (RighTel)"
            "43219" -> "موبین‌نت"
            "43208" -> "شاتل موبایل"
            else -> plmn.ifEmpty { "نامشخص" }
        }

        fun rsrpToBars(rsrp: Double): Int = when {
            rsrp >= -80 -> 5; rsrp >= -90 -> 4; rsrp >= -100 -> 3; rsrp >= -110 -> 2; else -> 1
        }

        fun parseNum(v: String?): Double? {
            if (v.isNullOrEmpty()) return null
            return Regex("-?\\d+(?:\\.\\d+)?").find(v)?.value?.toDoubleOrNull()
        }

        fun parseTotalBwMhz(bandStr: String): Double {
            var sum = 0.0
            for (m in Regex("(\\d+(?:\\.\\d+)?)\\s*MHz", RegexOption.IGNORE_CASE).findAll(bandStr)) {
                sum += m.groupValues[1].toDoubleOrNull() ?: 0.0
            }
            return sum
        }

        fun parseCarriers(bandStr: String): JSONArray {
            val arr = JSONArray()
            if (bandStr.isEmpty()) return arr
            val re = Regex("(\\d+(?:\\.\\d+)?MHz)@(\\d+)\\(([^)]+)\\)", RegexOption.IGNORE_CASE)
            for (part in bandStr.split('+')) {
                val p = part.trim()
                val m = re.matchEntire(p)
                if (m != null) {
                    val b = m.groupValues[3]
                    arr.put(JSONObject().put("bw", m.groupValues[1]).put("earfcn", m.groupValues[2]).put("band", b).put("is_nr", b.startsWith("N", true)))
                }
            }
            return arr
        }

        fun parseNbrList(raw: String): JSONArray {
            val arr = JSONArray()
            for (entry in raw.split(';')) {
                val e = entry.trim()
                if (e.isEmpty()) continue
                val p = e.split(',').map { it.trim() }
                if (p.size >= 4) {
                    arr.put(JSONObject().put("earfcn", p[0]).put("band", p[1]).put("pci", p[2]).put("rsrp", p[3]).put("rsrp_num", parseNum(p[3]) ?: JSONObject.NULL).put("rsrq", p.getOrElse(4) { "" }).put("rssi", p.getOrElse(5) { "" }))
                }
            }
            return arr
        }

        fun clamp(v: Double, lo: Double, hi: Double): Double = max(lo, min(hi, v))

        fun computePositionScore(snap: JSONObject): JSONObject {
            val lte = snap.optJSONObject("lte") ?: JSONObject()
            val nr = snap.optJSONObject("nr") ?: JSONObject()
            val is5g = snap.optBoolean("is_5g_active", false)
            val bw = snap.optDouble("total_bw_mhz", 0.0)

            val lRsrp = if (lte.isNull("rsrp_num")) null else lte.optDouble("rsrp_num")
            val lSinr = if (lte.isNull("sinr_num")) null else lte.optDouble("sinr_num")
            val lRsrq = if (lte.isNull("rsrq_num")) null else lte.optDouble("rsrq_num")
            val nRsrp = if (nr.isNull("rsrp_num")) null else nr.optDouble("rsrp_num")
            val nSinr = if (nr.isNull("sinr_num")) null else nr.optDouble("sinr_num")
            val nRsrq = if (nr.isNull("rsrq_num")) null else nr.optDouble("rsrq_num")
            val nRank = if (nr.isNull("rank_num")) 0.0 else nr.optDouble("rank_num")

            val lteScore = (0.30 * clamp(((lRsrp ?: -120.0) + 115) / 40, 0.0, 1.0) +
                0.50 * clamp(((lSinr ?: -20.0) + 15) / 35, 0.0, 1.0) +
                0.20 * clamp(((lRsrq ?: -22.0) + 20) / 13, 0.0, 1.0)) * 100.0

            var total = if (is5g && (nRsrp != null || nSinr != null)) {
                val nrScore = (0.28 * clamp(((nRsrp ?: -120.0) + 115) / 40, 0.0, 1.0) +
                    0.52 * clamp(((nSinr ?: -15.0) + 10) / 35, 0.0, 1.0) +
                    0.20 * clamp(((nRsrq ?: -22.0) + 20) / 13, 0.0, 1.0)) * 100.0
                clamp(0.28 * lteScore + 0.56 * nrScore + (if (nRank >= 2) 6.0 else 0.0) + clamp(bw / 140.0, 0.0, 1.0) * 10.0, 0.0, 100.0)
            } else {
                clamp(0.62 * lteScore + clamp(bw / 60.0, 0.0, 1.0) * 8.0, 0.0, 62.0)
            }

            if (!snap.isNull("interference_alert")) {
                val lvl = snap.optJSONObject("interference_alert")?.optString("level")
                total = max(0.0, total - if (lvl == "danger") 10.0 else 5.0)
            }

            val score = total.roundToInt()
            val (grade, color) = when {
                score >= 80 -> "عالی" to "good"
                score >= 62 -> "خوب" to "ok"
                score >= 42 -> "متوسط / پرنویز" to "warn"
                else -> "ضعیف / تداخل شدید" to "bad"
            }

            val tips = JSONArray()
            val alert = snap.optJSONObject("interference_alert")
            if (alert != null) {
                tips.put("تداخل شدید بین PCI ${alert.optString("serving_pci")} و PCI ${alert.optString("interferer_pci")} (اختلاف ${alert.optDouble("gap_db")} dB) — با تغییر جهت جزئی کنار پنجره یکی را غالب کنید.")
            }
            if (nSinr != null && nSinr < 5) tips.put("نویز 5G بالاست (NR SINR = ${nSinr.toInt()} dB) — هدف بالای +10 dB.")
            if (lSinr != null && lSinr < 0) tips.put("نویز لنگر 4G بالاست (LTE SINR = ${lSinr.toInt()} dB).")
            if (is5g && nRank == 1.0) tips.put("MIMO 5G روی Rank 1 است؛ جابه‌جایی کوچک برای رسیدن به Rank 2 سرعت را دو برابر می‌کند.")
            if (!is5g) tips.put("الان پایه‌ی 5G غیرفعال است؛ هنگام مصرف واقعی یا در نقطه بهتر روی N78 فعال می‌شود.")
            if (tips.length() == 0) tips.put("سیگنال و نویز در وضعیت بسیار خوبی هستند!")

            return JSONObject().put("score", score).put("grade", grade).put("color", color).put("tips", tips)
        }

        private fun parseDoc(xml: String) = DocumentBuilderFactory.newInstance().apply {
            isExpandEntityReferences = false
        }.newDocumentBuilder().parse(InputSource(StringReader(xml.trim().ifEmpty { "<empty/>" })))

        private fun Element.childText(tag: String): String =
            getElementsByTagName(tag).item(0)?.textContent.orEmpty()

        fun xmlToMap(xml: String): Map<String, String> {
            return try {
                val root = parseDoc(xml).documentElement ?: return emptyMap()
                val out = LinkedHashMap<String, String>()
                val children = root.childNodes
                for (i in 0 until children.length) {
                    val n = children.item(i)
                    if (n is Element) out[n.tagName] = n.textContent.orEmpty()
                }
                out
            } catch (_: Exception) { emptyMap() }
        }

        private fun esc(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;").replace("'", "&apos;")
        private fun extractError(xml: String): String {
            val code = Regex("<code>(\\d+)</code>").find(xml)?.groupValues?.get(1) ?: "unknown"
            return when (code) {
                "108006" -> "نام کاربری یا رمز عبور نادرست است (108006)"
                "108007" -> "رمز عبور اشتباه است (108007)"
                "100001" -> "پارامتر نامعتبر (100001)"
                "100002" -> "روی این فریمور پشتیبانی نمی‌شود (100002)"
                "100003" -> "دسترسی غیرمجاز (100003)"
                "100011" -> "فیلتر رشته‌های خاص فریمور مقدار را رد کرد (100011) — از صفحه developermode/lockband مودم استفاده کنید."
                "9003" -> "مقدار توسط ریجن مودم رد شد (9003)"
                else -> "کد خطا $code"
            }
        }
        internal fun computeScramProof(password: String, saltHex: String, iterations: Int, cnonce: String, snonce: String): String {
            val salt = hexToBytes(saltHex)
            val spec = PBEKeySpec(password.toCharArray(), salt, iterations, 256)
            val salted = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded
            val clientKey = hmacSha256(data = salted, key = "Client Key".toByteArray(Charsets.UTF_8))
            val storedKey = sha256(clientKey)
            val authMsg = "$cnonce,$snonce,$snonce".toByteArray(Charsets.UTF_8)
            val clientSig = hmacSha256(data = storedKey, key = authMsg)
            return ByteArray(clientKey.size) { i -> (clientKey[i].toInt() xor clientSig[i].toInt()).toByte() }.toHex()
        }

        private fun sha256(b: ByteArray): ByteArray = MessageDigest.getInstance("SHA-256").digest(b)
        private fun sha256Hex(b: ByteArray): String = sha256(b).toHex()
        private fun hmacSha256(data: ByteArray, key: ByteArray): ByteArray =
            Mac.getInstance("HmacSHA256").apply { init(SecretKeySpec(key, "HmacSHA256")) }.doFinal(data)
        private fun ByteArray.toHex(): String = joinToString("") { "%02x".format(it) }
        private fun hexToBytes(hex: String): ByteArray {
            val len = hex.length
            val out = ByteArray(len / 2)
            for (i in 0 until len step 2) out[i / 2] = hex.substring(i, i + 2).toInt(16).toByte()
            return out
        }
    }
}
