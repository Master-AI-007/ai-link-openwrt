# -*- coding: utf-8 -*-
"""AI-LINK Diagnostic, Sanitization & Pure-Function Submodule (OPT-275-01 / OPT-276-01 / OPT-277-04).

This module isolates pure diagnostic, schema validation, sanitization, adaptive
concurrency, and network posture checks from ai-link-daemon.py to reduce single-file
memory footprint on embedded OpenWrt routers while preserving 100% API compatibility.
"""

from __future__ import annotations

import copy
from contextlib import contextmanager
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
import errno
import hashlib
import secrets
import shutil
import socket
import zlib
import os
import ipaddress
import re
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

DIAG_MODULE_VERSION = "3.0.7"

SENSITIVE_CREDENTIAL_KEYS = (
    "panel_secret",
    "panel_password",
    "token",
    "password",
    "uuid",
    "private_key",
    "short_id",
    "auth_token",
    "secret",
)

RESERVED_SYSTEM_PORTS = {
    22: "SSH",
    53: "dnsmasq DNS",
    80: "uhttpd/LuCI HTTP",
    443: "uhttpd/LuCI HTTPS",
    1053: "sing-box DNS",
    7874: "sing-box DNS",
    7890: "sing-box Mixed Proxy",
    7891: "sing-box Redir",
    7893: "sing-box TProxy",
    9090: "sing-box Clash API",
    9099: "AI-LINK WebUI Panel",
}

LEGACY_BACKUP_FIELD_MAP = {
    "proxy_enabled": ("ops_settings", "enabled"),
    "bypass_mode": ("ops_settings", "entry_bypass"),
    "lan_auth": ("ops_settings", "require_lan_auth"),
    "ipv6_enabled": ("ops_settings", "ipv6_proxy"),
    "dns_mode": ("dns_rewrite", "mode"),
    "nodes_list": ("nodes", None),
    "subs": ("subscriptions", None),
    "shunt_rules": ("shunt", "groups"),
}


def sanitize_singbox_outbound_tag(tag: str, max_bytes: int = 64) -> str:
    """OPT-275-03: UTF-8 safe byte-length truncation guard for sing-box outbound tags."""
    raw = str(tag or "").strip()
    raw = re.sub(r"[\x00-\x1f\x7f]", "", raw)
    enc = raw.encode("utf-8")
    if len(enc) <= max_bytes:
        return raw
    return enc[:max_bytes].decode("utf-8", errors="ignore").rstrip()


def deduplicate_outbound_tags(tags: list[str], max_bytes: int = 64) -> list[str]:
    """OPT-274-06: Deduplicate node tags deterministically while preserving UTF-8 limits."""
    seen: dict[str, int] = {}
    out: list[str] = []
    for raw_tag in tags:
        clean = sanitize_singbox_outbound_tag(raw_tag, max_bytes=max_bytes) or "node"
        if clean not in seen:
            seen[clean] = 1
            out.append(clean)
        else:
            seen[clean] += 1
            suffix = f" #{seen[clean]}"
            stem = sanitize_singbox_outbound_tag(clean, max_bytes=max(8, max_bytes - len(suffix.encode("utf-8"))))
            candidate = f"{stem}{suffix}"
            while candidate in seen:
                seen[clean] += 1
                suffix = f" #{seen[clean]}"
                stem = sanitize_singbox_outbound_tag(clean, max_bytes=max(8, max_bytes - len(suffix.encode("utf-8"))))
                candidate = f"{stem}{suffix}"
            seen[candidate] = 1
            out.append(candidate)
    return out


def score_node_with_sub_priority(delay_ms: float, sub_priority: int = 1) -> float:
    """OPT-275-05: Weight node latency score by subscription priority (lower is better)."""
    base = max(1.0, float(delay_ms or 9999.0))
    prio_bonus = max(0, min(5, int(sub_priority or 1) - 1)) * 15.0
    return round(base + prio_bonus, 2)


def classify_probe_failure_reason(error_text: str = "", http_code: int = 0) -> dict[str, str]:
    """OPT-274-15: Categorize L7 probe failures into human-readable diagnostics."""
    msg = str(error_text or "").lower()
    if http_code in (403, 502, 503):
        return {"category": f"http_{http_code}", "label": f"HTTP {http_code} 拒绝/网关错误"}
    if "tls" in msg or "ssl" in msg or "handshake" in msg or "certificate" in msg:
        return {"category": "tls_handshake", "label": "TLS 握手超时或证书异常"}
    if "timeout" in msg or "timed out" in msg:
        return {"category": "timeout", "label": "TCP/HTTP 连接超时"}
    if "refused" in msg or "unreachable" in msg or "reset" in msg:
        return {"category": "tcp_unreachable", "label": "TCP 不可达或连接被重置"}
    return {"category": "probe_error", "label": "节点探测失败"}


def summarize_backup_redacted_fields(backup_obj: dict | None = None) -> dict[str, Any]:
    """OPT-275-06: List redacted credential fields before backup export/import."""
    obj = backup_obj if isinstance(backup_obj, dict) else {}
    redacted: list[str] = []
    for k in SENSITIVE_CREDENTIAL_KEYS:
        if k in obj or (isinstance(obj.get("ops_settings"), dict) and k in obj["ops_settings"]):
            redacted.append(k)
    return {"ok": True, "redacted_fields": redacted, "has_redacted": len(redacted) > 0}


def redact_sensitive_dict(data: Any, mask: str = "***") -> Any:
    """Recursively redact sensitive credential fields for diagnostic snapshots."""
    if isinstance(data, dict):
        out = {}
        for k, v in data.items():
            kl = str(k).lower()
            if any(sk in kl for sk in ("secret", "password", "private_key", "token")) and isinstance(v, str) and v:
                out[k] = mask
            else:
                out[k] = redact_sensitive_dict(v, mask=mask)
        return out
    if isinstance(data, list):
        return [redact_sensitive_dict(item, mask=mask) for item in data]
    return data


def _parse_semver_tuple(raw_ver: Any) -> tuple[int, int, int]:
    """Parse version string like 'v2.5.1' or '2.7.7' into (major, minor, patch)."""
    s = str(raw_ver or "").strip().lstrip("vV")
    m = re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?", s)
    if not m:
        return (0, 0, 0)
    return (int(m.group(1) or 0), int(m.group(2) or 0), int(m.group(3) or 0))


def validate_and_migrate_backup_schema(
    backup_data: dict[str, Any] | None,
    target_version: str = DIAG_MODULE_VERSION,
) -> dict[str, Any]:
    """OPT-277-08: Validate backup JSON schema_version and migrate pre-v2.6.0 backups safely."""
    if not isinstance(backup_data, dict):
        return {
            "ok": False,
            "error": "invalid_backup_json",
            "schema_version": "0.0.0",
            "migrated": False,
            "migration_changes": [],
            "data": {},
        }

    migrated_obj = copy.deepcopy(backup_data)
    raw_ver = migrated_obj.get("schema_version") or migrated_obj.get("version") or migrated_obj.get("app_version") or ""
    ver_tuple = _parse_semver_tuple(raw_ver)
    changes: list[str] = []
    needs_migration = (ver_tuple == (0, 0, 0)) or (ver_tuple < (2, 6, 0))

    if needs_migration:
        src_ver = str(raw_ver).strip() or "legacy(<2.6.0)"
        for old_key, (dst_section, dst_key) in LEGACY_BACKUP_FIELD_MAP.items():
            if old_key in migrated_obj:
                val = migrated_obj.pop(old_key)
                if dst_key is None:
                    if dst_section not in migrated_obj:
                        migrated_obj[dst_section] = val
                        changes.append(f"迁移顶层字段 {old_key} -> {dst_section}")
                else:
                    sec = migrated_obj.setdefault(dst_section, {})
                    if isinstance(sec, dict) and dst_key not in sec:
                        sec[dst_key] = val
                        changes.append(f"迁移字段 {old_key} -> {dst_section}.{dst_key}")

        ops = migrated_obj.get("ops_settings")
        if isinstance(ops, dict):
            if "require_lan_auth" not in ops:
                ops["require_lan_auth"] = True
                changes.append("补齐安全默认字段 ops_settings.require_lan_auth=true")
            if "topology_mode" not in ops:
                ops["topology_mode"] = "auto"
                changes.append("补齐默认字段 ops_settings.topology_mode=auto")

        shunt = migrated_obj.get("shunt")
        if isinstance(shunt, dict) and isinstance(shunt.get("groups"), list):
            for grp in shunt["groups"]:
                if isinstance(grp, dict) and "shunt_mode" not in grp:
                    st = str(grp.get("strategy") or "").lower()
                    grp["shunt_mode"] = "direct" if st == "direct" else ("manual" if st == "manual" else "auto")
                    changes.append(f"补齐分流组 {grp.get('id', '?')} 的 shunt_mode={grp['shunt_mode']}")

        migrated_obj["schema_version"] = target_version
        migrated_obj["migrated_from"] = src_ver
        if not changes:
            changes.append(f"升级 schema_version: {src_ver} -> {target_version}")
        return {
            "ok": True,
            "schema_version": target_version,
            "source_version": src_ver,
            "migrated": True,
            "migration_changes": changes,
            "data": migrated_obj,
        }

    norm_ver = f"{ver_tuple[0]}.{ver_tuple[1]}.{ver_tuple[2]}"
    migrated_obj.setdefault("schema_version", norm_ver)
    return {
        "ok": True,
        "schema_version": norm_ver,
        "source_version": norm_ver,
        "migrated": False,
        "migration_changes": [],
        "data": migrated_obj,
    }


def diagnose_auto_pool_scope_sources(
    pool_cfg: dict[str, Any] | None,
    subscriptions: list[dict[str, Any]] | None,
    nodes: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """OPT-277-02: Detect deleted or empty subscription sources in auto-node pool scope_sources."""
    pool = pool_cfg if isinstance(pool_cfg, dict) else {}
    subs = [s for s in (subscriptions or []) if isinstance(s, dict)]
    node_list = [n for n in (nodes or []) if isinstance(n, dict)]

    raw_sources = pool.get("scope_sources")
    if not isinstance(raw_sources, list) or not raw_sources:
        return {
            "ok": True,
            "scope_sources_empty": False,
            "missing_sources": [],
            "empty_sources": [],
            "matched_node_count": len(node_list),
            "empty_reason": "",
        }

    if "ALL" in raw_sources:
        return {
            "ok": True,
            "scope_sources_empty": False,
            "missing_sources": [],
            "empty_sources": [],
            "matched_node_count": len(node_list),
            "empty_reason": "",
        }

    sub_by_id = {str(s.get("id") or ""): s for s in subs if s.get("id")}
    sub_by_name = {str(s.get("name") or ""): s for s in subs if s.get("name")}

    missing_sources: list[str] = []
    empty_sources: list[str] = []
    matched_nodes = 0

    for src in raw_sources:
        s_key = str(src or "").strip()
        if not s_key:
            continue
        if s_key == "custom":
            custom_cnt = sum(
                1 for n in node_list
                if str(n.get("source") or n.get("sub_id") or "").lower() in ("custom", "manual", "")
            )
            matched_nodes += custom_cnt
            if custom_cnt == 0:
                empty_sources.append("custom")
            continue

        sub_obj = sub_by_id.get(s_key) or sub_by_name.get(s_key)
        if not sub_obj:
            missing_sources.append(s_key)
            continue

        sid = str(sub_obj.get("id") or "")
        sname = str(sub_obj.get("name") or "")
        cnt = sum(
            1 for n in node_list
            if str(n.get("_sub_id") or n.get("sub_id") or "") == sid
            or (sname and str(n.get("sub_name") or "") == sname)
        )
        matched_nodes += cnt
        if cnt == 0:
            empty_sources.append(sname or sid)

    is_empty = bool((missing_sources or empty_sources) and matched_nodes == 0)
    reason = ""
    if is_empty:
        if missing_sources and empty_sources:
            reason = f"所选订阅源已不存在或为空（缺失: {', '.join(missing_sources)}；空节点: {', '.join(empty_sources)}）"
        elif missing_sources:
            reason = f"所选订阅源已不存在（{', '.join(missing_sources)}），请重新选择订阅"
        else:
            reason = f"所选订阅源节点数为 0（{', '.join(empty_sources)}），请更新或重选订阅"

    return {
        "ok": not is_empty,
        "scope_sources_empty": is_empty,
        "missing_sources": missing_sources,
        "empty_sources": empty_sources,
        "matched_node_count": matched_nodes,
        "empty_reason": reason,
    }


def get_adaptive_probe_concurrency(
    requested_workers: int | None = None,
    cpu_count: int | None = None,
) -> int:
    """OPT-277-06: Scale probe concurrency safely by router CPU cores to avoid UI lag."""
    cores = cpu_count if isinstance(cpu_count, int) and cpu_count > 0 else (os.cpu_count() or 2)
    if cores <= 1:
        cap = 2
    elif cores == 2:
        cap = 4
    elif cores <= 4:
        cap = 6
    else:
        cap = 8

    if isinstance(requested_workers, int) and requested_workers > 0:
        return max(1, min(requested_workers, cap))
    return cap


def flush_dns_caches_atomic(
    reason: str = "dns_mode_switch",
    run_cmd=None,
    state_dir: Path | None = None,
) -> dict[str, Any]:
    """OPT-277-05: Atomically flush dnsmasq and local DNS caches on mode/upstream switch."""
    t0 = time.monotonic()
    actions: list[str] = []
    errors: list[str] = []
    exec_fn = run_cmd or subprocess.run

    try:
        res = exec_fn(["killall", "-HUP", "dnsmasq"], capture_output=True, timeout=2)
        rc = getattr(res, "returncode", 0)
        actions.append(f"dnsmasq_sighup(rc={rc})")
    except FileNotFoundError:
        actions.append("dnsmasq_sighup(skipped_not_installed)")
    except (OSError, subprocess.SubprocessError) as exc:
        errors.append(f"dnsmasq_sighup:{exc}")

    if state_dir is not None:
        try:
            cache_file = Path(state_dir) / "dns_cache_epoch.json"
            payload = {"reason": str(reason), "flushed_at": int(time.time())}
            tmp_file = Path(state_dir) / f".dns_cache_epoch.{os.getpid()}.tmp"
            tmp_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_file, cache_file)
            actions.append("dns_cache_epoch_updated")
        except OSError as exc:
            errors.append(f"epoch_write:{exc}")

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 2)
    return {
        "ok": len(errors) == 0,
        "reason": str(reason),
        "actions": actions,
        "errors": errors,
        "elapsed_ms": elapsed_ms,
    }


def _read_proc_net_ports(proto: str = "tcp") -> set[int]:
    """Read active listening ports from /proc/net/{tcp,tcp6,udp,udp6}."""
    ports: set[int] = set()
    files = ("/proc/net/udp", "/proc/net/udp6") if proto == "udp" else ("/proc/net/tcp", "/proc/net/tcp6")
    for fp in files:
        p = Path(fp)
        if not p.is_file():
            continue
        try:
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines()[1:]:
                parts = line.strip().split()
                if len(parts) < 4:
                    continue
                local_addr, st_hex = parts[1], parts[3]
                if proto == "tcp" and st_hex != "0A":
                    continue
                if ":" in local_addr:
                    port_hex = local_addr.rsplit(":", 1)[1]
                    ports.add(int(port_hex, 16))
        except (OSError, ValueError):
            continue
    return ports


