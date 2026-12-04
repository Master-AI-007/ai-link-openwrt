#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI-LINK Modular Auto-Node Pool Engine (ARCH-AUTOPOOL-20261203 / v3.0.3-r89).

Zero-circular-dependency module encapsulating:
  1. RegionClassifier: ISO/airport/transit-arrow & multi-segment disambiguation (LOCAL-303-01).
  2. IsolatedProbePlane: Dedicated `probe-in` (:7895) + `Probe_Sandbox` serialized L7 HTTP probe
     with explicit per-service `follow_redirects` policies (LOCAL-303-07 & LOCAL-303-08).
  3. PoolSelectionAndHealing: Pre-sorted RTT + TTL-aware (<=86400s) L7 re-verification & unprobed cursor.
  4. FailoverCoordinator: Case-insensitive pool lookup, target_url-aligned recheck & sandbox isolation.
"""
import http.client
import re
import threading
import time
import urllib.error
import urllib.request
import zlib

AUTOPOOL_MODULE_VERSION = "3.0.3-r89"

PROBE_SANDBOX_INBOUND_TAG = "probe-in"
PROBE_SANDBOX_OUTBOUND_TAG = "Probe_Sandbox"
PROBE_SANDBOX_PORT = 7895
PROBE_SANDBOX_LOCK = threading.Lock()

# Explicit per-service redirect policy (LOCAL-303-08):
# - google / gemini MUST capture initial 301/302 Location (follow_redirects=False)
# - streaming & AI web pages (netflix/disney/youtube/tiktok/claude/chatgpt) follow up to 3 hops
SERVICE_REDIRECT_POLICY = {
    "google": False,
    "gemini": False,
    "netflix": True,
    "disney": True,
    "youtube": True,
    "tiktok": True,
    "claude": True,
    "openai": False,
    "chatgpt": False,
    "telegram": True,
}

DOMAIN_TO_SERVICE_URL = {
    "chatgpt.com": ("openai", "https://chatgpt.com/cdn-cgi/trace"),
    "chat.openai.com": ("openai", "https://chatgpt.com/cdn-cgi/trace"),
    "api.openai.com": ("openai", "https://chatgpt.com/cdn-cgi/trace"),
    "gemini.google.com": ("gemini", "https://gemini.google.com/app"),
    "claude.ai": ("claude", "https://claude.ai/"),
    "netflix.com": ("netflix", "https://www.netflix.com/title/81280792"),
    "www.netflix.com": ("netflix", "https://www.netflix.com/title/81280792"),
    "youtube.com": ("youtube", "https://www.youtube.com/generate_204"),
    "www.youtube.com": ("youtube", "https://www.youtube.com/generate_204"),
    "tiktok.com": ("tiktok", "https://www.tiktok.com/"),
}


class RegionClassifier:
    """Multi-segment & transit-arrow aware node region classifier (LOCAL-303-01)."""

    STRIP_WORDS_RE = re.compile(
        r"\b(?:RUSSIA|RUSSIAN|BELARUS|CYPRUS|MAURITIUS|AUSTRALIA|AUSTRALIAN|AUSTRIA|PLUS|CUSTOM|CUSTOMER|"
        r"BUSINESS|CASINO|USING|SINGLE|SINCERE|TRUST|TRUSTED|MUST|JUST|STATUS|CAMPUS|BONUS|FOCUS|LOCUS|VIRUS|NEXUS|UKRAINE)\b"
    )
    REG_PATTERNS = (
        ("JP", r"(?:日本|东京|大阪|🇯🇵|(?<![A-Z])(?:JP|JPN|NRT|TYO|KIX|HND|OSA)(?![A-Z]))"),
        ("US", r"(?:美国|硅谷|洛杉矶|西雅图|纽约|芝加哥|达拉斯|圣何塞|🇺🇸|(?<![A-Z])(?:US|USA|LAX|SJC|SEA|ORD|NYC|EWR|DFW|IAD|MIA|SFO)(?![A-Z]))"),
        ("SG", r"(?:新加坡|狮城|🇸🇬|(?<![A-Z])(?:SG|SGP|SIN)(?![A-Z]))"),
        ("HK", r"(?:香港|🇭🇰|(?<![A-Z])(?:HK|HKG)(?![A-Z]))"),
        ("TW", r"(?:台湾|台北|高雄|🇹🇼|(?<![A-Z])(?:TW|TWN|TPE|KHH)(?![A-Z]))"),
        ("KR", r"(?:韩国|首尔|仁川|🇰🇷|(?<![A-Z])(?:KR|KOR|ICN|SEL)(?![A-Z]))"),
    )
    OTHER_COUNTRY_RE = re.compile(
        r"(?:马来西亚|马来|泰国|曼谷|阿拉伯联合酋长国|阿联酋|迪拜|印尼|印度尼西亚|雅加达|越南|河内|胡志明|"
        r"德国|法兰克福|英国|伦敦|法国|巴黎|荷兰|阿姆斯特丹|加拿大|多伦多|温哥华|澳大利亚|澳洲|悉尼|墨尔本|"
        r"印度|孟买|土耳其|伊斯坦布尔|俄罗斯|莫斯科|巴西|墨西哥|阿根廷|菲律宾|马尼拉|柬埔寨|缅甸|老挝|"
        r"尼泊尔|巴基斯坦|沙特|卡塔尔|以色列|南非|尼日利亚|埃及|🇲🇾|🇹🇭|🇦🇪|🇮🇩|🇻🇳|🇩🇪|🇬🇧|🇫🇷|🇳🇱|🇨🇦|🇦🇺|🇮🇳|🇹🇷|🇷🇺|🇧🇷|🇵🇭"
        r"|(?<![A-Z])(?:MY|MYS|KUL|TH|THA|BKK|AE|ARE|DXB|AUH|ID|IDN|CGK|VN|VNM|HAN|SGN|DE|DEU|FRA|GB|UK|GBR|LHR|"
        r"FR|FRA|CDG|NL|NLD|AMS|CA|CAN|YYZ|YVR|AU|AUS|SYD|MEL|IN|IND|BOM|TR|TUR|IST|RU|RUS|BR|BRA|MX|MEX|PH|PHL|MNL|"
        r"SA|SAU|QA|QAT|IL|ISR)(?![A-Z]))"
    )

    @classmethod
    def _match_seg(cls, seg_txt: str):
        b_reg = None
        b_pos = -1
        for rc, rpat in cls.REG_PATTERNS:
            for m in re.finditer(rpat, seg_txt):
                if m.start() >= b_pos:
                    b_pos = m.start()
                    b_reg = rc
        m_oth = cls.OTHER_COUNTRY_RE.search(seg_txt)
        if m_oth and (b_reg is None or m_oth.start() >= b_pos):
            return "OTHER"
        return b_reg

    @classmethod
    def classify(cls, tag: str) -> str:
        tu = cls.STRIP_WORDS_RE.sub(" ", (tag or "").upper())
        has_transit_arrow = ("->" in tu or "→" in tu)
        if not has_transit_arrow and ("|" in tu or "/" in tu):
            segs = [s.strip() for s in re.split(r"[|/]", tu) if s.strip()]
            for seg in segs:
                if re.fullmatch(r"\d+\.\d+\.\d+\.\d+(?::\d+)?", seg):
                    continue
                seg_reg = cls._match_seg(seg)
                if seg_reg is not None:
                    return seg_reg
            return "OTHER"
        return cls._match_seg(tu) or "OTHER"


class IsolatedProbePlane:
    """Serialized L7 HTTP probe via dedicated loopback `probe-in` (:7895) -> `Probe_Sandbox` (LOCAL-303-07/08)."""

    @staticmethod
    def should_follow_redirects(service_id: str) -> bool:
        sid = str(service_id or "").strip().lower()
        return bool(SERVICE_REDIRECT_POLICY.get(sid, True))

    @staticmethod
    def _decompress_http_bytes(raw_bytes: bytes, headers_map: dict) -> bytes:
        if not raw_bytes:
            return b""
        ce = ""
        for k, v in (headers_map or {}).items():
            if str(k).lower() == "content-encoding":
                ce = str(v or "").lower()
                break
        if "gzip" in ce or raw_bytes[:2] == b"\x1f\x8b":
            try:
                dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
                out = dec.decompress(raw_bytes)
                try:
                    out += dec.flush()
                except zlib.error:
                    pass
                if out:
                    return out
            except zlib.error:
                pass
        elif "deflate" in ce:
            for wbits in (zlib.MAX_WBITS, -zlib.MAX_WBITS):
                try:
                    dec = zlib.decompressobj(wbits)
                    out = dec.decompress(raw_bytes)
                    try:
                        out += dec.flush()
                    except zlib.error:
                        pass
                    if out:
                        return out
                except zlib.error:
                    continue
        return raw_bytes

    @classmethod
    def probe_http(cls, node_tag: str, probe_url: str, timeout_ms: int = 3500,
                   follow_redirects: bool = True, clash_req_fn=None,
                   probe_port: int = PROBE_SANDBOX_PORT) -> dict:
        if not probe_url:
            return {}
        t_start = time.time()
        with PROBE_SANDBOX_LOCK:
            if clash_req_fn and node_tag:
                _sw_res = clash_req_fn(f"/proxies/{PROBE_SANDBOX_OUTBOUND_TAG}", method="PUT", payload={"name": node_tag}, timeout=1.2)
                if isinstance(_sw_res, tuple) and len(_sw_res) >= 1:
                    _sw_code = int(_sw_res[0] or 0)
                    if _sw_code not in (200, 204):
                        return {"ok": False, "delay": 0, "http_status": 0, "status_known": False, "error": f"probe_sandbox_switch_failed:{_sw_code}"}
            proxy_handler = urllib.request.ProxyHandler({
                "http": f"http://127.0.0.1:{int(probe_port)}",
                "https": f"http://127.0.0.1:{int(probe_port)}",
            })
            if follow_redirects:
                class _BoundedRedirect(urllib.request.HTTPRedirectHandler):
                    def __init__(self):
                        self.hops = 0
                    def redirect_request(self, req, fp, code, msg, headers, newurl):
                        self.hops += 1
                        if self.hops > 3:
                            return None
                        return super().redirect_request(req, fp, code, msg, headers, newurl)
                opener = urllib.request.build_opener(proxy_handler, _BoundedRedirect())
            else:
                class _NoRedirect(urllib.request.HTTPRedirectHandler):
                    def redirect_request(self, req, fp, code, msg, headers, newurl):
                        return None
                opener = urllib.request.build_opener(proxy_handler, _NoRedirect())

            req = urllib.request.Request(
                probe_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (compatible; AI-LINK-L7/3.0)",
                    "Accept-Encoding": "gzip, deflate",
                },
            )
            timeout_s = max(1.5, min(10.0, float(timeout_ms) / 1000.0))
            status_code = 0
            headers_map = {}
            body_text = ""
            final_url = probe_url
            try:
                with opener.open(req, timeout=timeout_s) as resp:
                    status_code = int(getattr(resp, "status", 200) or 200)
                    headers_map = {str(k): str(v) for k, v in (resp.headers.items() if resp.headers else [])}
                    final_url = str(getattr(resp, "url", probe_url) or probe_url)
                    try:
                        raw_bytes = resp.read(262144)
                    except http.client.IncompleteRead as ir:
                        raw_bytes = getattr(ir, "partial", b"") or b""
                        if not raw_bytes and status_code <= 0:
                            return {"ok": False, "delay": 0, "http_status": 0, "status_known": False, "error": str(ir)}
                    body_text = cls._decompress_http_bytes(raw_bytes, headers_map).decode("utf-8", errors="ignore")
            except urllib.error.HTTPError as he:
                status_code = int(getattr(he, "code", 0) or 0)
                headers_map = {str(k): str(v) for k, v in (he.headers.items() if he.headers else [])}
                try:
                    raw_err = he.read(262144)
                except http.client.IncompleteRead as ir_e:
                    raw_err = getattr(ir_e, "partial", b"") or b""
                except OSError:
                    raw_err = b""
                body_text = cls._decompress_http_bytes(raw_err, headers_map).decode("utf-8", errors="ignore") if raw_err else ""
            except (OSError, ValueError, TypeError, urllib.error.URLError, http.client.HTTPException) as e:
                return {"ok": False, "delay": 0, "http_status": 0, "status_known": False, "error": str(e)}

            lat_ms = max(1, int((time.time() - t_start) * 1000))
            return {
                "ok": status_code > 0,
                "delay": lat_ms,
                "http_status": status_code,
                "status_known": status_code > 0,
                "headers": headers_map,
                "body": body_text,
                "location": headers_map.get("Location") or headers_map.get("location") or "",
                "final_url": final_url,
                "follow_redirects": bool(follow_redirects),
            }


class PoolSelectionAndHealing:
    """TTL-aware candidate scoring, pre-sorting & bounded unprobed exploration."""

    @staticmethod
    def is_svc_record_fresh(rec_svc: dict, service_id: str, now_ts: int, ttl_s: int = 86400) -> bool:
        if not isinstance(rec_svc, dict):
            return False
        entry = rec_svc.get(service_id)
        if not isinstance(entry, dict) or "ok" not in entry:
            return False
        if "UNVERIFIED" in str(entry.get("reason") or ""):
            return False
        ts = int(entry.get("ts") or entry.get("probe_ts") or 0)
        if ts <= 0:
            return False
        return (int(now_ts) - ts) <= int(ttl_s)


class FailoverCoordinator:
    """Case-insensitive pool lookup & domain-to-L7 target mapping (LOCAL-303-09)."""

    @staticmethod
    def resolve_target_url_from_domains(targets: list) -> str:
        for t in (targets or []):
            dom = str(t or "").strip().lower().split(":")[0]
            if dom in DOMAIN_TO_SERVICE_URL:
                return DOMAIN_TO_SERVICE_URL[dom][1]
            for k_dom, (_, u) in DOMAIN_TO_SERVICE_URL.items():
                if dom.endswith("." + k_dom):
                    return u
        return ""

    @staticmethod
    def is_pool_dead_alert_active(runtime_store: dict, pool_id_hint: str) -> bool:
        if not isinstance(runtime_store, dict) or not pool_id_hint:
            return False
        hint_low = str(pool_id_hint).strip().lower()
        for k, v in runtime_store.items():
            if str(k).strip().lower() == hint_low and isinstance(v, dict):
                if bool(v.get("all_groups_dead_alert")):
                    return True
        return False


__all__ = [
    "AUTOPOOL_MODULE_VERSION",
    "PROBE_SANDBOX_INBOUND_TAG",
    "PROBE_SANDBOX_OUTBOUND_TAG",
    "PROBE_SANDBOX_PORT",
    "PROBE_SANDBOX_LOCK",
    "SERVICE_REDIRECT_POLICY",
    "DOMAIN_TO_SERVICE_URL",
    "RegionClassifier",
    "IsolatedProbePlane",
    "PoolSelectionAndHealing",
    "FailoverCoordinator",
]