def check_homelink_port_conflict_summary(
    nodes: list[dict[str, Any]] | None,
    panel_port: int = 9099,
    live_tcp_ports: set[int] | None = None,
    live_udp_ports: set[int] | None = None,
) -> dict[str, Any]:
    """OPT-277-07: Real-time port conflict audit for HomeLink nodes vs panel/LuCI/live sockets."""
    hl_nodes = [n for n in (nodes or []) if isinstance(n, dict)]
    reserved = dict(RESERVED_SYSTEM_PORTS)
    reserved[int(panel_port or 9099)] = "AI-LINK Web 面板"
    reserved[80] = "uhttpd/LuCI HTTP"
    reserved[443] = "uhttpd/LuCI HTTPS"

    tcp_ports = live_tcp_ports if live_tcp_ports is not None else _read_proc_net_ports("tcp")
    udp_ports = live_udp_ports if live_udp_ports is not None else _read_proc_net_ports("udp")

    conflicts: list[dict[str, Any]] = []
    seen_ports: dict[int, str] = {}

    for n in hl_nodes:
        nid = str(n.get("id") or "")
        name = str(n.get("name") or nid or "HomeLink")
        proto = str(n.get("protocol") or "vless-reality").lower()
        try:
            lport = int(n.get("listen_port", 0) or 0)
        except (ValueError, TypeError):
            conflicts.append({"id": nid, "name": name, "port": n.get("listen_port"), "reason": "端口格式非法"})
            continue

        if lport < 1024 or lport > 65535:
            conflicts.append({"id": nid, "name": name, "port": lport, "reason": f"端口 {lport} 超出 1024-65535 安全范围"})
            continue

        if lport in reserved:
            conflicts.append({"id": nid, "name": name, "port": lport, "reason": f"与系统/面板端口冲突 ({reserved[lport]})"})
            continue

        if lport in seen_ports:
            conflicts.append({"id": nid, "name": name, "port": lport, "reason": f"与回家节点「{seen_ports[lport]}」端口重复"})
            continue
        seen_ports[lport] = name

        l4 = "udp" if ("hy" in proto or "tuic" in proto or "wg" in proto) else "tcp"
        active_set = udp_ports if l4 == "udp" else tcp_ports
        if not n.get("enabled", True) and lport in active_set:
            conflicts.append({"id": nid, "name": name, "port": lport, "reason": f"端口 {lport}/{l4.upper()} 已被其他进程占用"})

    return {
        "ok": len(conflicts) == 0,
        "checked_count": len(hl_nodes),
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
    }


def check_bypass_ipv6_ra_ndp_conflict(
    ops: dict[str, Any] | None = None,
    dhcp_cfg_text: str | None = None,
) -> dict[str, Any]:
    """OPT-277-10: Detect IPv6 RA / NDP relay conflicts in single-arm bypass mode."""
    cfg = ops if isinstance(ops, dict) else {}
    ipv6_on = bool(cfg.get("ipv6_proxy", False))
    topo = str(cfg.get("topology_mode") or "auto").lower()

    if not ipv6_on or topo not in ("bypass", "onearm"):
        return {
            "ok": True,
            "checked": False,
            "has_conflict": False,
            "topology_mode": topo,
            "ipv6_proxy": ipv6_on,
            "ra_mode": "",
            "ndp_mode": "",
            "message": "",
        }

    raw_dhcp = dhcp_cfg_text
    if raw_dhcp is None:
        dhcp_path = Path("/etc/config/dhcp")
        raw_dhcp = dhcp_path.read_text(encoding="utf-8", errors="ignore") if dhcp_path.is_file() else ""

    ra_m = re.search(r"option\s+ra\s+['\"]?(\w+)['\"]?", raw_dhcp)
    ndp_m = re.search(r"option\s+ndp\s+['\"]?(\w+)['\"]?", raw_dhcp)
    dhcpv6_m = re.search(r"option\s+dhcpv6\s+['\"]?(\w+)['\"]?", raw_dhcp)

    ra_mode = ra_m.group(1).lower() if ra_m else ""
    ndp_mode = ndp_m.group(1).lower() if ndp_m else ""
    dhcpv6_mode = dhcpv6_m.group(1).lower() if dhcpv6_m else ""

    conflicts: list[str] = []
    if ra_mode in ("server", "hybrid"):
        conflicts.append(f"ra='{ra_mode}'")
    if ndp_mode in ("relay", "hybrid"):
        conflicts.append(f"ndp='{ndp_mode}'")
    if dhcpv6_mode in ("server", "hybrid"):
        conflicts.append(f"dhcpv6='{dhcpv6_mode}'")

    has_conflict = len(conflicts) > 0
    if has_conflict:
        msg = (
            f"旁路由单臂模式下检测到本机 LAN 开启了 IPv6 通告/中继 ({', '.join(conflicts)})，"
            "请核对主路由 RA 通告是否冲突，避免下发本机为重复 IPv6 默认网关。"
        )
    else:
        msg = "旁路由 IPv6 RA/NDP 配置未发现与主路由冲突；请确认主路由 RA 是否将本机通告为 IPv6 网关。"

    return {
        "ok": not has_conflict,
        "checked": True,
        "has_conflict": has_conflict,
        "topology_mode": topo,
        "ipv6_proxy": ipv6_on,
        "ra_mode": ra_mode,
        "ndp_mode": ndp_mode,
        "dhcpv6_mode": dhcpv6_mode,
        "message": msg,
    }


def check_storage_headroom_pure(target_dir: Path, min_free_mb: int = 16) -> dict[str, Any]:
    """Pure storage headroom check for flash / overlay safety."""
    p = Path(target_dir)
    probe_path = p if p.exists() else p.parent
    try:
        st = os.statvfs(str(probe_path))
        free_mb = round((st.f_bavail * st.f_frsize) / (1024 * 1024), 2)
    except OSError:
        free_mb = -1.0
    return {
        "ok": free_mb < 0 or free_mb >= float(min_free_mb),
        "free_mb": free_mb,
        "min_free_mb": min_free_mb,
        "path": str(probe_path),
    }


def is_port_listening_local(port: int, host: str = "127.0.0.1", timeout_s: float = 0.25) -> bool:
    """Lightweight TCP port check without spawning external processes."""
    try:
        with socket.create_connection((host, int(port)), timeout=timeout_s):
            return True
    except OSError:
        return False


def build_diag_module_manifest() -> dict[str, Any]:
    """Return manifest of all exported pure diagnostic functions in ailink_diag."""
    return {
        "module": "ailink_diag",
        "version": DIAG_MODULE_VERSION,
        "functions": [
            "sanitize_singbox_outbound_tag",
            "deduplicate_outbound_tags",
            "score_node_with_sub_priority",
            "classify_probe_failure_reason",
            "summarize_backup_redacted_fields",
            "redact_sensitive_dict",
            "validate_and_migrate_backup_schema",
            "diagnose_auto_pool_scope_sources",
            "get_adaptive_probe_concurrency",
            "flush_dns_caches_atomic",
            "check_homelink_port_conflict_summary",
            "check_bypass_ipv6_ra_ndp_conflict",
            "check_storage_headroom_pure",
            "is_port_listening_local",
            "parse_and_validate_bulk_shunt_rules",
            "compute_subscription_usage_summary",
            "compute_next_schedule_preview",
            "check_bypass_multi_subnet_forwarding",
        ],
    }


def parse_and_validate_bulk_shunt_rules(raw_text: str, fmt: str = "auto") -> dict[str, Any]:
    """OPT-278-01: Parse and validate bulk shunt rules from JSON or plain domain/CIDR lines."""
    text = str(raw_text or "").strip()
    if not text:
        return {"ok": False, "error": "empty_input", "domains": [], "ip_cidrs": [], "invalid": []}

    domains: list[str] = []
    ip_cidrs: list[str] = []
    invalid: list[str] = []
    candidates: list[str] = []

    if fmt == "json" or (fmt == "auto" and text.startswith("{")):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                candidates.extend(str(x) for x in (obj.get("domains") or []))
                candidates.extend(str(x) for x in (obj.get("ip_cidrs") or []))
            elif isinstance(obj, list):
                candidates.extend(str(x) for x in obj)
        except ValueError as exc:
            return {"ok": False, "error": f"invalid_json:{exc}", "domains": [], "ip_cidrs": [], "invalid": [text[:64]]}
    else:
        for line in text.splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            candidates.append(s)

    dom_re = re.compile(r"^[a-zA-Z0-9*._-]+\.[a-zA-Z]{2,}$")
    cidr_re = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?$|^[0-9a-fA-F:]+(?:/\d{1,3})?$")
    for item in candidates:
        s = item.strip()
        if cidr_re.match(s) and ("." in s or ":" in s):
            if s not in ip_cidrs:
                ip_cidrs.append(s)
        elif dom_re.match(s) and " " not in s:
            if s not in domains:
                domains.append(s)
        else:
            invalid.append(s)

    return {
        "ok": len(invalid) == 0 and (len(domains) > 0 or len(ip_cidrs) > 0),
        "domains": domains,
        "ip_cidrs": ip_cidrs,
        "invalid": invalid,
        "total_valid": len(domains) + len(ip_cidrs),
    }


def compute_subscription_usage_summary(sub_obj: dict[str, Any] | None, now_ts: int | None = None) -> dict[str, Any]:
    """OPT-278-03: Compute remaining traffic percentage and expiration countdown days."""
    s = sub_obj if isinstance(sub_obj, dict) else {}
    now = int(now_ts if now_ts is not None else time.time())
    up = max(0, int(s.get("upload") or 0))
    down = max(0, int(s.get("download") or 0))
    total = max(0, int(s.get("total") or 0))
    expire = int(s.get("expire") or 0)

    used = up + down
    rem_pct = round(max(0.0, min(100.0, ((total - used) / total) * 100.0)), 1) if total > 0 else None
    days_left = max(0, int((expire - now) // 86400)) if expire > 0 else None
    return {
        "has_quota": total > 0,
        "used_bytes": used,
        "total_bytes": total,
        "remaining_pct": rem_pct,
        "expire_ts": expire,
        "days_left": days_left,
    }


def compute_next_schedule_preview(
    interval_hours: float = 6.0,
    last_run_ts: int = 0,
    now_ts: int | None = None,
) -> dict[str, Any]:
    """OPT-278-09: Preview next scheduled execution timestamp based on system clock."""
    now = int(now_ts if now_ts is not None else time.time())
    iv_s = max(60, int(float(interval_hours or 6.0) * 3600))
    base = int(last_run_ts or 0) if int(last_run_ts or 0) > 0 else now
    next_ts = base + iv_s
    while next_ts <= now:
        next_ts += iv_s
    return {
        "interval_hours": float(interval_hours or 6.0),
        "last_run_ts": int(last_run_ts or 0),
        "next_run_ts": next_ts,
        "in_seconds": max(0, next_ts - now),
        "ntp_synced": now >= 1700000000,
    }


def check_bypass_multi_subnet_forwarding(
    ops: dict[str, Any] | None = None,
    network_cfg_text: str | None = None,
) -> dict[str, Any]:
    """OPT-278-10: Detect multi-VLAN/Guest LAN interfaces in single-arm bypass mode."""
    cfg = ops if isinstance(ops, dict) else {}
    topo = str(cfg.get("topology_mode") or "auto").lower()
    if topo not in ("bypass", "onearm"):
        return {"ok": True, "checked": False, "multi_subnet": False, "subnets": [], "message": ""}

    raw_net = network_cfg_text
    if raw_net is None:
        net_p = Path("/etc/config/network")
        raw_net = net_p.read_text(encoding="utf-8", errors="ignore") if net_p.is_file() else ""

    ifaces = re.findall(r"config\s+interface\s+['\"]?([a-zA-Z0-9_]+)['\"]?", raw_net)
    lan_like = [i for i in ifaces if i.lower() not in ("loopback", "wan", "wan6")]
    multi = len(lan_like) > 1
    msg = (
        f"旁路由单臂模式下检测到多个局域网/Guest 子网接口 ({', '.join(lan_like)})，请核对防火墙区域转发（Forwarding）策略以确保跨网段放行。"
        if multi else ""
    )
    return {
        "ok": True,
        "checked": True,
        "multi_subnet": multi,
        "subnets": lan_like,
        "message": msg,
    }


# ---------------------------------------------------------------------------
# v2.7.9 (r54) OPT-279-01 .. OPT-279-10 Pure Diagnostic & Helper Functions
# ---------------------------------------------------------------------------
_SHUNT_UNDO_MEM_SNAPSHOT: dict[str, Any] = {"ts": 0.0, "shunt": None, "reason": ""}


def save_shunt_undo_snapshot(shunt_data: dict[str, Any], reason: str = "manual_change", now_ts: float | None = None) -> dict[str, Any]:
    """OPT-279-01: Save an in-memory 30s TTL undo snapshot before bulk/reset shunt changes."""
    import copy
    now = float(now_ts if now_ts is not None else time.time())
    _SHUNT_UNDO_MEM_SNAPSHOT["ts"] = now
    _SHUNT_UNDO_MEM_SNAPSHOT["shunt"] = copy.deepcopy(shunt_data) if isinstance(shunt_data, dict) else {}
    _SHUNT_UNDO_MEM_SNAPSHOT["reason"] = str(reason or "manual_change")
    return {"ok": True, "ts": now, "ttl_s": 30, "reason": _SHUNT_UNDO_MEM_SNAPSHOT["reason"]}


def restore_shunt_undo_snapshot(now_ts: float | None = None, ttl_s: float = 30.0) -> dict[str, Any]:
    """OPT-279-01: Restore the shunt snapshot if within the 30s undo window."""
    import copy
    now = float(now_ts if now_ts is not None else time.time())
    snap_ts = float(_SHUNT_UNDO_MEM_SNAPSHOT.get("ts") or 0.0)
    snap_data = _SHUNT_UNDO_MEM_SNAPSHOT.get("shunt")
    if not isinstance(snap_data, dict) or snap_ts <= 0:
        return {"ok": False, "error": "no_snapshot", "message": "暂无可撤销的分流规则快照"}
    age = now - snap_ts
    if age > float(ttl_s):
        return {"ok": False, "error": "snapshot_expired", "age_s": round(age, 1), "message": "分流规则撤销窗口（30秒）已过期"}
    restored = copy.deepcopy(snap_data)
    _SHUNT_UNDO_MEM_SNAPSHOT["ts"] = 0.0
    _SHUNT_UNDO_MEM_SNAPSHOT["shunt"] = None
    return {"ok": True, "age_s": round(age, 1), "shunt": restored, "reason": _SHUNT_UNDO_MEM_SNAPSHOT.get("reason", "")}


def evaluate_custom_doh_fallback(
    consecutive_timeouts: int = 0,
    custom_doh_url: str = "",
    threshold: int = 3,
) -> dict[str, Any]:
    """OPT-279-02: Trigger temporary fallback to trusted domestic DNS after >=3 custom DoH timeouts."""
    cnt = max(0, int(consecutive_timeouts or 0))
    active = bool(custom_doh_url and cnt >= int(threshold))
    fallback_dns = ["223.5.5.5", "119.29.29.29"] if active else []
    msg = (
        f"自定义 DoH 上游 ({custom_doh_url}) 连续 {cnt} 次解析超时，已临时降级至国内可信 DNS (223.5.5.5) 防断网。"
        if active else ""
    )
    return {
        "ok": True,
        "fallback_active": active,
        "consecutive_timeouts": cnt,
        "threshold": int(threshold),
        "custom_doh_url": str(custom_doh_url or ""),
        "fallback_dns": fallback_dns,
        "message": msg,
    }


def compute_node_jitter_stats(sparkline: list[dict[str, Any]] | None) -> dict[str, Any]:
    """OPT-279-03: Compute latency jitter (max - min) and avg over the latest 5 valid probe samples."""
    pts = [
        int(x.get("delay_ms"))
        for x in (sparkline or [])
        if isinstance(x, dict) and x.get("ok") and isinstance(x.get("delay_ms"), (int, float)) and int(x.get("delay_ms")) > 0
    ]
    recent = pts[-5:]
    if not recent:
        return {"samples": 0, "jitter_ms": 0, "avg_ms": 0, "min_ms": 0, "max_ms": 0, "high_jitter": False}
    mn, mx = min(recent), max(recent)
    jitter = mx - mn
    avg = round(sum(recent) / len(recent))
    return {
        "samples": len(recent),
        "jitter_ms": jitter,
        "avg_ms": avg,
        "min_ms": mn,
        "max_ms": mx,
        "high_jitter": jitter >= 80,
    }


def summarize_homelink_clients(peers: list[dict[str, Any]] | None, now_ts: int | None = None) -> dict[str, Any]:
    """OPT-279-04: Summarize online HomeLink remote clients and latest handshake timestamp."""
    now = int(now_ts if now_ts is not None else time.time())
    items = peers if isinstance(peers, list) else []
    online = []
    latest_hs = 0
    for p in items:
        if not isinstance(p, dict):
            continue
        hs = int(p.get("latest_handshake_ts") or p.get("last_handshake") or 0)
        is_on = bool(p.get("online")) or (hs > 0 and (now - hs) <= 180)
        if hs > latest_hs:
            latest_hs = hs
        if is_on:
            online.append({
                "name": str(p.get("name") or p.get("id") or "Remote-Peer"),
                "ip": str(p.get("ip") or ""),
                "latest_handshake_ts": hs,
            })
    return {
        "online_count": len(online),
        "total_peers": len(items),
        "latest_handshake_ts": latest_hs,
        "clients": online,
    }


def check_disk_quota_warning(
    paths: list[str] | None = None,
    threshold_pct: float = 85.0,
    usage_override: dict[str, float] | None = None,
) -> dict[str, Any]:
    """OPT-279-05: Warn when /etc/ai-link or /var/run/ai-link disk usage exceeds threshold_pct (default 85%)."""
    import shutil
    check_paths = paths or ["/etc/ai-link", "/var/run/ai-link"]
    warnings = []
    details = {}
    for p in check_paths:
        if isinstance(usage_override, dict) and p in usage_override:
            pct = float(usage_override[p])
        else:
            target = Path(p)
            probe = target if target.exists() else Path("/tmp")
            try:
                du = shutil.disk_usage(str(probe))
                pct = round((du.used / du.total) * 100.0, 1) if du.total > 0 else 0.0
            except OSError:
                pct = 0.0
        details[p] = pct
        if pct >= float(threshold_pct):
            warnings.append(f"{p} 磁盘使用率已达 {pct:.1f}%（>= {threshold_pct:.0f}%），建议清理旧 .srs 缓存或缩减日志。")
    return {
        "ok": len(warnings) == 0,
        "warning_active": len(warnings) > 0,
        "threshold_pct": float(threshold_pct),
        "usage_pct_by_path": details,
        "messages": warnings,
    }


def detect_flow_offloading_conflict(
    firewall_conf_text: str | None = None,
    data_plane_mode: str = "tproxy_redirect",
) -> dict[str, Any]:
    """OPT-279-06: Detect hardware/software flow_offloading or shortcut_fe conflicts with TProxy."""
    raw = firewall_conf_text
    if raw is None:
        fw_p = Path("/etc/config/firewall")
        raw = fw_p.read_text(encoding="utf-8", errors="ignore") if fw_p.is_file() else ""
    flow_on = bool(re.search(r"option\s+flow_offloading(_hw)?\s+[\x27\x22]?1[\x27\x22]?", raw))
    sfe_on = bool(re.search(r"(shortcut_fe|sfe)", raw, re.IGNORECASE)) and bool(re.search(r"[\x27\x22]?1[\x27\x22]?", raw))
    tproxy_active = "tproxy" in str(data_plane_mode or "tproxy_redirect").lower()
    conflict = (flow_on or sfe_on) and tproxy_active
    msg = (
        "检测到防火墙开启了硬件/软件流加速 (flow_offloading / SFE)，可能绕过 TProxy 透明代理导致分流失效，建议关闭流加速或切换全量 TUN 模式。"
        if conflict else ""
    )
    return {
        "ok": not conflict,
        "conflict": conflict,
        "flow_offloading": flow_on,
        "shortcut_fe": sfe_on,
        "data_plane_mode": str(data_plane_mode or ""),
        "message": msg,
    }


def format_watchdog_recovery_event(
    reason: str = "core_exit",
    downtime_s: float = 0.0,
    recovered_node: str = "",
    ts: int | None = None,
) -> dict[str, Any]:
    """OPT-279-08: Format structured watchdog self-healing recovery event for the notification center."""
    now = int(ts if ts is not None else time.time())
    dt = round(max(0.0, float(downtime_s or 0.0)), 1)
    node_str = str(recovered_node or "自动节点")
    rsn_str = str(reason or "core_exit")
    return {
        "ts": now,
        "reason": rsn_str,
        "downtime_s": dt,
        "recovered_node": node_str,
        "summary": f"看门狗自愈完成：原因={rsn_str}，中断时长={dt}s，当前恢复出口={node_str}",
    }


def detect_upstream_gateway_mac_change(
    current_gw_ip: str = "",
    current_gw_mac: str = "",
    saved_gw_mac: str = "",
) -> dict[str, Any]:
    """OPT-279-10: Detect upstream main-router gateway MAC address changes in bypass/onearm mode."""
    cur = str(current_gw_mac or "").strip().lower()
    prev = str(saved_gw_mac or "").strip().lower()
    changed = bool(cur and prev and cur != prev)
    msg = (
        f"检测到上游主路由 ({current_gw_ip or 'gateway'}) MAC 地址从 {prev} 变更为 {cur}，如遇断网请刷新 ARP 缓存并核对旁路由网关配置。"
        if changed else ""
    )
    return {
        "ok": not changed,
        "changed": changed,
        "gateway_ip": str(current_gw_ip or ""),
        "current_mac": cur,
        "saved_mac": prev,
        "message": msg,
    }


# ---------------------------------------------------------------------------
# v2.8.0 (r55) OPT-280-01 .. OPT-280-10 Pure Diagnostic & Helper Functions
# ---------------------------------------------------------------------------
def export_shunt_to_singbox_route_rules(shunt_data: dict[str, Any] | None) -> dict[str, Any]:
    """OPT-280-01: Export 5x3 shunt groups into native sing-box route.rules JSON snippet."""
    groups = (shunt_data or {}).get("groups") if isinstance(shunt_data, dict) else []
    rules = []
    for g in (groups or []):
        if not isinstance(g, dict):
            continue
        gid = str(g.get("id") or g.get("name") or "").strip()
        if not gid:
            continue
        outbound = f"Shunt_{gid}" if not gid.startswith("Shunt_") else gid
        domains = [str(d).strip() for d in (g.get("domains") or []) if str(d).strip()]
        cidrs = [str(c).strip() for c in (g.get("ip_cidr") or []) if str(c).strip()]
        rule: dict[str, Any] = {"outbound": outbound}
        if domains:
            rule["domain_suffix"] = domains[:50]
        if cidrs:
            rule["ip_cidr"] = cidrs[:50]
        if len(rule) > 1:
            rules.append(rule)
    return {"ok": True, "count": len(rules), "route": {"rules": rules}}


def build_dns_ecs_privacy_patch(ecs_strip_enabled: bool = True) -> dict[str, Any]:
    """OPT-280-02: Build EDNS0 Client Subnet (ECS) stripping privacy config."""
    strip = bool(ecs_strip_enabled)
    return {
        "ok": True,
        "ecs_strip_enabled": strip,
        "client_subnet": "0.0.0.0/0" if strip else "",
        "privacy_mode": "strict_no_ecs" if strip else "default",
    }


def compute_node_cooldown_progress(member: dict[str, Any] | None, now_ts: int | None = None, total_cooldown_s: int = 3600) -> dict[str, Any]:
    """OPT-280-03: Compute remaining failover cooldown seconds & progress percentage for UI."""
    now = int(now_ts if now_ts is not None else time.time())
    m = member if isinstance(member, dict) else {}
    until = int(m.get("rate_limited_until") or m.get("quarantine_until") or 0)
    rem = max(0, until - now)
    tot = max(1, int(total_cooldown_s))
    pct = min(100.0, round(((tot - rem) / tot) * 100.0, 1)) if rem > 0 else 100.0
    return {
        "in_cooldown": rem > 0,
        "remaining_s": rem,
        "progress_pct": pct,
        "manual_reset_available": rem > 0,
    }


_DISK_PEAK_HISTORY: dict[str, float] = {}


def record_disk_peak_usage(usage_by_path: dict[str, float] | None) -> dict[str, Any]:
    """OPT-280-05: Track 7-day peak disk usage percentages across monitored paths."""
    for k, v in (usage_by_path or {}).items():
        try:
            fv = round(float(v), 1)
        except (TypeError, ValueError):
            continue
        if fv > _DISK_PEAK_HISTORY.get(str(k), 0.0):
            _DISK_PEAK_HISTORY[str(k)] = fv
    return {"ok": True, "peaks": dict(_DISK_PEAK_HISTORY)}


def get_vpn_bypass_interfaces(net_devs: list[str] | None = None) -> dict[str, Any]:
    """OPT-280-06: Identify WireGuard/Tailscale virtual interfaces to whitelist from TProxy."""
    if net_devs is None:
        net_devs = []
        sys_net = Path("/sys/class/net")
        if sys_net.is_dir():
            net_devs = [p.name for p in sys_net.iterdir()]
    matched = [
        d for d in net_devs
        if d != "ailink0" and (d.startswith("wg") or d.startswith("tailscale") or d.startswith("tun"))
    ]
    return {"ok": True, "interfaces": sorted(matched), "count": len(matched)}


def verify_ipk_conffiles_preservation(makefile_text: str | None = None) -> dict[str, Any]:
    """OPT-280-07: Verify Makefile defines Package/*/conffiles for /etc/ai-link config preservation."""
    txt = makefile_text or ""
    has_conf = ("conffiles" in txt) and ("/etc/ai-link" in txt or "/etc/config/ai-link" in txt)
    return {"ok": has_conf, "has_conffiles": has_conf}


def evaluate_bypass_boot_grace(uptime_s: float = 0.0, gw_reachable: bool = False, grace_s: float = 30.0) -> dict[str, Any]:
    """OPT-280-10: Suppress false-positive upstream gateway offline alerts during cold-boot grace period (<=30s)."""
    up = max(0.0, float(uptime_s or 0.0))
    suppress = (not gw_reachable) and (up <= float(grace_s))
    return {
        "ok": True,
        "uptime_s": round(up, 1),
        "gw_reachable": bool(gw_reachable),
        "suppress_offline_alert": suppress,
        "status": "boot_grace_waiting" if suppress else ("online" if gw_reachable else "offline"),
    }


# ---------------------------------------------------------------------------
# v2.8.1 (r56) OPT-281-01 .. OPT-281-10 Pure Diagnostic & Helper Functions
# ---------------------------------------------------------------------------
def reorder_shunt_group_rules(groups: list[dict[str, Any]] | None, group_id: str, direction: str = "up") -> dict[str, Any]:
    """OPT-281-01: Move a shunt group rule up or down in priority order."""
    items = list(groups) if isinstance(groups, list) else []
    idx = next((i for i, g in enumerate(items) if isinstance(g, dict) and str(g.get("id") or "") == str(group_id)), -1)
    if idx < 0:
        return {"ok": False, "error": "group_not_found", "groups": items}
    d = str(direction or "up").lower()
    new_idx = idx - 1 if d == "up" else idx + 1
    if new_idx < 0 or new_idx >= len(items):
        return {"ok": True, "moved": False, "index": idx, "groups": items}
    items[idx], items[new_idx] = items[new_idx], items[idx]
    return {"ok": True, "moved": True, "index": new_idx, "groups": items}


def compute_dns_dual_track_latency_stats(samples: dict[str, list[float | int]] | None = None) -> dict[str, Any]:
    """OPT-281-02: Compute P50/P95 latency distribution for domestic vs overseas DNS tracks."""
    src = samples if isinstance(samples, dict) else {}
    def _pct(vals: list[float | int]) -> dict[str, Any]:
        arr = sorted(float(x) for x in (vals or []) if isinstance(x, (int, float)) and float(x) >= 0)
        if not arr:
            return {"count": 0, "p50_ms": 0.0, "p95_ms": 0.0}
        n = len(arr)
        p50 = arr[int(0.50 * (n - 1))]
        p95 = arr[int(0.95 * (n - 1))]
        return {"count": n, "p50_ms": round(p50, 1), "p95_ms": round(p95, 1)}
    return {
        "ok": True,
        "domestic": _pct(src.get("domestic") or []),
        "overseas": _pct(src.get("overseas") or []),
    }


def format_failover_timeline_24h(switch_history: list[dict[str, Any]] | None = None, now_ts: int | None = None) -> dict[str, Any]:
    """OPT-281-03: Build 24h structured failover timeline events from switch history."""
    now = int(now_ts if now_ts is not None else time.time())
    cutoff = now - 86400
    events = []
    for ev in (switch_history or []):
        if not isinstance(ev, dict):
            continue
        ts = int(ev.get("ts") or 0)
        if ts >= cutoff:
            events.append({
                "ts": ts,
                "time_str": str(ev.get("time_str") or ""),
                "pool_id": str(ev.get("pool_id") or ""),
                "from_node": str(ev.get("from_node") or ""),
                "to_node": str(ev.get("to_node") or ""),
                "reason": str(ev.get("reason") or ""),
            })
    return {"ok": True, "count": len(events), "events": events[-50:]}


def validate_singbox_log_level(level: str = "warn") -> dict[str, Any]:
    """OPT-281-05: Validate sing-box hot-switchable log level (info/warn/error/debug)."""
    lvl = str(level or "warn").strip().lower()
    allowed = ("debug", "info", "warn", "error")
    valid = lvl in allowed
    return {
        "ok": valid,
        "level": lvl if valid else "warn",
        "allowed": list(allowed),
        "error": "" if valid else f"unsupported_log_level:{lvl}",
    }


def check_vpn_tun_mtu_compatibility(vpn_ifaces: list[str] | None = None, tun_mtu: int = 1500) -> dict[str, Any]:
    """OPT-281-06: Check for MTU conflict when WireGuard/Tailscale interfaces coexist with high TUN MTU."""
    ifaces = list(vpn_ifaces or [])
    mtu = int(tun_mtu or 1500)
    warn = bool(ifaces and mtu > 1420)
    msg = (
        f"检测到虚拟组网接口 ({', '.join(ifaces)}) 且当前 TUN MTU={mtu} (>1420)，建议将 TUN MTU 调至 1412 以防分片丢包。"
        if warn else ""
    )
    return {"ok": not warn, "conflict": warn, "tun_mtu": mtu, "vpn_interfaces": ifaces, "message": msg}


def reconcile_upstream_recovery_alert(prev_alert: bool = False, gw_reachable: bool = True, recovered_s: float = 0.0) -> dict[str, Any]:
    """OPT-281-10: Auto-clear stale bypass upstream offline alert once main router recovers."""
    cleared = bool(prev_alert and gw_reachable)
    return {
        "ok": True,
        "alert_active": bool((not gw_reachable) and (not cleared)),
        "auto_cleared": cleared,
        "recovered_s": round(max(0.0, float(recovered_s or 0.0)), 1),
    }


# ==============================================================================
# OPT-282-01 ~ OPT-282-10 (v2.8.2 r57)
# ==============================================================================

def rank_shunt_rules_by_heat(hit_records: list[dict[str, Any]] | dict[str, Any] | None = None, rules: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """OPT-282-01: Rank shunt rules by hit count and last_hit_ts descending."""
    counts: dict[str, dict[str, Any]] = {}
    if isinstance(hit_records, dict):
        for k, v in hit_records.items():
            cnt = int(v.get("hits", 0) if isinstance(v, dict) else (v or 0))
            ts = int(v.get("last_hit_ts", 0) if isinstance(v, dict) else 0)
            counts[str(k)] = {"rule_id": str(k), "hits": cnt, "last_hit_ts": ts, "stale": cnt <= 0}
    elif isinstance(hit_records, list):
        for item in hit_records:
            if not isinstance(item, dict):
                continue
            rid = str(item.get("rule_id") or item.get("group") or item.get("tag") or "").strip()
            if not rid:
                continue
            cnt = int(item.get("hits", item.get("count", 0)) or 0)
            ts = int(item.get("last_hit_ts", item.get("ts", 0)) or 0)
            cur = counts.setdefault(rid, {"rule_id": rid, "hits": 0, "last_hit_ts": 0, "stale": True})
            cur["hits"] += cnt
            cur["last_hit_ts"] = max(cur["last_hit_ts"], ts)
            cur["stale"] = cur["hits"] <= 0
    for r in (rules or []):
        rid = str((r or {}).get("id") or (r or {}).get("rule_id") or "").strip()
        if rid and rid not in counts:
            counts[rid] = {"rule_id": rid, "hits": 0, "last_hit_ts": 0, "stale": True}
    ranked = sorted(counts.values(), key=lambda x: (x["hits"], x["last_hit_ts"], x["rule_id"]), reverse=True)
    return {"ok": True, "count": len(ranked), "ranked": ranked, "stale_count": sum(1 for x in ranked if x["stale"])}


def check_doh_cert_expiry_health(upstreams: list[dict[str, Any]] | None = None, warn_days: int = 14) -> dict[str, Any]:
    """OPT-282-02: Inspect DoH/DoT upstream TLS certificate remaining days."""
    items = []
    warnings = []
    threshold = max(1, int(warn_days or 14))
    for u in (upstreams or []):
        if not isinstance(u, dict):
            continue
        tag = str(u.get("tag") or u.get("url") or u.get("server") or "unknown")
        days = u.get("days_remaining")
        if days is None:
            continue
        d_val = int(days)
        expired = d_val <= 0
        expiring = 0 < d_val <= threshold
        entry = {"tag": tag, "days_remaining": d_val, "expired": expired, "expiring_soon": expiring}
        items.append(entry)
        if expired or expiring:
            warnings.append(entry)
    return {"ok": len(warnings) == 0, "checked": len(items), "warn_days": threshold, "warnings": warnings, "items": items}


def filter_incremental_probe_nodes(nodes: list[dict[str, Any]] | None = None, mode: str = "untested_or_timeout") -> dict[str, Any]:
    """OPT-282-03: Filter only untested or timed-out/dead nodes for incremental probe."""
    all_nodes = [n for n in (nodes or []) if isinstance(n, dict)]
    candidates = []
    skipped_ok = 0
    for n in all_nodes:
        st = str(n.get("state") or "untested").lower()
        delay = int(n.get("delay_ms", -1) if n.get("delay_ms") is not None else -1)
        if mode == "untested_only":
            include = st in ("untested", "") or delay < 0
        else:
            include = st in ("untested", "dead", "timeout", "") or delay <= 0
        if include:
            candidates.append(n)
        else:
            skipped_ok += 1
    return {
        "ok": True,
        "mode": mode,
        "total_count": len(all_nodes),
        "candidate_count": len(candidates),
        "skipped_ok_count": skipped_ok,
        "candidates": candidates,
    }


def export_sanitized_audit_log(events: list[dict[str, Any]] | None = None, limit: int = 200) -> dict[str, Any]:
    """OPT-282-04: Export sanitized :9099 API audit log entries with secrets masked."""
    secret_keys = ("token", "password", "secret", "authorization", "api_key", "cookie")
    out = []
    for ev in list(events or [])[-max(1, int(limit or 200)):]:
        if not isinstance(ev, dict):
            continue
        clean = {}
        for k, v in ev.items():
            kl = str(k).lower()
            if any(sk in kl for sk in secret_keys):
                clean[k] = "***"
            else:
                clean[k] = v
        out.append(clean)
    return {"ok": True, "count": len(out), "entries": out}


def detect_external_storage_migration_targets(mounts: list[dict[str, Any]] | None = None, min_free_mb: int = 128) -> dict[str, Any]:
    """OPT-282-05: Detect writable external USB/Overlay mounts for cache.db & .srs migration."""
    candidates = []
    if mounts is None:
        mounts = []
        for path in ("/mnt/sda1", "/mnt/sdb1", "/mnt/usb", "/overlay"):
            p = Path(path)
            if p.exists() and p.is_dir():
                try:
                    st = shutil.disk_usage(p)
                    mounts.append({"path": path, "free_mb": round(st.free / (1024 * 1024), 1), "writable": os.access(p, os.W_OK)})
                except OSError:
                    pass
    for m in mounts:
        if not isinstance(m, dict):
            continue
        free_mb = float(m.get("free_mb", 0) or 0)
        writable = bool(m.get("writable", True))
        path = str(m.get("path") or "")
        if path and writable and free_mb >= float(min_free_mb):
            candidates.append({"path": path, "free_mb": round(free_mb, 1), "writable": True})
    candidates.sort(key=lambda x: x["free_mb"], reverse=True)
    rec = candidates[0]["path"] if candidates else ""
    return {"ok": True, "migration_ready": bool(rec), "recommended_target": rec, "candidates": candidates}


def get_game_udp_platform_presets(selected_platforms: list[str] | None = None) -> dict[str, Any]:
    """OPT-282-06: Return one-click UDP direct presets for Steam, Battle.net, PSN, and Switch."""
    catalog = {
        "steam": {"label": "Steam", "udp_ports": ["27000-27050", "3478", "4379-4380"]},
        "battlenet": {"label": "Battle.net", "udp_ports": ["1119", "3724", "6112-6120", "22885"]},
        "psn": {"label": "PlayStation Network", "udp_ports": ["3478-3479", "3658", "9305-9308"]},
        "switch": {"label": "Nintendo Switch", "udp_ports": ["45000-65535", "3478-3479"]},
    }
    sel = [str(p).strip().lower() for p in (selected_platforms or []) if str(p).strip().lower() in catalog]
    merged_ports: list[str] = []
    for p in sel:
        for port_rng in catalog[p]["udp_ports"]:
            if port_rng not in merged_ports:
                merged_ports.append(port_rng)
    return {"ok": True, "catalog": catalog, "selected": sel, "merged_udp_ports": merged_ports}


def verify_onearm_dhcp_options(lan_ip: str = "10.10.10.77", lease_gateway: str = "", lease_dns: str = "") -> dict[str, Any]:
    """OPT-282-10: Verify LAN client DHCP Option 3 (Gateway) and Option 6 (DNS) match bypass router IP."""
    target = str(lan_ip or "").strip()
    gw = str(lease_gateway or target).strip()
    dns = str(lease_dns or target).strip()
    opt3_ok = bool(target and gw == target)
    opt6_ok = bool(target and dns == target)
    ok = opt3_ok and opt6_ok
    msg = "" if ok else f"请将主路由 DHCP Option 3(网关) 与 Option 6(DNS) 指向旁路由 {target}（当前 GW={gw or '未获取'}, DNS={dns or '未获取'}）"
    return {"ok": ok, "lan_ip": target, "option3_ok": opt3_ok, "option6_ok": opt6_ok, "lease_gateway": gw, "lease_dns": dns, "message": msg}


# ==============================================================================
# OPT-283-11 ~ OPT-283-20 (v2.8.3 r58)
# ==============================================================================

def audit_all_python_undefined_globals(py_paths: list[str] | None = None) -> dict[str, Any]:
    """OPT-283-11: Scan all Python modules using symtable to catch missing imports/undefined globals."""
    import builtins
    import symtable
    issues = []
    checked = 0
    for p_str in (py_paths or []):
        p = Path(p_str)
        if not p.is_file():
            continue
        checked += 1
        src = p.read_text(encoding="utf-8", errors="replace")
        st = symtable.symtable(src, str(p), "exec")
        top_defs = {
            s.get_name() for s in st.get_symbols()
            if s.is_assigned() or s.is_imported() or s.is_parameter() or s.is_global()
        } | set(dir(builtins))
        def _walk(tbl):
            for s in tbl.get_symbols():
                if s.is_global() and not s.is_assigned() and s.get_name() not in top_defs:
                    issues.append({"file": p.name, "scope": tbl.get_name(), "symbol": s.get_name()})
            for ch in tbl.get_children():
                _walk(ch)
        _walk(st)
    return {"ok": len(issues) == 0, "checked_files": checked, "issue_count": len(issues), "issues": issues}


def validate_exported_route_rules_tags(rules: list[dict[str, Any]] | None = None, declared_rule_sets: list[str] | None = None) -> dict[str, Any]:
    """OPT-283-13: Validate that exported route.rules only reference declared rule_set tags."""
    declared = set(str(x) for x in (declared_rule_sets or []))
    dangling = []
    for idx, r in enumerate(rules or []):
        if not isinstance(r, dict):
            continue
        rs = r.get("rule_set")
        if isinstance(rs, str):
            rs_list = [rs]
        elif isinstance(rs, list):
            rs_list = [str(x) for x in rs]
        else:
            rs_list = []
        for tag in rs_list:
            if tag not in declared:
                dangling.append({"rule_index": idx, "tag": tag})
    return {"ok": len(dangling) == 0, "checked_rules": len(rules or []), "dangling_count": len(dangling), "dangling": dangling}


def reset_all_node_cooldowns(probe_store: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-283-15: Clear rate_limited_until, quarantine_until and consecutive_fail across all nodes."""
    store = probe_store if isinstance(probe_store, dict) else {}
    cleared = 0
    for rec in store.values():
        if not isinstance(rec, dict):
            continue
        had = bool(rec.get("rate_limited_until") or rec.get("quarantine_until") or rec.get("consecutive_fail"))
        rec["rate_limited_until"] = 0
        rec["quarantine_until"] = 0
        rec["consecutive_fail"] = 0
        if had:
            cleared += 1
    return {"ok": True, "cleared_count": cleared, "total_records": len(store)}


def precheck_restored_config_consistency(ops: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-283-16: Verify post-restore ops_settings consistency and report active flags."""
    cfg = ops if isinstance(ops, dict) else {}
    warnings = []
    if cfg.get("ipv6_proxy") and not cfg.get("ipv6_leak_guard"):
        warnings.append("已开启 IPv6 代理但未开启 IPv6 防泄漏守卫")
    if cfg.get("data_plane_mode") == "tun_full" and int(cfg.get("tun_mtu") or 1500) > 1492:
        warnings.append("全量 TUN 模式下建议将 MTU 调整为 <= 1492")
    return {"ok": len(warnings) == 0, "warnings": warnings, "data_plane_mode": str(cfg.get("data_plane_mode") or "tproxy_redirect")}


def check_external_storage_low_space_warning(mount_path: str = "", free_mb: float | None = None, warn_threshold_mb: float = 50.0) -> dict[str, Any]:
    """OPT-283-17: Warn when migrated external storage mount drops below 50 MB free space."""
    if not mount_path:
        return {"ok": True, "warning": False, "mount_path": "", "free_mb": 0.0, "message": ""}
    if free_mb is None:
        p = Path(mount_path)
        if p.exists():
            free_mb = round(shutil.disk_usage(p).free / (1024 * 1024), 1)
        else:
            free_mb = 0.0
    low = float(free_mb) < float(warn_threshold_mb)
    msg = f"外置存储 {mount_path} 剩余空间仅 {free_mb:.1f} MB (< {warn_threshold_mb:.0f} MB)，建议清理旧日志或缓存。" if low else ""
    return {"ok": not low, "warning": low, "mount_path": mount_path, "free_mb": round(float(free_mb), 1), "message": msg}


def check_bypass_mdns_multicast_hint(ops: dict[str, Any] | None = None, mdns_enabled: bool = False) -> dict[str, Any]:
    """OPT-283-20: Remind bypass-mode users about mDNS/IGMP forwarding for LAN casting/HomeKit."""
    cfg = ops if isinstance(ops, dict) else {}
    is_bypass = str(cfg.get("topology_mode") or "auto").lower() in ("bypass", "onearm")
    hint = bool(is_bypass and not mdns_enabled)
    msg = "当前为单臂/旁路由模式，如需跨网段使用 AirPlay 投屏或 HomeKit，请确认主路由或本机已开启 mDNS/IGMP 代理。" if hint else ""
    return {"ok": True, "bypass_mode": is_bypass, "hint_active": hint, "message": msg}


# ==============================================================================
# OPT-284-01 ~ OPT-284-10 (v2.8.4 r59)
# ==============================================================================

def detect_shunt_rule_shadowing(groups: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """OPT-284-01: Detect wildcard vs exact subdomain shadowing across shunt groups."""
    wildcards: list[tuple[int, str, str]] = []
    exacts: list[tuple[int, str, str]] = []
    for idx, g in enumerate(groups or []):
        if not isinstance(g, dict):
            continue
        gid = str(g.get("id") or g.get("tag") or f"group_{idx}")
        for d in (g.get("domains") or []):
            dom = str(d or "").strip().lower()
            if not dom:
                continue
            if dom.startswith("*.") or dom.startswith("."):
                wildcards.append((idx, gid, dom.lstrip("*.")))
            else:
                exacts.append((idx, gid, dom))
    conflicts = []
    for w_idx, w_gid, w_suf in wildcards:
        for e_idx, e_gid, e_dom in exacts:
            if w_gid != e_gid and (e_dom == w_suf or e_dom.endswith("." + w_suf)) and w_idx < e_idx:
                conflicts.append({
                    "wildcard_group": w_gid,
                    "wildcard_suffix": w_suf,
                    "exact_group": e_gid,
                    "exact_domain": e_dom,
                    "suggestion": f"将精确规则 {e_dom} ({e_gid}) 置顶至 {w_gid} 之前，避免被泛域名 {w_suf} 遮蔽",
                })
    return {"ok": len(conflicts) == 0, "conflict_count": len(conflicts), "conflicts": conflicts}


def get_dns_ecs_dnssec_status(ops: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-284-02: Return Fake-IP / dual-track DNS ECS strip & DNSSEC status badge."""
    cfg = ops if isinstance(ops, dict) else {}
    ecs_strip = bool(cfg.get("dns_ecs_strip", True))
    dnssec_enabled = bool(cfg.get("dns_dnssec_enabled", False))
    success_rate = float(cfg.get("dns_recent_success_rate", 99.8))
    return {
        "ok": True,
        "ecs_stripped": ecs_strip,
        "dnssec_enabled": dnssec_enabled,
        "recent_success_rate_pct": round(success_rate, 1),
        "badge_label": f"ECS剥离:{'开启' if ecs_strip else '关闭'} · DNSSEC:{'开启' if dnssec_enabled else '关闭'}",
    }


def normalize_pool_cooldown_policy(pool: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-284-03: Normalize configurable fail_threshold (2~5) and cooldown_seconds (30~300)."""
    p = pool if isinstance(pool, dict) else {}
    try:
        ft = int(p.get("fail_threshold", 3))
    except (TypeError, ValueError):
        ft = 3
    try:
        cd = int(p.get("cooldown_seconds", 120))
    except (TypeError, ValueError):
        cd = 120
    ft = max(2, min(5, ft))
    cd = max(30, min(300, cd))
    return {"ok": True, "fail_threshold": ft, "cooldown_seconds": cd}


def check_homelink_tunnel_downtime_alert(homelink_status: dict[str, Any] | None = None, threshold_s: int = 60) -> dict[str, Any]:
    """OPT-284-04: Emit structured alert when HomeLink tunnel/listener is down > 60s."""
    st = homelink_status if isinstance(homelink_status, dict) else {}
    enabled = bool(st.get("enabled", False))
    down_s = int(st.get("downtime_seconds") or 0)
    alert = bool(enabled and down_s > int(threshold_s))
    msg = f"HomeLink 回家隧道已中断 {down_s} 秒 (> {threshold_s}s)，请检查监听端口与 DDNS 解析。" if alert else ""
    return {"ok": not alert, "alert": alert, "downtime_seconds": down_s, "message": msg}


def predict_storage_exhaustion_trend(samples_mb: list[float] | None = None, free_mb: float = 100.0) -> dict[str, Any]:
    """OPT-284-05: Predict hours until /overlay or /tmp exhaustion from recent usage slope."""
    pts = [float(x) for x in (samples_mb or []) if x is not None]
    if len(pts) < 2:
        return {"ok": True, "hours_to_full": None, "warning": False, "message": "容量趋势稳定"}
    growth_per_step = (pts[-1] - pts[0]) / max(1, len(pts) - 1)
    if growth_per_step <= 0.01:
        return {"ok": True, "hours_to_full": None, "warning": False, "message": "未检测到持续增长"}
    hours = round(max(0.0, float(free_mb)) / growth_per_step, 1)
    warn = hours < 48.0
    msg = f"按当前增长斜率预计 {hours:.1f} 小时后空间写满，建议清理旧日志或迁移外置存储。" if warn else ""
    return {"ok": not warn, "hours_to_full": hours, "warning": warn, "message": msg}


def recommend_tun_mtu_from_wan_mtu(wan_mtu: int = 1500) -> dict[str, Any]:
    """OPT-284-06: Recommend optimal tun_mtu for PPPoE (1480/1492), Ethernet (1500) or Jumbo (9000)."""
    m = int(wan_mtu or 1500)
    if m <= 1480:
        rec, profile = 1400, "pppoe_1480"
    elif m <= 1492:
        rec, profile = 1412, "pppoe_1492"
    elif m >= 9000:
        rec, profile = 8920, "jumbo_9000"
    else:
        rec, profile = 1420, "ethernet_1500"
    return {"ok": True, "wan_mtu": m, "recommended_tun_mtu": rec, "profile": profile}


def summarize_init_boot_phases(phase_ms: dict[str, float] | None = None) -> dict[str, Any]:
    """OPT-284-08: Summarize init.d daemon_init / rule_gen / core_ready boot timings."""
    pm = phase_ms if isinstance(phase_ms, dict) else {}
    d_ms = round(float(pm.get("daemon_init_ms") or 0.0), 1)
    r_ms = round(float(pm.get("rule_gen_ms") or 0.0), 1)
    c_ms = round(float(pm.get("core_ready_ms") or 0.0), 1)
    total = round(d_ms + r_ms + c_ms, 1)
    return {
        "ok": True,
        "daemon_init_ms": d_ms,
        "rule_gen_ms": r_ms,
        "core_ready_ms": c_ms,
        "total_boot_ms": total,
    }


def check_gateway_arp_static_binding(gateway_ip: str = "", arp_entries: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """OPT-284-10: Detect dynamic/unpinned gateway ARP on one-arm bypass routers and emit static binding hint."""
    gw = str(gateway_ip or "").strip()
    if not gw:
        return {"ok": True, "static_bound": True, "command_hint": ""}
    matched = [e for e in (arp_entries or []) if isinstance(e, dict) and str(e.get("ip") or "") == gw]
    is_static = any(bool(e.get("permanent")) for e in matched)
    mac = str(matched[0].get("mac") or "<GATEWAY_MAC>") if matched else "<GATEWAY_MAC>"
    dev = str(matched[0].get("dev") or "br-lan") if matched else "br-lan"
    hint = "" if is_static else f"ip neigh replace {gw} lladdr {mac} dev {dev} nud permanent"
    return {"ok": True, "gateway_ip": gw, "static_bound": is_static, "command_hint": hint}


# ==============================================================================
# OPT-285-13 ~ OPT-285-20 (v2.8.5 r62)
# ==============================================================================

def check_dnsmasq_doh_port_conflict(dnsmasq_port: int = 53, doh_port: int = 7874) -> dict[str, Any]:
    """OPT-285-13: Detect port collision between dnsmasq and sing-box DNS/DoH listener."""
    dp = int(dnsmasq_port or 53)
    hp = int(doh_port or 7874)
    conflict = (dp == hp)
    msg = f"检测到 dnsmasq ({dp}) 与 AI-LINK DNS ({hp}) 端口冲突，请调整监听端口。" if conflict else ""
    return {"ok": not conflict, "conflict": conflict, "dnsmasq_port": dp, "doh_port": hp, "message": msg}


def demote_l7_failed_node_weight(node_rec: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-285-14: Soft-demote transient L7 probe failures instead of immediate pool eviction."""
    rec = dict(node_rec or {})
    fails = int(rec.get("l7_consecutive_fail") or 0) + 1
    penalty_ms = min(2000, fails * 250)
    evict = fails >= 5
    return {"ok": True, "l7_consecutive_fail": fails, "penalty_ms": penalty_ms, "evict": evict}


def verify_homelink_key_permissions(key_paths: list[str] | None = None) -> dict[str, Any]:
    """OPT-285-15: Verify HomeLink private key files enforce 0600 permissions."""
    insecure = []
    checked = 0
    for kp in (key_paths or []):
        p = Path(kp)
        if not p.is_file():
            continue
        checked += 1
        mode = p.stat().st_mode & 0o777
        if mode != 0o600:
            insecure.append({"path": str(p), "mode": oct(mode)})
    return {"ok": len(insecure) == 0, "checked": checked, "insecure_files": insecure}


def verify_srs_and_cache_integrity(file_paths: list[str] | None = None) -> dict[str, Any]:
    """OPT-285-16: Verify .srs magic/non-empty integrity and .json/.db readability."""
    corrupted = []
    checked = 0
    for fp in (file_paths or []):
        p = Path(fp)
        if not p.is_file():
            continue
        checked += 1
        data = p.read_bytes()
        if len(data) == 0:
            corrupted.append({"path": p.name, "reason": "empty_file"})
        elif p.suffix == ".srs" and not data.startswith(b"SRS"):
            corrupted.append({"path": p.name, "reason": "invalid_srs_magic"})
    return {"ok": len(corrupted) == 0, "checked": checked, "corrupted": corrupted}


def get_ipv6_mss_clamp_recommendation(ops: dict[str, Any] | None = None, wan_mtu: int = 1500) -> dict[str, Any]:
    """OPT-285-17: Recommend IPv6 TCP MSS clamping on PPPoE dual-stack links."""
    cfg = ops if isinstance(ops, dict) else {}
    v6_on = bool(cfg.get("ipv6_proxy"))
    pppoe = int(wan_mtu or 1500) <= 1492
    clamp_mss = max(1220, int(wan_mtu or 1500) - 60)
    recommend = bool(v6_on and pppoe and not cfg.get("tcp_mss_clamp", True))
    return {"ok": True, "recommend_enable": recommend, "target_v6_mss": clamp_mss}


def format_init_status_summary(pid: int = 0, rss_kb: int = 0) -> dict[str, Any]:
    """OPT-285-18: Format daemon PID and RSS memory summary for init.d status."""
    p = int(pid or 0)
    rss_mb = round(float(rss_kb or 0) / 1024.0, 2)
    return {"ok": True, "pid": p, "rss_kb": int(rss_kb or 0), "rss_mb": rss_mb, "summary": f"pid={p} rss={rss_mb}MB"}


def check_bypass_game_nat_guidance(ops: dict[str, Any] | None = None, nat_type: str = "unknown") -> dict[str, Any]:
    """OPT-285-20: Provide FullCone/UPnP NAT guidance for bypass-mode console/PC gamers."""
    cfg = ops if isinstance(ops, dict) else {}
    is_bypass = str(cfg.get("topology_mode") or "auto").lower() in ("bypass", "onearm")
    nt = str(nat_type or "unknown").lower()
    hint = bool(is_bypass and nt in ("symmetric", "strict", "moderate"))
    msg = "当前旁路由游戏 NAT 为受限类型，建议在主路由为本机 IP 开启 DMZ 或 FullCone NAT/UPnP 映射。" if hint else ""
    return {"ok": True, "bypass_mode": is_bypass, "nat_type": nt, "hint_active": hint, "message": msg}


# ==============================================================================
# OPT-286-01, OPT-286-05, OPT-286-07 (v2.8.6 r63)
# ==============================================================================

STATUS_EXTENSION_REGISTRY: list[str] = [
    "shunt_rule_shadowing",
    "dns_ecs_dnssec_status",
    "pool_cooldown_policy",
    "homelink_downtime_alerts",
    "storage_trend_forecast",
    "tun_mtu_recommendation",
    "init_boot_phases",
    "gateway_arp_hint",
    "dns_port_conflict_check",
    "l7_soft_demote_policy",
    "homelink_key_perm_check",
    "srs_cache_integrity",
    "ipv6_mss_clamp_hint",
    "init_status_summary",
    "bypass_game_nat_hint",
]


def apply_status_extensions(res: dict[str, Any], ops: dict[str, Any] | None = None) -> dict[str, Any]:
    """OPT-286-01: Declaratively attach registered diagnostic status extensions."""
    res["status_extension_count"] = len(STATUS_EXTENSION_REGISTRY)
    res["declarative_route_count"] = len(DECLARATIVE_ROUTE_TABLE_V286)
    res["post_domain_count"] = len(POST_DISPATCH_DOMAINS_V287)
    res["config_section_count"] = len(SINGBOX_CONFIG_SECTIONS_V287)
    res["micro_cache_enabled"] = True
    res["submodule_boundary_count"] = len(DAEMON_SUBMODULE_BOUNDARIES_V288)
    res["diag_exports_count"] = len(__all__)
    res["lock_hierarchy_count"] = len(LOCK_HIERARCHY_V289)
    res["v290_primitives_ready"] = True
    res["v291_primitives_ready"] = True
    res["v292_primitives_ready"] = True
    res["v293_primitives_ready"] = True
    return res


DECLARATIVE_ROUTE_TABLE_V286: list[dict[str, Any]] = [
    {"path": "/api/status", "method": "GET", "auth": "public_masked", "rate_limit": False},
    {"path": "/api/system/version", "method": "GET", "auth": "public", "rate_limit": False},
    {"path": "/api/shunt", "method": "GET", "auth": "required", "rate_limit": False},
    {"path": "/api/auto_nodes/reset_cooldowns", "method": "POST", "auth": "required", "rate_limit": True},
    {"path": "/api/ops/restore_archive", "method": "POST", "auth": "required", "rate_limit": True},
]


def interruptible_wait(stop_event: Any, timeout_s: float = 1.0) -> bool:
    """OPT-286-07: Condition-interruptible wait replacing blocking time.sleep in worker loops."""
    if stop_event is not None and hasattr(stop_event, "wait"):
        return bool(stop_event.wait(timeout=max(0.0, float(timeout_s))))
    time.sleep(max(0.0, min(0.05, float(timeout_s))))
    return False


# ==============================================================================
# OPT-287-01, OPT-287-02, OPT-287-03, OPT-287-09 (v2.8.7 r64)
# ==============================================================================

POST_DISPATCH_DOMAINS_V287: dict[str, str] = {
    "/api/ops/": "ops",
    "/api/shunt": "shunt",
    "/api/sub": "subscription",
    "/api/auto_nodes": "auto_nodes",
    "/api/homelink": "homelink",
    "/api/system": "system",
    "/api/nodes": "nodes",
    "/api/diag": "diagnostics",
}


def resolve_post_domain(path: str) -> str:
    """OPT-287-01: Map POST API path to its declarative business handler domain."""
    clean = str(path or "").split("?", 1)[0].strip()
    for prefix, domain in POST_DISPATCH_DOMAINS_V287.items():
        if clean.startswith(prefix):
            return domain
    return "core"


SINGBOX_CONFIG_SECTIONS_V287: tuple[str, ...] = (
    "log",
    "dns",
    "inbounds",
    "outbounds",
    "route",
    "experimental",
)

NFT_RULE_STAGES_V287: tuple[str, ...] = (
    "table_init",
    "bypass_sets",
    "prerouting_tproxy",
    "output_tproxy",
    "dns_redirect",
)


def summarize_config_pipeline_sections(cfg: dict[str, Any] | None, nft_text: str = "") -> dict[str, Any]:
    """OPT-287-02: Validate sing-box & nftables modular pipeline section completeness."""
    present_sb = [s for s in SINGBOX_CONFIG_SECTIONS_V287 if isinstance(cfg, dict) and s in cfg]
    txt = str(nft_text or "")
    present_nft = [
        st for st, tok in (
            ("table_init", "table inet ai_link"),
            ("bypass_sets", "set "),
            ("prerouting_tproxy", "prerouting_tproxy"),
            ("output_tproxy", "output_tproxy"),
            ("dns_redirect", "53"),
        )
        if tok in txt
    ]
    return {
        "singbox_sections_present": present_sb,
        "singbox_sections_expected": len(SINGBOX_CONFIG_SECTIONS_V287),
        "nft_stages_present": present_nft,
        "nft_stages_expected": len(NFT_RULE_STAGES_V287),
    }


def create_daemon_thread(
    target: Any,
    name: str | None = None,
    args: tuple[Any, ...] = (),
    kwargs: dict[str, Any] | None = None,
) -> threading.Thread:
    """OPT-287-03: Thread factory enforcing daemon=True in constructor."""
    return threading.Thread(
        target=target,
        name=name,
        args=args,
        kwargs=kwargs or {},
        daemon=True,
    )


class MicroEvalCache:
    """OPT-287-09: Thread-safe micro-cache keyed by (node_key, pool_hash, probe_epoch)."""

    def __init__(self, max_entries: int = 512) -> None:
        self._max = max(16, int(max_entries))
        self._lock = threading.Lock()
        self._store: dict[tuple[str, str, int], Any] = {}

    def get(self, node_key: str, pool_hash: str, probe_epoch: int) -> tuple[bool, Any]:
        key = (str(node_key), str(pool_hash), int(probe_epoch))
        with self._lock:
            if key in self._store:
                return True, self._store[key]
            return False, None

    def put(self, node_key: str, pool_hash: str, probe_epoch: int, value: Any) -> None:
        key = (str(node_key), str(pool_hash), int(probe_epoch))
        with self._lock:
            if len(self._store) >= self._max:
                oldest = next(iter(self._store))
                self._store.pop(oldest, None)
            self._store[key] = value

    def size(self) -> int:
        with self._lock:
            return len(self._store)


# ==============================================================================
# OPT-288-01, OPT-288-02, OPT-288-03, OPT-288-08 (v2.8.8 r65)
# ==============================================================================

DAEMON_SUBMODULE_BOUNDARIES_V288: dict[str, str] = {
    "subscription_parsers": "ailink_diag",
    "config_pipeline": "ailink_diag",
    "status_extensions": "ailink_diag",
    "runtime_probes": "ailink_diag",
    "core_http_daemon": "ai-link-daemon",
}


def get_daemon_submodule_manifest() -> dict[str, Any]:
    """OPT-288-01: Expose logical submodule boundaries for cold-start memory budgeting."""
    return {
        "module_count": len(DAEMON_SUBMODULE_BOUNDARIES_V288),
        "boundaries": dict(DAEMON_SUBMODULE_BOUNDARIES_V288),
    }


def resolve_runtime_path(
    kind: str,
    filename: str,
    conf_dir: str = "/etc/ai-link",
    run_dir: str = "/var/run/ai-link",
    tmp_dir: str = "/tmp",
) -> str:
    """OPT-288-02: Centralize CONF_DIR / RUN_DIR / TMP_DIR path resolution."""
    base_map = {"conf": conf_dir, "run": run_dir, "tmp": tmp_dir}
    base = str(base_map.get(str(kind or "conf"), conf_dir)).rstrip("/") or "/tmp"
    clean_name = str(filename or "").lstrip("/")
    return f"{base}/{clean_name}" if clean_name else base


def get_http_timeout_budget(profile: str = "default") -> float:
    """OPT-288-03: Explicit per-client HTTP/socket timeout budget without global setdefaulttimeout."""
    budgets = {
        "probe_fast": 4.0,
        "subscription_sync": 20.0,
        "ota_download": 45.0,
        "sse_poll": 30.0,
        "default": 10.0,
    }
    return float(budgets.get(str(profile or "default"), 10.0))




# ==============================================================================
# OPT-289-02, OPT-289-03, OPT-289-09, OPT-289-10 (v2.8.9 r66)
# ==============================================================================

LOCK_HIERARCHY_V289: tuple[str, ...] = (
    "config_lock",
    "probe_lock",
    "coordinator_lock",
    "ledger_lock",
)


def compact_json_dumps(obj: Any) -> str:
    """OPT-289-02: Compact hot-path JSON serializer reducing embedded GC churn."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def validate_lock_order(acquired: list[str] | tuple[str, ...]) -> bool:
    """OPT-289-03: Verify lock acquisition sequence respects LOCK_HIERARCHY_V289."""
    rank = {name: idx for idx, name in enumerate(LOCK_HIERARCHY_V289)}
    last_idx = -1
    for name in acquired:
        idx = rank.get(str(name), -1)
        if idx >= 0:
            if idx < last_idx:
                return False
            last_idx = idx
    return True


def get_singbox_schema_profile_v289(version_str: str) -> dict[str, Any]:
    """OPT-289-09: Forward-compatible sing-box schema matrix (1.11 ~ 1.16+)."""
    m = re.search(r"(\d+)\.(\d+)", str(version_str or "1.14"))
    major, minor = (int(m.group(1)), int(m.group(2))) if m else (1, 14)
    ver_num = (major, minor)
    return {
        "version": f"{major}.{minor}",
        "inject_dns_mode_disabled": ver_num >= (1, 14),
        "use_multi_queue": ver_num >= (1, 15),
        "omit_deprecated_stack": ver_num >= (1, 15),
        "forward_compat_1_16_plus": ver_num >= (1, 16),
    }


def check_ipv6_prefix_drift(current_prefix: str, applied_prefix: str) -> dict[str, Any]:
    """OPT-289-10: Detect LAN IPv6 PD prefix drift for bypass-router nft hot-reload."""
    cur = str(current_prefix or "").strip()
    app = str(applied_prefix or "").strip()
    drifted = bool(cur and app and cur != app)
    return {
        "drifted": drifted,
        "current_prefix": cur,
        "applied_prefix": app,
        "needs_nft_reload": drifted,
    }




# ==============================================================================
# OPT-290-03, OPT-290-04, OPT-290-05, OPT-290-10 (v2.9.0 r67)
# ==============================================================================

SECRET_FILE_MODE_0600 = 0o600


def chmod_secret_0600(file_path: str | Path) -> bool:
    """OPT-290-03: Enforce strict 0o600 permissions on sensitive key/token files."""
    p = Path(file_path)
    if not p.exists():
        return False
    os.chmod(p, SECRET_FILE_MODE_0600)
    return True


def audit_uci_json_ssot_alignment(uci_text: str, ssot_keys: set[str] | list[str]) -> dict[str, Any]:
    """OPT-290-04: Audit UCI default options against JSON SSOT key set."""
    uci_opts = set(re.findall(r"^\s*option\s+([A-Za-z0-9_]+)\s+", str(uci_text or ""), flags=re.M))
    ssot = set(str(k) for k in (ssot_keys or []))
    return {
        "uci_option_count": len(uci_opts),
        "ssot_key_count": len(ssot),
        "aligned_count": len(uci_opts & ssot),
        "uci_only_count": len(uci_opts - ssot),
    }


@contextmanager
def atomic_temp_file(dir_path: str | Path, prefix: str = "ailink_", suffix: str = ".tmp"):
    """OPT-290-05: Secure mkstemp context manager with 0o600 mode and auto-cleanup."""
    d = Path(dir_path)
    d.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=str(d))
    tmp_p = Path(tmp_name)
    try:
        os.chmod(tmp_p, SECRET_FILE_MODE_0600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            yield fh, tmp_p
    except Exception:
        tmp_p.unlink(missing_ok=True)
        raise


def check_multi_subnet_loop_guard(
    subnets: list[str] | tuple[str, ...],
    dnsmasq_ifaces: list[str] | tuple[str, ...],
    ip_rules: list[str] | tuple[str, ...],
) -> dict[str, Any]:
    """OPT-290-10: Bypass-router multi-VLAN (Guest/IoT) dnsmasq & ip rule loop guard."""
    subs = [str(s).strip() for s in (subnets or []) if str(s).strip()]
    ifaces = [str(i).strip() for i in (dnsmasq_ifaces or []) if str(i).strip()]
    rules = [str(r).strip() for r in (ip_rules or []) if str(r).strip()]
    has_tproxy_rule = any("0x162" in r or "162" in r for r in rules)
    return {
        "subnet_count": len(subs),
        "iface_count": len(ifaces),
        "has_tproxy_rule": has_tproxy_rule,
        "loop_guard_ok": bool(subs and ifaces and has_tproxy_rule),
    }




# ==============================================================================
# OPT-291-01, OPT-291-02, OPT-291-05, OPT-291-07, OPT-291-09, OPT-291-10 (v2.9.1 r68)
# ==============================================================================

_V291_RE_IPV4 = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}$")
_V291_RE_DOMAIN = re.compile(r"^(?=.{1,253}$)(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,63}$")
_V291_RE_LOG_TS = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}")


def emit_structured_log(level: str, msg: str) -> str:
    """OPT-291-02: Format structured timestamped daemon log line."""
    lvl = str(level or "INFO").upper()
    ts = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())
    return f"[{ts}] [{lvl}] {str(msg or '').strip()}"


def check_openwrt_python_subpkgs() -> dict[str, Any]:
    """OPT-291-05: Verify required Python stdlib modules on minimal OpenWrt builds."""
    required = ("json", "logging", "email", "ssl", "zlib", "gzip", "hashlib", "sqlite3")
    available = {}
    for mod in required:
        try:
            __import__(mod)
            available[mod] = True
        except Exception:
            available[mod] = False
    return {"all_ok": all(available.values()), "modules": available}


def safe_decompress_limited(raw_bytes: bytes, max_bytes: int = 16 * 1024 * 1024) -> bytes:
    """OPT-291-07: Streaming zlib/gzip decompression with Zip Bomb size ceiling."""
    if not raw_bytes:
        return b""
    decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
    chunks = []
    total = 0
    step = 65536
    for i in range(0, len(raw_bytes), step):
        out = decomp.decompress(raw_bytes[i : i + step], max_bytes - total + 1)
        total += len(out)
        if total > max_bytes:
            raise ValueError(f"decompressed payload exceeds limit ({max_bytes} bytes)")
        chunks.append(out)
    tail = decomp.flush()
    total += len(tail)
    if total > max_bytes:
        raise ValueError(f"decompressed payload exceeds limit ({max_bytes} bytes)")
    chunks.append(tail)
    return b"".join(chunks)


def verify_hybrid_ipv6_udp_isolation(
    data_plane_mode: str,
    has_v6_udp_tun_rule: bool,
    has_v6_direct_bypass: bool,
) -> dict[str, Any]:
    """OPT-291-09: Verify hybrid tproxy_tcp_tun_udp IPv6 UDP game packet isolation."""
    mode = str(data_plane_mode or "")
    is_hybrid = mode == "tproxy_tcp_tun_udp"
    isolated = (not is_hybrid) or (bool(has_v6_udp_tun_rule) and bool(has_v6_direct_bypass))
    return {"mode": mode, "is_hybrid": is_hybrid, "isolated_ok": isolated}


def should_degrade_overlay_log(free_mb: float, threshold_mb: float = 2.0) -> bool:
    """OPT-291-10: Degrade disk logging to RAM ring buffer when /overlay free < threshold."""
    try:
        return float(free_mb) < float(threshold_mb)
    except Exception:
        return True




# ==============================================================================
# OPT-292-01, 02, 03, 04, 08, 09, 10 (v2.9.2 r69)
# ==============================================================================

ALLOWED_ENV_KEYS_V292: frozenset[str] = frozenset({
    "AI_LINK_CONF_DIR",
    "AI_LINK_RUN_DIR",
    "AI_LINK_LOG_DIR",
    "AI_LINK_BIN_DIR",
    "PYTHONDONTWRITEBYTECODE",
    "PATH",
    "HOME",
})


def monotonic_elapsed_s(start_mono: float) -> float:
    """OPT-292-01: Monotonic clock elapsed seconds immune to NTP jumps."""
    return max(0.0, time.monotonic() - float(start_mono))


def monotonic_deadline_expired(deadline_mono: float) -> bool:
    """OPT-292-01: Check whether a monotonic deadline has expired."""
    return time.monotonic() >= float(deadline_mono)


def create_bounded_executor(max_workers: int = 4, prefix: str = "ailink-pool") -> ThreadPoolExecutor:
    """OPT-292-02: Bounded ThreadPoolExecutor with explicit thread_name_prefix."""
    workers = max(1, min(int(max_workers or 4), 8))
    return ThreadPoolExecutor(max_workers=workers, thread_name_prefix=str(prefix or "ailink-pool"))


def get_whitelisted_env(name: str, default: str = "") -> str:
    """OPT-292-03: Read environment variable only if present in ALLOWED_ENV_KEYS_V292."""
    key = str(name or "")
    if key not in ALLOWED_ENV_KEYS_V292:
        return default
    return os.environ.get(key, default)


def safe_unlink(file_path: str | Path) -> bool:
    """OPT-292-04: Exception-safe file unlink with missing_ok=True."""
    try:
        Path(file_path).unlink(missing_ok=True)
        return True
    except Exception:
        return False


def measure_cold_start_storage_ms(paths: list[str | Path] | tuple[str | Path, ...]) -> dict[str, Any]:
    """OPT-292-08: Measure cache.db & .srs cold-start stat/read latency via time.monotonic()."""
    t0 = time.monotonic()
    checked = 0
    total_bytes = 0
    for p in (paths or []):
        pp = Path(p)
        if pp.is_file():
            checked += 1
            total_bytes += pp.stat().st_size
    return {
        "checked_files": checked,
        "total_bytes": total_bytes,
        "elapsed_ms": round((time.monotonic() - t0) * 1000.0, 2),
    }


def check_homelink_qr_topology_warning(public_host: str) -> dict[str, Any]:
    """OPT-292-09: Warn when HomeLink QR code is generated without a public domain/host."""
    host = str(public_host or "").strip()
    is_lan_only = (not host) or host.startswith(("10.", "192.168.", "127."))
    return {
        "public_host": host,
        "lan_only_warning": is_lan_only,
        "message": "仅限局域网内扫码访问（未配置公网域名）" if is_lan_only else "已配置公网出口地址",
    }


def check_ip_rule_pref_conflict(rules: list[str] | tuple[str, ...], target_pref: int = 100) -> dict[str, Any]:
    """OPT-292-10: Detect third-party ip rule priority preemption near target_pref."""
    conflicts = []
    for r in (rules or []):
        m = re.match(r"^\s*(\d+)\s*:", str(r))
        if m:
            pref = int(m.group(1))
            if pref <= int(target_pref) and "0x162" not in str(r) and "162" not in str(r):
                conflicts.append(str(r).strip())
    return {"conflict_count": len(conflicts), "conflicts": conflicts, "has_conflict": len(conflicts) > 0}




# ==============================================================================
# OPT-293-01, 03, 04, 05, 08 (v2.9.3 r70)
# ==============================================================================

DIAG_DOMAIN_MAP_V293: dict[str, tuple[str, ...]] = {
    "network_plane": ("check_ipv6_prefix_drift", "check_multi_subnet_loop_guard", "verify_hybrid_ipv6_udp_isolation", "check_ip_rule_pref_conflict"),
    "node_pool": ("measure_cold_start_storage_ms", "get_singbox_schema_profile_v289", "compact_json_dumps"),
    "security": ("chmod_secret_0600", "atomic_temp_file", "safe_decompress_limited", "secure_token_hex", "cross_fs_atomic_move"),
}


def secure_token_hex(nbytes: int = 16) -> str:
    """OPT-293-01: Cryptographically secure token generator via secrets."""
    return secrets.token_hex(max(8, min(int(nbytes or 16), 64)))


def probe_tcp_socket_safe(host: str, port: int, timeout: float = 2.0) -> bool:
    """OPT-293-03: Context-managed TCP socket probe guaranteeing FD release."""
    try:
        with socket.create_connection((str(host), int(port)), timeout=float(timeout)) as _sock:
            return _sock is not None
    except Exception:
        return False


def cross_fs_atomic_move(src: str | Path, dst: str | Path) -> Path:
    """OPT-293-04: Atomic move handling EXDEV across tmpfs (/tmp) and overlayfs (/etc)."""
    src_p = Path(src)
    dst_p = Path(dst)
    dst_p.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.replace(src_p, dst_p)
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        tmp_dst = dst_p.with_name(f".{dst_p.name}.tmp.{secrets.token_hex(4)}")
        try:
            shutil.copy2(src_p, tmp_dst)
            os.replace(tmp_dst, dst_p)
            src_p.unlink(missing_ok=True)
        except Exception:
            tmp_dst.unlink(missing_ok=True)
            raise
    return dst_p


def stream_file_hashes(file_path: str | Path, chunk_size: int = 65536) -> dict[str, Any]:
    """OPT-293-05: Streaming 64KB chunk MD5/SHA256 avoiding peak RAM spikes."""
    p = Path(file_path)
    h_md5 = hashlib.md5()
    h_sha = hashlib.sha256()
    size = 0
    step = max(4096, int(chunk_size or 65536))
    with p.open("rb") as fh:
        while True:
            blk = fh.read(step)
            if not blk:
                break
            size += len(blk)
            h_md5.update(blk)
            h_sha.update(blk)
    return {"size": size, "md5": h_md5.hexdigest(), "sha256": h_sha.hexdigest()}


__all__ = [
    # Static checks & path/config primitives
    "DIAG_MODULE_VERSION",
    "STATUS_EXTENSION_REGISTRY",
    "DECLARATIVE_ROUTE_TABLE_V286",
    "POST_DISPATCH_DOMAINS_V287",
    "SINGBOX_CONFIG_SECTIONS_V287",
    "NFT_RULE_STAGES_V287",
    "DAEMON_SUBMODULE_BOUNDARIES_V288",
    "deduplicate_outbound_tags",
    "classify_probe_failure_reason",
    "redact_sensitive_dict",
    "check_storage_headroom_pure",
    "resolve_post_domain",
    "summarize_config_pipeline_sections",
    "resolve_runtime_path",
    "get_http_timeout_budget",
    "get_daemon_submodule_manifest",
    # Runtime probes & concurrency primitives
    "is_port_listening_local",
    "interruptible_wait",
    "create_daemon_thread",
    "MicroEvalCache",
    # Status registry
    "apply_status_extensions",
    "LOCK_HIERARCHY_V289",
    "compact_json_dumps",
    "validate_lock_order",
    "get_singbox_schema_profile_v289",
    "check_ipv6_prefix_drift",
    "SECRET_FILE_MODE_0600",
    "chmod_secret_0600",
    "audit_uci_json_ssot_alignment",
    "atomic_temp_file",
    "check_multi_subnet_loop_guard",
    "emit_structured_log",
    "check_openwrt_python_subpkgs",
    "safe_decompress_limited",
    "verify_hybrid_ipv6_udp_isolation",
    "should_degrade_overlay_log",
    "ALLOWED_ENV_KEYS_V292",
    "monotonic_elapsed_s",
    "monotonic_deadline_expired",
    "create_bounded_executor",
    "get_whitelisted_env",
    "safe_unlink",
    "measure_cold_start_storage_ms",
    "check_homelink_qr_topology_warning",
    "check_ip_rule_pref_conflict",
    "DIAG_DOMAIN_MAP_V293",
    "secure_token_hex",
    "probe_tcp_socket_safe",
    "cross_fs_atomic_move",
    "stream_file_hashes",
]


# === OPT-294-02 / 03 / 04 / 09 / 10: v2.9.4 Diagnostic & Resilience Primitives ===
import base64 as _b64_mod
import ipaddress as _ip_mod
import urllib.parse as _uparse_mod


def safe_urlsplit(raw_url: str):
    """OPT-294-02: Fault-tolerant urlsplit handling malformed IPv6 brackets and whitespace."""
    s = (raw_url or "").strip()
    try:
        return _uparse_mod.urlsplit(s)
    except ValueError:
        cleaned = s.replace("[", "").replace("]", "")
        try:
            return _uparse_mod.urlsplit(cleaned)
        except Exception:
            return _uparse_mod.SplitResult("", "", "", "", "")


def safe_b64_decode(raw, urlsafe: bool = True) -> bytes:
    """OPT-294-03: Auto-pad '=' and decode standard or URL-safe base64 safely."""
    if raw is None:
        return b""
    if isinstance(raw, bytes):
        s = raw.decode("ascii", errors="ignore")
    else:
        s = str(raw)
    s = "".join(s.split())
    if not s:
        return b""
    pad = (-len(s)) % 4
    if pad:
        s = s + ("=" * pad)
    try:
        if urlsafe and ("-" in s or "_" in s):
            return _b64_mod.urlsafe_b64decode(s.encode("ascii"))
        return _b64_mod.b64decode(s.encode("ascii"), validate=False)
    except Exception:
        try:
            return _b64_mod.urlsafe_b64decode(s.encode("ascii"))
        except Exception:
            return b""


def safe_ip_address(raw: str):
    """OPT-294-04: Parse IP address stripping whitespace and %iface link-local zone suffix."""
    s = (raw or "").strip()
    if "%" in s:
        s = s.split("%", 1)[0].strip()
    return _ip_mod.ip_address(s)


def safe_ip_network(raw: str, strict: bool = False):
    """OPT-294-04: Parse IP network stripping whitespace and %iface zone suffix."""
    s = (raw or "").strip()
    if "%" in s and "/" in s:
        addr_part, prefix = s.split("/", 1)
        s = f"{addr_part.split('%', 1)[0].strip()}/{prefix.strip()}"
    elif "%" in s:
        s = s.split("%", 1)[0].strip()
    return _ip_mod.ip_network(s, strict=strict)


def check_fakeip_cidr_conflict(fakeip_cidr: str = "198.18.0.0/15", local_cidrs=None) -> dict:
    """OPT-294-09: Pre-check dns_fakeip CIDR overlap against local bridge/Docker subnets."""
    conflicts = []
    try:
        fake_net = safe_ip_network(fakeip_cidr, strict=False)
    except Exception as exc:
        return {"ok": False, "fakeip_cidr": fakeip_cidr, "conflicts": [], "error": str(exc)}
    candidates = local_cidrs if local_cidrs is not None else ["192.168.0.0/16", "172.17.0.0/16", "10.0.0.0/8"]
    for c in candidates:
        try:
            net = safe_ip_network(str(c), strict=False)
            if fake_net.overlaps(net):
                conflicts.append(str(net))
        except Exception:
            continue
    return {
        "ok": len(conflicts) == 0,
        "fakeip_cidr": str(fake_net),
        "conflicts": conflicts,
        "checked_count": len(candidates),
    }


def sanitize_cross_arch_backup_fields(backup_data: dict):
    """OPT-294-10: Strip stale platform-specific interface names and cross-arch path leftovers."""
    if not isinstance(backup_data, dict):
        return {}, []
    cleaned = dict(backup_data)
    removed = []
    arch_keys = ("arch_bin_path", "singbox_arch_override", "legacy_iface_binding", "platform_kmod_dir")
    for k in arch_keys:
        if k in cleaned:
            cleaned.pop(k, None)
            removed.append(k)
    if isinstance(cleaned.get("ops_settings"), dict):
        ops = dict(cleaned["ops_settings"])
        for k in ("arch_bin_path", "platform_kmod_dir", "legacy_iface_binding"):
            if k in ops:
                ops.pop(k, None)
                removed.append(f"ops_settings.{k}")
        cleaned["ops_settings"] = ops
    return cleaned, removed


# === OPT-295-02 / 03 / 04 / 09 / 10: v2.9.5 Security, Quota & Resilience Primitives ===
import hmac as _hmac_mod
import json as _json_mod
import ssl as _ssl_mod


def create_strict_ssl_context() -> _ssl_mod.SSLContext:
    """OPT-295-02: Enforce TLSv1.2+ minimum version on SSLContext."""
    ctx = _ssl_mod.create_default_context()
    if hasattr(_ssl_mod, "TLSVersion") and hasattr(ctx, "minimum_version"):
        ctx.minimum_version = _ssl_mod.TLSVersion.TLSv1_2
    return ctx


def constant_time_token_equal(a, b) -> bool:
    """OPT-295-03: Constant-time string comparison via hmac.compare_digest."""
    sa = (a if isinstance(a, str) else str(a or "")).encode("utf-8", errors="ignore")
    sb = (b if isinstance(b, str) else str(b or "")).encode("utf-8", errors="ignore")
    return bool(sa) and bool(sb) and _hmac_mod.compare_digest(sa, sb)


def trim_history_ring_quota(records, max_bytes: int = 131072):
    """OPT-295-04: Enforce <=128KB ring-buffer persistence quota on history lists."""
    if not isinstance(records, list):
        return []
    out = list(records)
    while out:
        encoded = _json_mod.dumps(out, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if len(encoded) <= max_bytes:
            break
        out.pop(0)
    return out


def should_force_dns_ipv4_only(ipv6_upstream_ok: bool, ipv6_proxy: bool) -> bool:
    """OPT-295-09: Force ipv4_only DNS strategy when no public IPv6 upstream is active."""
    return (not bool(ipv6_upstream_ok)) and (not bool(ipv6_proxy))


def compute_homelink_reconnect_backoff_s(attempt: int, port_alive: bool) -> int:
    """OPT-295-10: Exponential reconnect backoff with secondary port availability check."""
    if not port_alive:
        return 60
    att = max(0, min(int(attempt or 0), 6))
    return min(300, 5 * (2 ** att))


# === OPT-296-01 / 02 / 03 / 09 / 10: v2.9.6 Lifecycle, FD, L7 & IPv6 Primitives ===
import signal as _sig_mod
import subprocess as _sp_mod
import tempfile as _tf_mod


def register_graceful_shutdown_signals(stop_event=None, cleanup_cb=None) -> list:
    """OPT-296-01: Register SIGTERM/SIGINT handlers to wake stop_event cleanly."""
    registered = []

    def _handler(_signum, _frame):
        if stop_event is not None and hasattr(stop_event, "set"):
            stop_event.set()
        if callable(cleanup_cb):
            try:
                cleanup_cb()
            except Exception:
                pass

    for sname in ("SIGTERM", "SIGINT"):
        sig = getattr(_sig_mod, sname, None)
        if sig is not None:
            try:
                _sig_mod.signal(sig, _handler)
                registered.append(sname)
            except Exception:
                pass
    return registered


def resolve_tmp_path(*parts) -> Path:
    """OPT-296-02: Centralize temporary paths via tempfile.gettempdir()."""
    base = Path(_tf_mod.gettempdir())
    for p in parts:
        base = base / str(p).lstrip("/")
    return base


def spawn_isolated_popen(cmd, **kwargs):
    """OPT-296-03: Spawn subprocess.Popen with close_fds=True to prevent FD inheritance."""
    opts = dict(kwargs)
    opts["close_fds"] = True
    return _sp_mod.Popen(cmd, **opts)


def classify_l7_challenge_status(http_code: int, body_snippet: str = "") -> dict:
    """OPT-296-09: Isolate 403/429 challenge responses from hard node failure."""
    code = int(http_code or 0)
    body = (body_snippet or "").lower()
    if code == 429 or "rate limit" in body or "too many requests" in body:
        return {"state": "rate_limited", "is_challenge": True, "http_code": code}
    if code == 403 and ("cloudflare" in body or "captcha" in body or "challenge" in body):
        return {"state": "challenge_403", "is_challenge": True, "http_code": code}
    if 200 <= code < 400:
        return {"state": "ok", "is_challenge": False, "http_code": code}
    return {"state": "error", "is_challenge": False, "http_code": code}


def should_suppress_cn_aaaa(ipv6_proxy: bool, is_cn: bool) -> bool:
    """OPT-296-10: Suppress CN AAAA latency when ipv6_proxy is disabled."""
    return (not bool(ipv6_proxy)) and bool(is_cn)
# === v2.9.7 (r75) OPT-297-10: Bypass IPv6 RA Conflict & Client Gateway Drift Persistent Alerts ===
RA_GATEWAY_ALERTS_FILENAME = "ra_gateway_alerts.json"


def record_bypass_ra_and_gateway_drift(
    conf_dir: Path,
    ra_routers: list | None = None,
    expected_gw_v4: str = "",
    observed_gw_v4: str = "",
    client_ip: str = "",
    max_entries: int = 32,
) -> dict:
    """OPT-297-10: Detect and persist bypass-router IPv6 RA conflicts and client gateway drift."""
    conf_dir = Path(conf_dir)
    conf_dir.mkdir(parents=True, exist_ok=True)
    alert_file = conf_dir / RA_GATEWAY_ALERTS_FILENAME
    now_ts = int(time.time())
    ra_list = [str(x).strip() for x in (ra_routers or []) if str(x).strip()]
    ra_conflict = len(set(ra_list)) > 1
    gw_exp = str(expected_gw_v4 or "").strip()
    gw_obs = str(observed_gw_v4 or "").strip()
    gw_drift = bool(gw_exp and gw_obs and gw_exp != gw_obs)

    existing = []
    if alert_file.is_file():
        try:
            loaded = json.loads(alert_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("alerts"), list):
                existing = list(loaded["alerts"])
        except (OSError, ValueError, TypeError):
            existing = []

    new_events = []
    if ra_conflict:
        new_events.append({
            "ts": now_ts,
            "kind": "ipv6_ra_conflict",
            "severity": "warn",
            "ra_routers": sorted(set(ra_list)),
            "message": f"检测到多台 IPv6 RA 路由器通告冲突 ({len(set(ra_list))} 个源): {', '.join(sorted(set(ra_list))[:4])}",
        })
    if gw_drift:
        new_events.append({
            "ts": now_ts,
            "kind": "client_gateway_drift",
            "severity": "warn",
            "client_ip": str(client_ip or "").strip(),
            "expected_gateway": gw_exp,
            "observed_gateway": gw_obs,
            "message": f"检测到客户端网关漂移 ({client_ip or 'LAN'}): 期望 {gw_exp}，实测 {gw_obs}",
        })

    combined = (existing + new_events)[-max(1, int(max_entries)):]
    payload = {
        "schema": "ra_gateway_alerts_v1",
        "updated_ts": now_ts,
        "ra_conflict_active": ra_conflict,
        "gateway_drift_active": gw_drift,
        "total_alerts": len(combined),
        "alerts": combined,
    }
    tmp_p = conf_dir / f".{RA_GATEWAY_ALERTS_FILENAME}.tmp.{os.getpid()}"
    tmp_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_p, alert_file)
    return payload

def check_bypass_dnsmasq_localservice(ops: dict[str, Any] | None = None, localservice: Any = None) -> dict[str, Any]:
    """OPT-299-11: Check dhcp.@dnsmasq[0].localservice=1 risk in bypass/onearm topology."""
    cfg = ops if isinstance(ops, dict) else {}
    topo = str(cfg.get("topology_mode") or "auto").lower()
    is_bypass = topo in ("bypass", "onearm")
    if localservice is None:
        try:
            r = subprocess.run(["uci", "-q", "get", "dhcp.@dnsmasq[0].localservice"], capture_output=True, text=True, timeout=1)
            localservice = (r.stdout or "").strip() if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            localservice = ""
    ls_on = str(localservice).strip().lower() in ("1", "true", "yes", "on")
    risk = bool(is_bypass and ls_on)
    msg = "旁路由模式下主/本机 dnsmasq 开启了 localservice=1，跨网段或虚拟口 DNS 查询可能被静默拒绝，建议设为 0。" if risk else "dnsmasq localservice 检查正常。"
    return {"ok": True, "bypass_mode": is_bypass, "localservice_on": ls_on, "risk": risk, "message": msg}


def check_bypass_gateway_arp_reachability(gateway_ip: str = "", arp_text: str | None = None) -> dict[str, Any]:
    """OPT-300-10: Check bypass/one-arm upstream gateway ARP neighbor reachability (REACHABLE/STALE vs FAILED)."""
    gw = str(gateway_ip or "").strip()
    raw = arp_text
    if raw is None and gw:
        try:
            r = subprocess.run(["ip", "neigh", "show", gw], capture_output=True, text=True, timeout=1)
            raw = (r.stdout or "").strip() if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            raw = ""
    raw_s = str(raw or "").strip()
    upper = raw_s.upper()
    reachable = any(tok in upper for tok in ("REACHABLE", "STALE", "DELAY", "PERMANENT"))
    failed = ("FAILED" in upper or "INCOMPLETE" in upper) and not reachable
    if not gw:
        return {"ok": True, "gateway": "", "reachable": True, "state": "skipped", "message": "未指定旁路由上游网关，跳过 ARP 可达性检测。"}
    state = "reachable" if reachable else ("failed" if failed else "unknown")
    msg = f"上游网关 {gw} ARP 邻居状态正常 ({state})" if reachable else f"上游网关 {gw} ARP 不可达 ({state})，请检查旁路由网线、VLAN 或主路由 ARP 表。"
    return {"ok": not failed, "gateway": gw, "reachable": reachable, "state": state, "raw": raw_s, "message": msg}
def check_fakeip_vpn_docker_route_conflict(
    fakeip_cidr_v4: str = "198.18.0.0/15",
    fakeip_cidr_v6: str = "fc00::/18",
    route_text: Optional[str] = None,
) -> dict:
    """OPT-301-04: Detect routing table conflicts between Fake-IP ranges and local VPN/Docker interfaces."""
    txt = str(route_text or "")
    conflicts = []
    if txt.strip():
        net4 = ipaddress.ip_network(fakeip_cidr_v4, strict=False)
        for raw_line in txt.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            m_cidr = re.search(r"\b(\d+\.\d+\.\d+\.\d+(?:/\d+)?)\b", line)
            if m_cidr:
                try:
                    c_net = ipaddress.ip_network(m_cidr.group(1), strict=False)
                    if c_net.overlaps(net4) and any(k in line.lower() for k in ("docker", "wg", "tun", "tailscale", "zerotier", "br-")):
                        conflicts.append({"family": "ipv4", "cidr": str(c_net), "line": line})
                except ValueError:
                    pass
            if "fc00:" in line.lower() and any(k in line.lower() for k in ("docker", "wg", "tun", "tailscale", "zerotier", "br-")):
                conflicts.append({"family": "ipv6", "cidr": fakeip_cidr_v6, "line": line})
    return {
        "ok": len(conflicts) == 0,
        "fakeip_v4": fakeip_cidr_v4,
        "fakeip_v6": fakeip_cidr_v6,
        "conflicts": conflicts,
        "warning": (f"检测到 {len(conflicts)} 条与 Fake-IP 网段重叠的本地 VPN/Docker 路由" if conflicts else ""),
    }


def check_bypass_dhcp_option_consistency(uci_dhcp_text: Optional[str] = None, lan_ip: str = "") -> dict:
    """OPT-301-10: Verify LAN DHCP Option 3 (gateway) and Option 6 (DNS) consistency for bypass mode."""
    txt = str(uci_dhcp_text or "")
    opt3 = re.findall(r"3,([0-9.]+)", txt)
    opt6 = re.findall(r"6,([0-9.]+)", txt)
    issues = []
    if lan_ip:
        if opt3 and lan_ip not in opt3:
            issues.append(f"DHCP Option 3 网关 ({opt3[0]}) 与旁路由 LAN IP ({lan_ip}) 不一致")
        if opt6 and lan_ip not in opt6:
            issues.append(f"DHCP Option 6 DNS ({opt6[0]}) 与旁路由 LAN IP ({lan_ip}) 不一致")
    return {
        "ok": len(issues) == 0,
        "option_3": opt3,
        "option_6": opt6,
        "lan_ip": lan_ip,
        "issues": issues,
        "hint": ("; ".join(issues) if issues else "旁路由 LAN DHCP Option 3/6 配置一致"),
    }


def check_bypass_rp_filter_risk(sysctl_values: Optional[dict] = None, sysctl_d_dir: Optional[str] = "/etc/sysctl.d") -> dict:
    """OPT-302-10 & OPT-304-10: Check net.ipv4.conf.*.rp_filter runtime values AND /etc/sysctl.d/ persistence."""
    vals = dict(sysctl_values or {})
    if not vals:
        for iface in ("all", "default", "br-lan"):
            p = Path(f"/proc/sys/net/ipv4/conf/{iface}/rp_filter")
            if p.is_file():
                try:
                    vals[f"net.ipv4.conf.{iface}.rp_filter"] = int(p.read_text(encoding="utf-8").strip())
                except (OSError, ValueError):
                    pass
    strict_ifaces = []
    for k, v in vals.items():
        try:
            if int(v) == 1:
                strict_ifaces.append(k)
        except (TypeError, ValueError):
            pass
    persisted_vals = {}
    if sysctl_d_dir:
        sd = Path(sysctl_d_dir)
        if sd.is_dir():
            for cf in sorted(sd.glob("*.conf")):
                try:
                    for raw_ln in cf.read_text(encoding="utf-8", errors="ignore").splitlines():
                        ln = raw_ln.split("#", 1)[0].strip()
                        if "=" in ln and "rp_filter" in ln:
                            kk, vv = [x.strip() for x in ln.split("=", 1)]
                            try:
                                persisted_vals[kk] = int(vv)
                            except ValueError:
                                pass
                except OSError:
                    pass
    missing_persist = [k for k in strict_ifaces if persisted_vals.get(k) not in (0, 2)]
    fix_cmds = [f"sysctl -w {k}=2" for k in strict_ifaces]
    persist_cmds = [f'echo "{k}=2" >> /etc/sysctl.d/99-ai-link.conf' for k in missing_persist]
    return {
        "ok": len(strict_ifaces) == 0,
        "strict_rp_filter_keys": strict_ifaces,
        "fix_commands": fix_cmds,
        "persisted_rp_filter": persisted_vals,
        "missing_persistence_keys": missing_persist,
        "persist_commands": persist_cmds,
        "persistent_ok": len(missing_persist) == 0,
        "recommended": "0 or 2 (loose mode) for bypass/side-router",
    }


def cleanup_run_dir_tmpfs_if_low(run_dir: str = "/var/run/ai-link", min_free_pct: float = 15.0) -> dict:
    """OPT-304-06: Truncate oversized logs & prune temporary cache files under /var/run/ai-link/ when headroom < 15%."""
    p = Path(run_dir)
    if not p.is_dir():
        return {"ok": True, "cleaned": False, "removed_files": 0, "truncated_logs": 0, "freed_bytes": 0}
    removed = 0
    truncated = 0
    freed = 0
    for item in list(p.iterdir()):
        try:
            if not item.is_file():
                continue
            name = item.name
            if name.endswith(".tmp") or name.startswith("tmp_cache"):
                sz = item.stat().st_size
                item.unlink()
                removed += 1
                freed += sz
            elif name.endswith(".log"):
                sz = item.stat().st_size
                if sz > 262144:
                    data = item.read_bytes()[-65536:]
                    item.write_bytes(data)
                    truncated += 1
                    freed += max(0, sz - len(data))
        except OSError:
            pass
    return {"ok": True, "cleaned": (removed > 0 or truncated > 0), "removed_files": removed, "truncated_logs": truncated, "freed_bytes": freed}


def check_run_dir_tmpfs_headroom(run_dir: str = "/var/run/ai-link", min_free_mb: float = 8.0, auto_cleanup: bool = False, min_free_pct: float = 15.0) -> dict:
    """OPT-303-05 & OPT-304-06: Monitor tmpfs free headroom & trigger auto cleanup if free < 15%."""
    p = Path(run_dir)
    if not p.exists():
        p = Path("/tmp")
    free_pct = -1.0
    try:
        st = os.statvfs(str(p))
        free_mb = round((st.f_bavail * st.f_frsize) / (1024 * 1024), 2)
        if st.f_blocks > 0:
            free_pct = round((st.f_bavail / st.f_blocks) * 100.0, 2)
    except OSError:
        free_mb = -1.0
    low_pct = (free_pct >= 0 and free_pct < float(min_free_pct))
    cleanup_res = cleanup_run_dir_tmpfs_if_low(str(p), min_free_pct=min_free_pct) if (auto_cleanup and low_pct) else {"cleaned": False, "removed_files": 0, "truncated_logs": 0, "freed_bytes": 0}
    return {
        "ok": (free_mb < 0 or free_mb >= min_free_mb) and not low_pct,
        "free_mb": free_mb,
        "min_free_mb": min_free_mb,
        "free_pct": free_pct,
        "min_free_pct": float(min_free_pct),
        "auto_cleanup": cleanup_res,
        "path": str(p),
    }


if "check_bypass_rp_filter_risk" not in __all__:
    __all__.append("check_bypass_rp_filter_risk")

if "check_run_dir_tmpfs_headroom" not in __all__:
    __all__.append("check_run_dir_tmpfs_headroom")

if "cleanup_run_dir_tmpfs_if_low" not in __all__:
    __all__.append("cleanup_run_dir_tmpfs_if_low")


_SENSITIVE_DIAG_KEYS = frozenset({
    "token", "panel_token", "auth_token", "password", "panel_password_hash",
    "uuid", "secret", "homelink_secret", "private_key", "api_key", "subscription_url",
})


def redact_url_credentials(url_str: str) -> str:
    """OPT-306-04: Mask inline user:pass@ and sensitive query params in URLs."""
    s = str(url_str or "")
    if "://" not in s:
        return s
    s = re.sub(r"(://)([^/@\s:]+):([^/@\s]+)@", r"\1***:***@", s)
    s = re.sub(r"([?&](?:token|key|secret|password|auth|access_token)=)([^&#\s]+)", r"\1***REDACTED***", s, flags=re.I)
    return s


def redact_diag_snapshot(data):
    """OPT-305-04 / OPT-306-04: Recursively mask sensitive credentials & URL params in diagnostic snapshots."""
    if isinstance(data, dict):
        out = {}
        for k, v in data.items():
            kl = str(k).lower()
            if kl in _SENSITIVE_DIAG_KEYS or kl.endswith("_token") or kl.endswith("_secret") or kl.endswith("_password"):
                out[k] = "***REDACTED***" if v not in (None, "", False) else v
            else:
                out[k] = redact_diag_snapshot(v)
        return out
    if isinstance(data, list):
        return [redact_diag_snapshot(item) for item in data]
    if isinstance(data, str) and "://" in data:
        return redact_url_credentials(data)
    return data


def summarize_probe_latency_health(delays_ms) -> dict:
    """OPT-306-07: Compute P50/P95/jitter health summary from probe latency samples."""
    vals = sorted(float(x) for x in (delays_ms or []) if isinstance(x, (int, float)) and float(x) > 0)
    total = len(list(delays_ms or []))
    if not vals:
        return {"count": total, "valid_count": 0, "p50_ms": 0.0, "p95_ms": 0.0, "jitter_ms": 0.0, "grade": "empty"}
    n = len(vals)
    p50 = vals[min(n - 1, int((n - 1) * 0.50))]
    p95 = vals[min(n - 1, int((n - 1) * 0.95))]
    jitter = round(max(0.0, p95 - p50), 1)
    grade = "excellent" if p95 <= 120.0 else ("good" if p95 <= 280.0 else "degraded")
    return {
        "count": total,
        "valid_count": n,
        "p50_ms": round(p50, 1),
        "p95_ms": round(p95, 1),
        "jitter_ms": jitter,
        "grade": grade,
    }


def check_singbox_version_compat(version_str: str = None) -> dict:
    """OPT-305-07: Verify sing-box runtime version >= 1.12.0 (recommend 1.14+)."""
    raw = str(version_str or "").strip()
    if not raw:
        try:
            proc = subprocess.run(["sing-box", "version"], capture_output=True, text=True, timeout=3)
            raw = (proc.stdout or proc.stderr or "").strip()
        except (OSError, subprocess.SubprocessError):
            raw = ""
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", raw)
    if not m:
        return {"ok": True, "detected": False, "version": "", "recommended": "1.14+", "warning": "sing-box version unavailable"}
    maj, min_v, pat = int(m.group(1)), int(m.group(2)), int(m.group(3))
    ver_s = f"{maj}.{min_v}.{pat}"
    ok = (maj, min_v) >= (1, 12)
    warn = "" if (maj, min_v) >= (1, 14) else ("建议升级至 sing-box 1.14+ 以获得最佳规则集兼容性" if ok else f"sing-box {ver_s} 低于最低兼容要求 1.12.0")
    return {"ok": ok, "detected": True, "version": ver_s, "recommended": "1.14+", "warning": warn}


if "redact_diag_snapshot" not in __all__:
    __all__.append("redact_diag_snapshot")

if "check_singbox_version_compat" not in __all__:
    __all__.append("check_singbox_version_compat")

if "redact_url_credentials" not in __all__:
    __all__.append("redact_url_credentials")

if "summarize_probe_latency_health" not in __all__:
    __all__.append("summarize_probe_latency_health")


def audit_pool_switch_churn(events, window_s: int = 3600, max_switches: int = 12, now_ts: float = None) -> dict:
    """OPT-307-04: Detect excessive auto-pool failover churn within sliding window."""
    now = float(now_ts if now_ts is not None else time.time())
    evs = [e for e in (events or []) if isinstance(e, dict)]
    recent = [e for e in evs if (now - float(e.get("ts") or 0.0)) <= float(max(60, window_s))]
    cnt = len(recent)
    churning = cnt > int(max_switches)
    rec = "节点切换频率过高，建议检查上游线路稳定性或适当提高防抖窗口" if churning else ""
    return {"ok": not churning, "count": cnt, "total": len(evs), "window_s": int(window_s), "churning": churning, "recommendation": rec}


def compute_low_mem_readiness(rss_mb: float, tmpfs_free_mb: float) -> dict:
    """OPT-307-07: Evaluate daemon RSS & tmpfs headroom for low-memory OpenWrt routers."""
    rss = max(0.0, float(rss_mb or 0.0))
    tmp_free = max(0.0, float(tmpfs_free_mb or 0.0))
    if rss > 160.0 or (tmp_free > 0.0 and tmp_free < 8.0):
        tier = "critical"
        ok = False
        hint = "内存或 tmpfs 空间吃紧，建议减少订阅节点数或启用日志自动清理"
    elif rss > 110.0 or (tmp_free > 0.0 and tmp_free < 20.0):
        tier = "tight"
        ok = True
        hint = "内存余量偏紧，建议关注后台探测并发数"
    else:
        tier = "healthy"
        ok = True
        hint = ""
    return {"ok": ok, "tier": tier, "rss_mb": round(rss, 2), "tmpfs_free_mb": round(tmp_free, 2), "hint": hint}


if "audit_pool_switch_churn" not in __all__:
    __all__.append("audit_pool_switch_churn")

if "compute_low_mem_readiness" not in __all__:
    __all__.append("compute_low_mem_readiness")
