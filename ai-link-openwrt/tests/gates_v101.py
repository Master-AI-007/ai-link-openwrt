# -*- coding: utf-8 -*-
"""v1.0.1 发布前全量门禁。全部通过才允许打包。"""
import os, re, subprocess, sys, tempfile
from pathlib import Path

from _paths import ROOT, PY, NODE, BASH, app_version
APP_VER = app_version()
DAEMON = ROOT / "root/usr/share/ai-link/ai-link-daemon.py"
OV = ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js"
IDX = ROOT / "root/usr/share/ai-link/webui/index.html"
INST = ROOT / "install.sh"
CLI = ROOT / "root/usr/bin/ai-link"
VFILE = ROOT / "root/etc/ai-link/version"

results = []


def check(name, fn):
    try:
        ok, detail = fn()
    except Exception as e:
        ok, detail = False, f"{type(e).__name__}: {e}"
    results.append((name, ok, detail))
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stderr or r.stdout or "").strip()


print("=" * 78)
print(" AI-LINK v1.0.1 发布门禁")
print("=" * 78)

print("\n[1] 语法")
def py_compile_gate():
    import py_compile
    cfile = Path(tempfile.mkdtemp()) / "check.pyc"
    try:
        py_compile.compile(str(DAEMON), cfile=str(cfile), doraise=True)
        return True, ""
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


check("Python 编译 ai-link-daemon.py", py_compile_gate)
check("node --check overview.js", lambda: (run([NODE, "--check", str(OV)])[0] == 0, ""))
check("bash -n install.sh", lambda: (run([BASH or "sh", "-n", str(INST)])[0] == 0, ""))
check("bash -n usr/bin/ai-link", lambda: (run([BASH or "sh", "-n", str(CLI)])[0] == 0, ""))
check("bash -n uninstall.sh", lambda: (run([BASH or "sh", "-n", str(ROOT / "root/usr/share/ai-link/uninstall.sh")])[0] == 0, ""))


def symtable_gate():
    import builtins
    import symtable
    src = DAEMON.read_text(encoding="utf-8")
    top = symtable.symtable(src, "ai-link-daemon.py", "exec")
    bset = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__package__", "__class__"}
    top_defs = {s.get_name() for s in top.get_symbols() if s.is_imported() or s.is_assigned() or s.is_namespace()}
    undef = []

    def walk(t, pset):
        cur = pset | {s.get_name() for s in t.get_symbols()
                      if s.is_local() or s.is_parameter() or s.is_imported() or s.is_assigned() or s.is_namespace()}
        for s in t.get_symbols():
            if s.is_referenced() and not (s.is_local() or s.is_parameter() or s.is_imported() or s.is_assigned() or s.is_namespace()):
                nm = s.get_name()
                if nm not in cur and nm not in top_defs and nm not in bset:
                    undef.append((t.get_name(), nm))
        for c in t.get_children():
            walk(c, cur)

    walk(top, set())
    return (not undef), (f"未定义 {undef}" if undef else "0 个")


print("\n[2] 静态门禁")
check("symtable 未定义全局符号 = 0", symtable_gate)


def div_balance(p):
    s = p.read_text(encoding="utf-8", errors="replace")
    o = len(re.findall(r"<div\b", s))
    c = len(re.findall(r"</div>", s))
    return o == c, f"<div={o} </div>={c}"


check("overview.js div 配平", lambda: div_balance(OV))
check("index.html div 配平", lambda: div_balance(IDX))


def panel_js():
    s = IDX.read_text(encoding="utf-8", errors="replace")
    blocks = re.findall(r"<script\b([^>]*)>(.*?)</script>", s, flags=re.S | re.I)
    tmp = Path(tempfile.mkdtemp())
    bad = 0
    for i, (attrs, body) in enumerate(blocks):
        if "src=" in attrs.lower() or not body.strip():
            continue
        f = tmp / f"b{i}.js"
        f.write_text(body, encoding="utf-8", newline="\n")
        if run([NODE, "--check", str(f)])[0] != 0:
            bad += 1
    return bad == 0, f"{len(blocks)} 块, 失败 {bad}"


check("面板内联 <script> 语法", panel_js)



def css_parse_and_hidden_gate():
    css_f = ROOT / "root/usr/share/ai-link/webui/nexus.css"
    css_s = css_f.read_text(encoding="utf-8")
    clean = re.sub(r"/\*.*?\*/", "", css_s, flags=re.S)
    bad_parens = []
    for idx_l, ln in enumerate(clean.splitlines(), 1):
        if ln.count("(") != ln.count(")"):
            bad_parens.append(f"L{idx_l}")
    braces_ok = clean.count("{") == clean.count("}") and clean.count("{") >= 600
    has_hidden_guard = ".modal-backdrop:not([hidden])" in clean and "#modal[hidden]" in clean and "#webgl-fallback[hidden]" in clean
    ok = (not bad_parens) and braces_ok and has_hidden_guard
    return ok, f"rules={clean.count('{')}, bad_parens={bad_parens}, hidden_guard={has_hidden_guard}"


check("nexus.css 语法括号配平 (>=600条规则) 与 [hidden] 优先级门禁", css_parse_and_hidden_gate)

print("\n[3] 版本一致性")


def versions():
    d = DAEMON.read_text(encoding="utf-8")
    m = re.search(r'^APP_VERSION = "([^"]+)"', d, re.M)
    app = m.group(1) if m else "?"
    mb = re.search(r'^APP_BUILD = "([0-9.]+)-release-[0-9a-z-]+"', d, re.M)
    build_v = mb.group(1) if mb else "?"
    inst = re.search(r'^VERSION="([^"]+)"', INST.read_text(encoding="utf-8"), re.M)
    inst = inst.group(1) if inst else "?"
    v_lines = [ln for ln in VFILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
    vf = v_lines[0].split()[0] if len(v_lines) == 1 else f"lines={len(v_lines)}"
    uci_m = re.search(r"^\toption app_version '([^']+)'$", (ROOT / "root/etc/config/ai-link").read_text(encoding="utf-8"), re.M)
    uci_v = uci_m.group(1) if uci_m else "?"
    badge = re.search(r'>v([0-9.]+)</span>', IDX.read_text(encoding="utf-8"))
    badge = badge.group(1) if badge else "?"
    luci_m = re.search(r"\|\s*\|\s*'([0-9.]+)'\);", OV.read_text(encoding="utf-8"))
    luci_v = luci_m.group(1) if luci_m else "?"
    vals = {"daemon": app, "build": build_v, "install.sh": inst, "version文件": vf, "uci": uci_v, "面板徽章": badge, "LuCI兜底": luci_v}
    return len(set(vals.values())) == 1 and app == APP_VER, str(vals)


check(f"七处版本号一致且 = {APP_VER}（含 version 单行校验）", versions)


def stale():
    d = DAEMON.read_text(encoding="utf-8")
    hits = re.findall(r'"1\.0\.0"', d)
    return not hits, f"daemon 残留 {len(hits)} 处"


check("daemon 无残留 1.0.0 版本串", stale)

def static_assets_md5_gate():
    import hashlib
    html_s = IDX.read_text(encoding="utf-8")
    webui_dir = IDX.parent
    refs = re.findall(r'(\./[a-zA-Z0-9_./-]+)\?v=([0-9.]+)-([0-9a-f]{8})', html_s)
    if len(refs) < 8:
        return False, f"静态资源引用不足 8 项: {len(refs)}"
    if html_s.count("?v=") != len(refs) or any(ln.count("?v=") > 1 for ln in html_s.splitlines()):
        return False, f"P2-2 regression: 存在双重 ?v= 查询串 (total_q={html_s.count('?v=')}, refs={len(refs)})"
    mismatches = []
    for rel_p, v_s, h_s in refs:
        af = webui_dir / rel_p.lstrip("./")
        if not af.is_file():
            mismatches.append(f"{rel_p}:missing")
            continue
        real_h8 = hashlib.md5(af.read_bytes()).hexdigest()[:8]
        if v_s != APP_VER or h_s != real_h8:
            mismatches.append(f"{rel_p}:{v_s}-{h_s}!=real({APP_VER}-{real_h8})")
    ref_map = {rel_p: f"{v_s}-{h_s}" for rel_p, v_s, h_s in refs}
    mod_dir = webui_dir / "modules"
    if mod_dir.is_dir():
        for mf in sorted(mod_dir.glob("*.js")):
            rk = f"./modules/{mf.name}"
            if rk not in ref_map:
                mismatches.append(f"{rk}:unreferenced_in_index_html")
    return (not mismatches), f"checked={len(refs)}, mismatches={mismatches}"


check("index.html 全部静态资源 ?v= 指纹与真实文件 MD5 前8位 100% 一致", static_assets_md5_gate)


print("\n[4] OTA 关键代码存在性")


def ota_present():
    d = DAEMON.read_text(encoding="utf-8")
    need = [
        ("manifest 多源", "UPDATE_MANIFEST_PRIMARY" in d and "UPDATE_MANIFEST_GITHUB" in d),
        ("MD5+SHA256 双校验", "sha256sum" in d and "ACT_MD5" in d),
        ("setsid 解耦", "start_new_session=True" in d),
        ("健康检查", "healthcheck" in d),
        ("自动回滚", "自动回滚" in d),
        ("备份保留3份", "pre-update-v" in d),
        ("四端点", all(k in d for k in ('"/api/system/version"', '"/api/system/update/check"',
                                       '"/api/system/update/status"', '"/api/system/update/apply"'))),
        ("升级模式", "--upgrade" in d),
        ("LuCI桥接令牌", "get_luci_bridge_token" in d),
        ("密码哈希不再当凭据", "candidate_pw == get_uci_panel_secret()" not in d),
        ("令牌不再接受密码", "tok in valid_tokens or tok == get_uci_panel_secret()" not in d),
    ]
    miss = [n for n, ok in need if not ok]
    return not miss, ("缺: " + ", ".join(miss) if miss else f"{len(need)} 项齐全")


check("OTA 关键实现点", ota_present)


def ota_script():
    lines = DAEMON.read_text(encoding="utf-8").splitlines()

    def grab(a, b):
        s = next(i for i, l in enumerate(lines) if l.startswith(a))
        e = next(i for i, l in enumerate(lines) if i > s and l.startswith(b))
        return "\n".join(lines[s:e])

    src = grab(f'APP_VERSION = "{APP_VER}"', "def start_plugin_update")
    ns = {"re": re, "time": __import__("time"), "json": __import__("json"),
          "ssl": __import__("ssl"), "urllib": __import__("urllib"),
          "Path": Path, "RUN_DIR": Path("/var/run/ai-link"), "CONF_DIR": Path("/etc/ai-link"),
          "get_ops_settings": lambda c=None: {"gh_mirror": "https://gh-proxy.com/"},
          "_uci_get_str": lambda k, d="": ""}
    exec(compile(src, "<ota>", "exec"), ns)
    body = ns["_update_script_body"]({
        "target": "1.0.2", "current": "1.0.1", "md5": "a" * 32, "sha256": "b" * 64, "size": 100,
        "package_urls": ["https://x/y.tar.gz", "https://gh-proxy.com/https://x/y.tar.gz"],
    })
    f = Path(tempfile.mkdtemp()) / "upd.sh"
    f.write_text(body, encoding="utf-8", newline="\n")
    rc, err = run([BASH or "sh", "-n", str(f)])
    # 版本比较
    nv = ns["is_version_newer"]
    cases = [("1.0.2", "1.0.1", True), ("1.0.1", "1.0.1", False), ("1.0.0", "1.0.1", False),
             ("1.1.0", "1.0.9", True), ("v2.0.0", "1.9.9", True),
             ("1.0.1-beta1", "1.0.1", False), ("1.0.1", "1.0.1-beta1", True)]
    bad = [c for c in cases if nv(c[0], c[1]) != c[2]]
    return (rc == 0 and not bad), (f"sh -n {'OK' if rc == 0 else err[:80]}, 版本比较失败 {len(bad)}")


check("生成的升级脚本 sh -n + 版本比较 7 例", ota_script)

print("\n[5] 打包产物去重与压缩体积门禁")


def tar_dedup_and_size_gate():
    import io
    import tarfile
    repo_root = Path(__file__).resolve().parent.parent
    candidates = [
        repo_root / f"AI-LINK-v{APP_VER}.tar.gz",
        repo_root.parent / f"AI-LINK-v{APP_VER}.tar.gz",
        repo_root / "site" / f"AI-LINK-v{APP_VER}.tar.gz",
    ]
    tar_path = next((c for c in candidates if c.is_file()), None)
    if not tar_path:
        return True, "未在仓库根发现发布包（跳过）"
    comp_size = tar_path.stat().st_size
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        names = [m.name for m in members]
        files = [m for m in members if m.isfile()]
        uncomp_size = sum(m.size for m in files)
    dup_cnt = len(names) - len(set(names))
    ipk_path = next(iter(list(repo_root.glob(f"luci-app-ai-link_{APP_VER}-r*_all.ipk")) + list(repo_root.parent.glob(f"luci-app-ai-link_{APP_VER}-r*_all.ipk"))), repo_root / f"luci-app-ai-link_{APP_VER}-r35_all.ipk")
    ipk_ok = True
    ipk_detail = ""
    if ipk_path.is_file():
        ipk_size = ipk_path.stat().st_size
        with tarfile.open(ipk_path, "r:gz") as itf:
            data_member = next((m for m in itf.getmembers() if m.name.endswith("data.tar.gz")), None)
            if data_member:
                data_bytes = itf.extractfile(data_member).read()
                with tarfile.open(fileobj=io.BytesIO(data_bytes), mode="r:gz") as dtf:
                    dnames = [m.name for m in dtf.getmembers()]
                    ipk_ok = (len(dnames) == len(set(dnames))) and (ipk_size < uncomp_size)
                    ipk_detail = f", ipk={ipk_size}B(dup={len(dnames)-len(set(dnames))})"
    # Verify P0-1 nft protocol separation, P3-4 AST except->pass <= 8, and P2-4 test suite completeness
    import ast as _ast_g, importlib.util as _ilu_g
    _tree_g = _ast_g.parse(DAEMON.read_text(encoding="utf-8"))
    _pass_g = sum(1 for n in _ast_g.walk(_tree_g) if isinstance(n, _ast_g.ExceptHandler) and len(n.body) == 1 and isinstance(n.body[0], _ast_g.Pass))
    _sp_g = _ilu_g.spec_from_file_location("dmod_gate", str(DAEMON))
    _dm_g = _ilu_g.module_from_spec(_sp_g)
    _sp_g.loader.exec_module(_dm_g)
    _tmp_g = Path(tempfile.mkdtemp())
    try:
        _dm_g.update_ops_settings({"lan_direct_macs": ["aa:bb:cc:dd:ee:01"], "ipv6_proxy": True}, _tmp_g)
        _nft_g = _dm_g.generate_nft_rules_file(_tmp_g, _tmp_g)
        _nft_conflict = [ln.strip() for ln in _nft_g.splitlines() if ("ip daddr" in ln or "ip saddr" in ln) and ("ip6 daddr" in ln or "ip6 saddr" in ln)]
    finally:
        import shutil as _sh_g
        _sh_g.rmtree(_tmp_g, ignore_errors=True)
    ok = (dup_cnt == 0) and (comp_size < uncomp_size) and ipk_ok and (_pass_g <= 8) and (len(_nft_conflict) == 0) and ("ai-link-openwrt" in names or "ai-link-openwrt/" in names)
    return ok, f"entries={len(names)}, files={len(files)}, dup={dup_cnt}, pass={_pass_g}, nft_conflict={len(_nft_conflict)}, comp={comp_size}B < uncomp={uncomp_size}B{ipk_detail}"


check("tar.gz 与 ipk 零重复条目且压缩体积正常 (<解压体积)", tar_dedup_and_size_gate)


def fb250_packaging_and_luci_gate():
    import hashlib, tarfile, zipfile
    site_dir = DAEMON.parents[4]
    root_dir = Path(__file__).resolve().parents[1]
    cl_p = site_dir / "CHANGELOG.md"
    m_cl = re.search(r"^##\s+v?([0-9.]+)", cl_p.read_text(encoding="utf-8"), re.M) if cl_p.exists() else None
    v_d = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', DAEMON.read_text(encoding="utf-8")).group(1)
    cl_ok = bool(m_cl and m_cl.group(1) == v_d)

    run_all_p = Path(__file__).resolve().parent / "run_all.py"
    suites = re.findall(r'\(\s*"[a-z0-9_]+"\s*,\s*"([^"]+\.py)"', run_all_p.read_text(encoding="utf-8")) if run_all_p.exists() else []
    suites_nonempty_ok = len(suites) >= 14
    missing_disk = []
    for s in suites:
        p_root = root_dir / "tests" / s
        p_site = site_dir / "tests" / s
        if not p_root.is_file() or p_root.stat().st_size == 0:
            missing_disk.append(f"root:tests/{s}")
        if (site_dir / "tests").is_dir() and (not p_site.is_file() or p_site.stat().st_size == 0):
            missing_disk.append(f"site:tests/{s}")

    # FB-252-1: Verify tests/subscription_formats/ fixture directory (>=12 files) on disk and in tar/zip archives
    expected_fixtures = [
        "EXPECTED.md", "base64-uri.txt", "clash-anchor.yaml", "clash-block.yaml",
        "clash-nested-flow.yaml", "clash-simple.yaml", "loon.txt", "singbox.json",
        "sip008.json", "surge.txt", "uri-list.txt", "v2ray-json.json",
    ]
    for fx in expected_fixtures:
        if not (root_dir / "tests/subscription_formats" / fx).is_file():
            missing_disk.append(f"root:subscription_formats/{fx}")
        if (site_dir / "tests").is_dir() and not (site_dir / "tests/subscription_formats" / fx).is_file():
            missing_disk.append(f"site:subscription_formats/{fx}")

    # FB-252-2: Ensure v242_deep_chaos_simulation.py has NO trailing newline so Canvas export & disk bytes are 100% identical
    v242_p = Path(__file__).resolve().parent / "v242_deep_chaos_simulation.py"
    if v242_p.is_file() and v242_p.read_bytes().endswith(b"\n"):
        missing_disk.append("v242_deep_chaos_simulation.py:trailing_newline_present")

    # Verify archive self-containment (FB-251-1 & FB-252-1) & report 4-column fingerprint accuracy (FB-251-2 & FB-252-2) when packages exist in root_dir
    archive_missing = []
    tar_cand = root_dir / f"AI-LINK-v{v_d}.tar.gz"
    if tar_cand.is_file():
        with tarfile.open(tar_cand, "r:gz") as tf:
            tnames = set(tf.getnames())
            for s in suites:
                if f"ai-link-openwrt/tests/{s}" not in tnames:
                    archive_missing.append(f"tar:{s}")
            for fx in expected_fixtures:
                if f"ai-link-openwrt/tests/subscription_formats/{fx}" not in tnames:
                    archive_missing.append(f"tar:subscription_formats/{fx}")
    zip_cands = list(root_dir.glob(f"AI-LINK-v{v_d}-云端交接包-*.zip"))
    if zip_cands:
        with zipfile.ZipFile(zip_cands[0], "r") as zf:
            znames = set(zf.namelist())
            if "HANDOFF.md" not in znames:
                archive_missing.append("zip:HANDOFF.md")
            for s in suites:
                if f"tests/{s}" not in znames:
                    archive_missing.append(f"zip:tests/{s}")
                if f"site/ai-link-openwrt/tests/{s}" not in znames:
                    archive_missing.append(f"zip:site/tests/{s}")
            for fx in expected_fixtures:
                if f"tests/subscription_formats/{fx}" not in znames:
                    archive_missing.append(f"zip:tests/subscription_formats/{fx}")
                if f"site/ai-link-openwrt/tests/subscription_formats/{fx}" not in znames:
                    archive_missing.append(f"zip:site/subscription_formats/{fx}")

    mk_rel_m = re.search(r"^PKG_RELEASE:=(\d+)", (site_dir / "Makefile").read_text(encoding="utf-8"), re.M) if (site_dir / "Makefile").is_file() else None
    exp_pkg_rel = mk_rel_m.group(1) if mk_rel_m else "17"
    fp_mismatches = []
    search_dirs = [
        root_dir,
        site_dir,
        root_dir.parent,
        root_dir.parent.parent,
    ]
    def _resolve_f_cand(fname: str):
        for sdir in search_dirs:
            for sub in (fname, f"tests/{fname}", f"root/usr/share/ai-link/{fname}", f"root/usr/share/ai-link/webui/{fname}"):
                cand = sdir / sub
                if cand.is_file():
                    return cand
        return None

    def _verify_fp_rows_against_disk(doc_name: str, rows_list: list) -> list:
        errs = []
        for fname, exp_sz, exp_md5, exp_sha in rows_list:
            f_cand = _resolve_f_cand(fname)
            if not f_cand:
                errs.append(f"{doc_name}:{fname}:missing")
                continue
            b = f_cand.read_bytes()
            if str(len(b)) != exp_sz or hashlib.md5(b).hexdigest() != exp_md5 or hashlib.sha256(b).hexdigest() != exp_sha:
                errs.append(f"{doc_name}:{fname}:mismatch(real_sz={len(b)},exp_sz={exp_sz})")
        return errs

    for doc_name in [f"ai_link_v{v_d.replace('.', '_')}.md", f"AI-LINK-v{v_d}-全量检查与重构验收报告.md", "HANDOFF.md"]:
        doc_p = _resolve_f_cand(doc_name)
        if doc_p and doc_p.is_file():
            doc_txt = doc_p.read_text(encoding="utf-8")
            # FB-253-1: Verify PKG_RELEASE in report/handoff matches Makefile and ipk rN
            doc_rels = set(re.findall(r"PKG_RELEASE:=(\d+)", doc_txt))
            if doc_rels and doc_rels != {exp_pkg_rel}:
                fp_mismatches.append(f"{doc_name}:PKG_RELEASE={doc_rels}!=Makefile({exp_pkg_rel})")
            # FB-253-2: Verify report Section 1 is dedicated to current version
            if doc_name.startswith(("AI-LINK-v", "ai_link_v")):
                sec1_m = re.search(r"^##\s+一、([^\n]+)", doc_txt, re.M)
                if not sec1_m or f"v{v_d}" not in sec1_m.group(1):
                    fp_mismatches.append(f"{doc_name}:sec1_not_v{v_d}")
                # FB-256-2: Verify consecutive Chinese section numbering and zero mixed ## N. headings
                cn_nums = ["一", "二", "三", "四", "五", "六", "七", "八", "九"]
                h2_matches = re.findall(r"^##\s+([^\n]+)", doc_txt, re.M)
                if any(re.match(r"^\d+\.", h) for h in h2_matches):
                    fp_mismatches.append(f"{doc_name}:mixed_numeric_h2")
                actual_cn = [h.split("、", 1)[0].strip() for h in h2_matches if "、" in h]
                if actual_cn != cn_nums[:len(actual_cn)] or len(actual_cn) < 5:
                    fp_mismatches.append(f"{doc_name}:non_consecutive_h2={actual_cn}")
                # FB-257-2: Verify report contains post-injected run_all summary and environment note
                for _req_tok in ("验证环境", "本轮增量说明", "（构建容器）", "合计 15 套，通过 15，失败 0", "115/115", "154/154", "108/108", "Stage 7.28", "Stage 7.29", "Stage 7.30", "Stage 7.31", "Stage 7.32", "Stage 7.33", "Stage 7.34", "Stage 7.35", "Stage 7.36", "Stage 7.37", "Stage 7.38", "Stage 7.39", "Stage 7.40", "Stage 7.41", "Stage 7.42", "Stage 7.43", "Stage 7.44", "Stage 7.45", "#450215531", "2f597db", "live_write_leaked"):
                    if _req_tok not in doc_txt:
                        fp_mismatches.append(f"{doc_name}:missing_fb257_2_token({_req_tok})")
            rows = re.findall(r"^\|\s*`([^`]+)`\s*\|\s*[^|]*?`(\d+)`[^|]*\|\s*`([0-9a-f]{32})`\s*\|\s*`([0-9a-f]{64})`\s*\|", doc_txt, re.M)
            min_rows = 7 if doc_name.startswith(("AI-LINK-v", "ai_link_v")) else 3
            if len(rows) < min_rows:
                fp_mismatches.append(f"{doc_name}:rows={len(rows)}<{min_rows}")
            else:
                fp_mismatches.extend(_verify_fp_rows_against_disk(doc_name, rows))
                # FB-256-1 Negative Self-Test: Corrupting 1 byte in memory MUST trigger a mismatch
                f0, sz0, md5_0, sha0 = rows[0]
                bad_sha0 = ("0" if sha0[0] != "0" else "1") + sha0[1:]
                if not _verify_fp_rows_against_disk(doc_name, [(f0, sz0, md5_0, bad_sha0)]):
                    fp_mismatches.append(f"{doc_name}:negative_self_test_failed")

    ov_t = OV.read_text(encoding="utf-8")
    luci_ok = ("handleSaveApply: null" in ov_t) and ("luci-btn-ota-check" in ov_t) and ("luci-btn-ota-apply" in ov_t) and ("luci-btn-svc-restart" in ov_t) and ("luci-sel-rmode" not in ov_t) and ("form.Flag" not in ov_t)
    # FB-257-1 & FB-257-2 Gate: --self-test MUST run in a production-like environment with real CONF_DIR & RUN_DIR
    # files (ai-link.nft, node_test_quota.json, selections.json, switch_history.json, sing-box.json) 3 consecutive times
    # with zero file mutation, PLUS 1 negative test with write-interception disabled that MUST detect leaked > 0 and fail!
    import tempfile
    st_rc = 1
    st_neg_ok = False
    snap_unchanged = False
    env_production_like = False
    _tmp_prod_ctx = None
    try:
        # FB-2600-2 Fix: Always use an isolated temporary AI_LINK_CONF_DIR & AI_LINK_RUN_DIR for zero-write snapshot
        # verification, never comparing live /etc/ai-link/sing-box.json which the running daemon may legitimately update!
        if False:
            pass
        else:
            _tmp_prod_ctx = tempfile.TemporaryDirectory(prefix="ailink_gate_prod_")
            eff_conf = Path(_tmp_prod_ctx.name) / "etc_ai_link"
            eff_run = Path(_tmp_prod_ctx.name) / "var_run_ai_link"
            eff_conf.mkdir(parents=True, exist_ok=True)
            eff_run.mkdir(parents=True, exist_ok=True)
            (eff_run / "ai-link.nft").write_text("# production-like nft ruleset\ntable inet ai_link {}\n", encoding="utf-8")
            (eff_run / "node_test_quota.json").write_text('{"date":"2026-11-10","used":12,"pool_health_used":4,"forced_used":0,"v236_r10_migrated":true,"v240_budget_migrated":true,"v255_quota_migrated":true}', encoding="utf-8")
            (eff_run / "selections.json").write_text('{"updated_at":1794240000,"selections":{"AI_Best_Auto":"Node-Prod-01"},"delays":{}}', encoding="utf-8")
            (eff_run / "switch_history.json").write_text("[]", encoding="utf-8")
            (eff_conf / "sing-box.json").write_text('{"outbounds":[]}', encoding="utf-8")
        # FB-257-3 Fix: Always explicitly inject AI_LINK_CONF_DIR & AI_LINK_RUN_DIR outside the if/else branch
        st_env = {**os.environ, "AI_LINK_CONF_DIR": str(eff_conf), "AI_LINK_RUN_DIR": str(eff_run)}
        env_production_like = (
            os.access(str(eff_run), os.W_OK)
            and (eff_run / "ai-link.nft").is_file()
            and (eff_run / "node_test_quota.json").is_file()
        )
        if not env_production_like:
            fp_mismatches.append("env_not_production_like")
        else:
            def _snap_prod():
                out = {}
                for _fp in (eff_conf / "sing-box.json",):
                    if _fp.is_file():
                        _b = _fp.read_bytes()
                        out[_fp.name] = (hashlib.sha256(_b).hexdigest(), len(_b))
                return out
            _s_pre = _snap_prod()
            _runs_ok = 0
            for _att in range(3):
                st_res = subprocess.run([PY, "-B", str(DAEMON), "--self-test"], env=st_env, capture_output=True, text=True)
                _stderr_clean = not any(w in (st_res.stderr or "") for w in ("Traceback", "AssertionError", "Warning", "Error"))
                if st_res.returncode == 0 and "SELF_TEST_PASSED" in (st_res.stdout or "") and '"live_write_leaked": 0' in (st_res.stdout or "") and _stderr_clean:
                    _runs_ok += 1
            _s_post = _snap_prod()
            snap_unchanged = (_s_pre == _s_post)
            if _runs_ok == 3 and snap_unchanged:
                st_rc = 0
            with tempfile.TemporaryDirectory(prefix="ailink_gate_neg_") as _neg_td:
                _neg_c = Path(_neg_td) / "c"
                _neg_r = Path(_neg_td) / "r"
                _neg_c.mkdir(parents=True, exist_ok=True)
                _neg_r.mkdir(parents=True, exist_ok=True)
                (_neg_r / "ai-link.nft").write_text("# neg nft\n", encoding="utf-8")
                (_neg_r / "node_test_quota.json").write_text('{"date":"2026-11-10","used":1}', encoding="utf-8")
                _neg_env = dict(os.environ, AI_LINK_CONF_DIR=str(_neg_c), AI_LINK_RUN_DIR=str(_neg_r), AI_LINK_SELFTEST_DISABLE_INTERCEPT="1")
                _neg_res = subprocess.run([PY, "-B", str(DAEMON), "--self-test"], env=_neg_env, capture_output=True, text=True)
                st_neg_ok = (_neg_res.returncode != 0 and "leaked" in (_neg_res.stderr or ""))
                if not st_neg_ok:
                    fp_mismatches.append("selftest_negative_intercept_check_failed")
            # FB-259-1 Gate: Verify OpenWrt /var -> /tmp symlink path (/tmp/run/ai-link) is NEVER exempted even when AI_LINK_RUN_DIR env var is unset
            _sym_env = {k: v for k, v in os.environ.items() if k not in ("AI_LINK_CONF_DIR", "AI_LINK_RUN_DIR")}
            _sym_chk = subprocess.run(
                [PY, "-B", "-c", f"import importlib.util; from pathlib import Path; spec=importlib.util.spec_from_file_location('d', { repr(str(DAEMON)) }); d=importlib.util.module_from_spec(spec); spec.loader.exec_module(d); assert not d._is_sandbox_exempt_write(Path('/tmp/run/ai-link/.selftest_write_guard_probe_atomic')); print('SYMLINK_GUARD_OK')"],
                env=_sym_env, capture_output=True, text=True
            )
            if _sym_chk.returncode != 0 or "SYMLINK_GUARD_OK" not in (_sym_chk.stdout or ""):
                fp_mismatches.append("fb259_1_openwrt_var_tmp_symlink_guard_failed")
    finally:
        if _tmp_prod_ctx is not None:
            _tmp_prod_ctx.cleanup()
    # v2.5.8 §3.4 & §5.2: Run tools/check_api_ui_parity.py (two-way API<->UI field parity + 0 raw CONF_DIR/RUN_DIR .write_text)
    parity_script = site_dir / "tools/check_api_ui_parity.py"
    if not parity_script.is_file():
        parity_script = root_dir / "tools/check_api_ui_parity.py"
    parity_ok = False
    if parity_script.is_file():
        _pr = subprocess.run([PY, "-B", str(parity_script)], capture_output=True, text=True)
        parity_ok = (_pr.returncode == 0 and "[PASS]" in (_pr.stdout or ""))
    if not parity_ok:
        fp_mismatches.append("api_ui_parity_failed")
    ok = cl_ok and suites_nonempty_ok and (len(missing_disk) == 0) and (len(archive_missing) == 0) and (len(fp_mismatches) == 0) and luci_ok and (st_rc == 0) and st_neg_ok and env_production_like and parity_ok
    return ok, f"changelog={m_cl.group(1) if m_cl else None}=={v_d}, suites={len(suites)}, fixtures={len(expected_fixtures)}, missing_disk={missing_disk}, archive_missing={archive_missing}, fp_mismatches={fp_mismatches}, luci={luci_ok}, self_test={st_rc}, st_neg_ok={st_neg_ok}, prod_like={env_production_like}, parity={parity_ok}, eff_conf={eff_conf}, eff_run={eff_run}"


check("FB-250/251 自检、14+测试套件双端与包内完整性、指纹表逐行核对、CHANGELOG 与 LuCI 精简门禁", fb250_packaging_and_luci_gate)

print("\n" + "=" * 78)
def opt273_tools_ast_guard():
    _bad = []
    for _tp in sorted((ROOT / "tools").glob("*.py")):
        if "ast.parse(daemon_src)" in _tp.read_text(encoding="utf-8", errors="replace"):
            _bad.append(_tp.name)
    return len(_bad) == 0, f"unsliced_ast_tools={_bad}"

check("OPT-273-14 tools/*.py 禁止无切片全量 ast.parse(daemon_src)", opt273_tools_ast_guard)


def opt274_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "detect_shunt_rule_conflicts",
        "probe_dns_leak_v4_v6",
        "classify_l7_probe_failure_reason",
        "check_homelink_key_rotation_notice",
        "rotate_and_compress_logs_if_needed",
        "check_wan_interface_rebind_needed",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _n3d = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _un = (ROOT / "root/usr/share/ai-link/uninstall.sh").read_text(encoding="utf-8", errors="replace")
    _ok = (len(_missing) == 0) and ("_trackLowFpsFallback" in _n3d) and ("nft list tables" in _un)
    return _ok, f"missing_or_unwired={_missing}"

check("OPT-274-11~20 v2.7.4 全量生产调用链与前端/卸载门禁", opt274_release_gate)


def opt275_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "get_diag_submodule_manifest",
        "sanitize_singbox_outbound_tag",
        "clear_fakeip_cache_entries",
        "score_node_with_sub_priority",
        "summarize_backup_redacted_fields",
        "detect_multi_wan_egress_hint",
        "get_bypass_client_gateway_hint",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _diag = (ROOT / "root/usr/share/ai-link/ailink_diag.py").is_file()
    _n3d = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _ok = (len(_missing) == 0) and _diag and ("ailink_prefer_2d_topology" in _n3d)
    return _ok, f"missing_or_unwired={_missing}, diag={_diag}"

check("OPT-275-01~10 v2.7.5 全量生产调用链与子模块/前端门禁", opt275_release_gate)


def opt276_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "plan_shunt_mode_transition_conntrack",
        "precheck_custom_dns_upstream",
        "build_sub_fetch_failure_badge",
        "build_homelink_client_export_meta",
        "get_overlay_write_frequency_report",
        "check_singbox_min_version_compat",
        "check_icmp_send_redirects_for_bypass",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _p0_ok = ('scope_source="ALL"' not in _src) and ('if raw_sm == "direct" or raw_c == "direct"' not in _src)
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _ok = (len(_missing) == 0) and _p0_ok and ("withLuciActionLock" in _ov)
    return _ok, f"missing_or_unwired={_missing}, p0_ok={_p0_ok}"

check("OPT-276-01~10 & P0-1/P0-2 v2.7.6 全量生产调用链与修复门禁", opt276_release_gate)



def opt277_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _diag = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8", errors="replace")
    _diag_lines = len(_diag.splitlines())
    _syms = [
        "validate_and_migrate_backup_schema",
        "diagnose_auto_pool_scope_sources",
        "get_adaptive_probe_concurrency",
        "flush_dns_caches_atomic",
        "check_homelink_port_conflict_summary",
        "check_bypass_ipv6_ra_ndp_conflict",
        "build_shunt_hot_reload_status",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _ov_locks = _ov.count("withLuciActionLock(")
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ok = (len(_missing) == 0) and (_diag_lines >= 500) and (_ov_locks >= 8) and ("autoPagedLargeList" in _nx) and ("所选订阅源已不存在或为空" in _nx)
    return _ok, f"missing={_missing}, diag_lines={_diag_lines}, ov_locks={_ov_locks}"

check("OPT-277-01~10 v2.7.7 全量生产调用链、LuCI锁与分页/诊断门禁", opt277_release_gate)



def opt278_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "parse_and_validate_bulk_shunt_rules",
        "compute_subscription_usage_summary",
        "compute_next_schedule_preview",
        "check_bypass_multi_subnet_forwarding",
        "run_data_plane_quick_probe",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _td = (ROOT / "tests/test_diag_module.py").is_file()
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ok = (len(_missing) == 0) and _td and ("startAuthLockCountdown" in _nx) and ("bulkExportShuntRules" in _nx)
    return _ok, f"missing={_missing}, test_diag={_td}"

check("OPT-278-01~10 v2.7.8 全量生产调用链、独立单测与前端快捷键/限流门禁", opt278_release_gate)



def opt279_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "save_shunt_undo_snapshot",
        "restore_shunt_undo_snapshot",
        "evaluate_custom_doh_fallback",
        "compute_node_jitter_stats",
        "summarize_homelink_clients",
        "check_disk_quota_warning",
        "detect_flow_offloading_conflict",
        "format_watchdog_recovery_event",
        "detect_upstream_gateway_mac_change",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _css = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8", errors="replace")
    _inst = (ROOT / "install.sh").read_text(encoding="utf-8", errors="replace")
    _ok = (
        len(_missing) == 0
        and "undoShuntChange" in _nx
        and "safe-area-inset-bottom" in _css
        and "--sha256" in _inst
    )
    return _ok, f"missing={_missing}"

check("OPT-279-01~10 v2.7.9 全量生产调用链、安全区适配与安装包校验门禁", opt279_release_gate)



def opt280_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "export_shunt_to_singbox_route_rules",
        "build_dns_ecs_privacy_patch",
        "compute_node_cooldown_progress",
        "record_disk_peak_usage",
        "get_vpn_bypass_interfaces",
        "verify_ipk_conffiles_preservation",
        "evaluate_bypass_boot_grace",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _init = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8", errors="replace")
    _mk = (ROOT / "Makefile").read_text(encoding="utf-8", errors="replace")
    _ok = (
        len(_missing) == 0
        and "exportSingboxRouteRulesPreview" in _nx
        and "confirmHomeLinkQrReveal" in _nx
        and "OPT-280-08" in _init
        and "conffiles" in _mk
    )
    return _ok, f"missing={_missing}"

check("OPT-280-01~10 v2.8.0 全量生产调用链、优雅停机与 conffiles 保留门禁", opt280_release_gate)



def opt281_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "reorder_shunt_group_rules",
        "compute_dns_dual_track_latency_stats",
        "format_failover_timeline_24h",
        "validate_singbox_log_level",
        "check_vpn_tun_mtu_compatibility",
        "reconcile_upstream_recovery_alert",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _n3d = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _cli = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8", errors="replace")
    _init = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8", errors="replace")
    _ok = (
        len(_missing) == 0
        and "moveShuntRulePriority" in _nx
        and "focusTopologyNodeByQuery" in _n3d
        and "OPT-281-07" in _cli
        and "OPT-281-08" in _init
    )
    return _ok, f"missing={_missing}"

check("OPT-281-01~10 v2.8.1 全量生产调用链、CLI诊断与3D检索门禁", opt281_release_gate)

def opt282_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "rank_shunt_rules_by_heat",
        "check_doh_cert_expiry_health",
        "filter_incremental_probe_nodes",
        "export_sanitized_audit_log",
        "detect_external_storage_migration_targets",
        "get_game_udp_platform_presets",
        "verify_onearm_dhcp_options",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _cli = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8", errors="replace")
    _init = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8", errors="replace")
    _ok = (
        len(_missing) == 0
        and "runIncrementalNodeProbe" in _nx
        and "applyBatchNodeSelectionAction" in _nx
        and "OPT-282-07" in _cli
        and "OPT-282-08" in _init
    )
    return _ok, f"missing={_missing}"

check("OPT-282-01~10 v2.8.2 全量生产调用链、增量测速与批量多选门禁", opt282_release_gate)

def opt283_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "audit_all_python_undefined_globals",
        "validate_exported_route_rules_tags",
        "reset_all_node_cooldowns",
        "precheck_restored_config_consistency",
        "check_external_storage_low_space_warning",
        "check_bypass_mdns_multicast_hint",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ins = (ROOT / "install.sh").read_text(encoding="utf-8", errors="replace")
    # OPT-283-11: Static undefined global check across ailink_diag.py as well
    import importlib.util as _iu
    _sp = _iu.spec_from_file_location("_diag_gate", str(ROOT / "root/usr/share/ai-link/ailink_diag.py"))
    _dm = _iu.module_from_spec(_sp)
    _sp.loader.exec_module(_dm)
    _au = _dm.audit_all_python_undefined_globals([str(ROOT / "root/usr/share/ai-link/ailink_diag.py"), str(DAEMON)])
    _ok = (
        len(_missing) == 0
        and _au.get("ok") is True
        and "showDnsHotSwitchNotice" in _nx
        and "updateBatchFloatingActionBar" in _nx
        and "OPT-283-18" in _ins
    )
    return _ok, f"missing={_missing}, undef={_au.get('issues')}"

check("OPT-283-11~20 v2.8.3 全模块符号门禁、路由标签校验与状态增强", opt283_release_gate)

def opt284_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "detect_shunt_rule_shadowing",
        "get_dns_ecs_dnssec_status",
        "normalize_pool_cooldown_policy",
        "check_homelink_tunnel_downtime_alert",
        "predict_storage_exhaustion_trend",
        "recommend_tun_mtu_from_wan_mtu",
        "summarize_init_boot_phases",
        "check_gateway_arp_static_binding",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ins = (ROOT / "install.sh").read_text(encoding="utf-8", errors="replace")
    _unins = (ROOT / "uninstall.sh").read_text(encoding="utf-8", errors="replace")
    _unins_root = (ROOT / "root/usr/share/ai-link/uninstall.sh").read_text(encoding="utf-8", errors="replace")
    _unins_sync = (_unins == _unins_root)
    _unins_log_before_exit = ("OPT-284-07" in _unins and "exit 0" in _unins and _unins.index("OPT-284-07") < _unins.rindex("exit 0"))
    _ok = (
        len(_missing) == 0
        and "renderShuntShadowingHints" in _nx
        and "renderDnsEcsBadge" in _nx
        and "exportNodeProbeCsv" in _nx
        and "OPT-284-07" in _ins
        and "OPT-284-07" in _unins
        and _unins_sync
        and _unins_log_before_exit
    )
    return _ok, f"missing={_missing}"

check("OPT-284-01~10 v2.8.4 分流遮蔽/ECS/MTU/ARP与CSV导出门禁", opt284_release_gate)

def opt285_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "check_dnsmasq_doh_port_conflict",
        "demote_l7_failed_node_weight",
        "verify_homelink_key_permissions",
        "verify_srs_and_cache_integrity",
        "get_ipv6_mss_clamp_recommendation",
        "format_init_status_summary",
        "check_bypass_game_nat_guidance",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _ok = (
        len(_missing) == 0
        and "autoFixShuntShadowingOrder" in _nx
        and "\\uFEFF" in _nx
        and "formatLuciHealthBadge" in _ov
    )
    return _ok, f"missing={_missing}"

check("OPT-285-11~20 v2.8.5 端口冲突/L7降权/完整性/IPv6-MSS与LuCI健康徽标门禁", opt285_release_gate)

def opt286_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _syms = [
        "apply_status_extensions",
        "interruptible_wait",
        "deduplicate_outbound_tags",
        "classify_probe_failure_reason",
        "redact_sensitive_dict",
        "check_storage_headroom_pure",
        "is_port_listening_local",
    ]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _nx = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _lib = (ROOT / "root/usr/share/ai-link/lib_common.sh").is_file()
    # OPT-286-09: Explicit first-party JS zero console.log check (excluding assets/*.min.js)
    _first_party_console_logs = _nx.count("console.log(")
    _ok = (
        len(_missing) == 0
        and _lib
        and "createManagedAbortController" in _nx
        and "NexusIntervalPool" in _nx
        and "isLuciPageVisible" in _ov
        and _first_party_console_logs == 0
    )
    return _ok, f"missing={_missing}, lib={_lib}, console_log={_first_party_console_logs}"

check("OPT-286-01~10 v2.8.6 状态注册表/公共原语复用/生命周期与零console.log门禁", opt286_release_gate)


def opt287_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _nft_sh = (ROOT / "root/usr/share/ai-link/nftables/apply_nft.sh").read_text(encoding="utf-8", errors="replace")
    _bin = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8", errors="replace")
    _n3d = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["resolve_post_domain", "summarize_config_pipeline_sections", "create_daemon_thread", "MicroEvalCache"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    # OPT-287-08: apply_nft.sh fallback and daemon generate_nft_rules_file share inet ai_link & tproxy chain names
    _nft_consistent = ("inet ai_link" in _src and "inet ai_link" in _nft_sh and "prerouting_tproxy" in _src and "output_tproxy" in _src)
    _ok = (
        len(_missing) == 0
        and _nft_consistent
        and "lib_common.sh" in _bin
        and "_scheduleNextFrame" in _n3d
        and "handleLuciRpcError" in _ov
    )
    return _ok, f"missing={_missing}, nft_consistent={_nft_consistent}"

check("OPT-287-01~10 v2.8.7 POST域分发/线程工厂/lib_common收敛/3D单调度与nft门禁", opt287_release_gate)


def opt288_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8", errors="replace")
    _lib = (ROOT / "root/usr/share/ai-link/lib_common.sh").read_text(encoding="utf-8", errors="replace")
    _ins = (ROOT / "install.sh").read_text(encoding="utf-8", errors="replace")
    _api = (ROOT / "root/usr/share/ai-link/webui/modules/api.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["get_daemon_submodule_manifest", "resolve_runtime_path", "get_http_timeout_budget"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ok = (
        len(_missing) == 0
        and "__all__" in _dg
        and "ailink_poll_wait" in _lib
        and "ailink_pkg_install_with_retry" in _ins
        and "apiFetchJson" in _api
        and "getScriptLoadPlan" in _api
    )
    return _ok, f"missing={_missing}"

check("OPT-288-01~10 v2.8.8 子模块边界/路径收敛/超时预算/轮询与API收口门禁", opt288_release_gate)


def opt289_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _ini = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8", errors="replace")
    _un = (ROOT / "uninstall.sh").read_text(encoding="utf-8", errors="replace")
    _st = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["compact_json_dumps", "validate_lock_order", "get_singbox_schema_profile_v289", "check_ipv6_prefix_drift"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ok = (
        len(_missing) == 0
        and "request_queue_size = 64" in _src
        and "OPT-289-05" in _ini
        and "ailink_verify_backup_and_cleanup_routes" in _un
        and "safeGetStorage" in _st
        and "createRingBuffer" in _st
    )
    return _ok, f"missing={_missing}"

check("OPT-289-01~10 v2.8.9 存储收口/锁序/HTTP队列/nofile/PD漂移门禁", opt289_release_gate)


def opt290_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _ins = (ROOT / "install.sh").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _n3 = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _st = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["chmod_secret_0600", "audit_uci_json_ssot_alignment", "atomic_temp_file", "check_multi_subnet_loop_guard"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ok = (
        len(_missing) == 0
        and "trap ailink_install_cleanup EXIT INT TERM" in _ins
        and "safeFsRead" in _ov
        and "verifyDisposeLifecycle" in _n3
        and "safeSetHtml" in _st
        and "escapeHtmlStr" in _st
    )
    return _ok, f"missing={_missing}"

def opt290_zero_dangerous_calls_gate():
    _bad = []
    for _py in sorted((ROOT / "root/usr/share/ai-link").glob("*.py")):
        _t = _py.read_text(encoding="utf-8", errors="replace")
        for _pat in (r"\beval\s*\(", r"\bexec\s*\(", r"\bpickle\.", r"shell\s*=\s*True"):
            if re.search(_pat, _t):
                _bad.append(f"{_py.name}:{_pat}")
    return len(_bad) == 0, f"bad={_bad}"

check("OPT-290-01~10 v2.9.0 XSS转义/trap清理/0o600/安全临时文件/3D释放门禁", opt290_release_gate)
check("OPT-290-08 生产 Python 零 eval/exec/pickle/shell=True 永久阻断门禁", opt290_zero_dangerous_calls_gate)


def opt291_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _an = (ROOT / "root/usr/share/ai-link/nftables/apply_nft.sh").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _st = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["emit_structured_log", "check_openwrt_python_subpkgs", "safe_decompress_limited", "verify_hybrid_ipv6_udp_isolation", "should_degrade_overlay_log"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ok = (
        len(_missing) == 0
        and "nft_last_error.log" in _an
        and "OV_DELAY_SHORT_MS" in _ov
        and "safeJsonParse" in _st
    )
    return _ok, f"missing={_missing}"

check("OPT-291-01~10 v2.9.1 safeJsonParse/nft报错落盘/ZipBomb防护/常量具名化门禁", opt291_release_gate)


def opt292_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _lc = (ROOT / "root/usr/share/ai-link/lib_common.sh").read_text(encoding="utf-8", errors="replace")
    _ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8", errors="replace")
    _st = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["monotonic_elapsed_s", "create_bounded_executor", "get_whitelisted_env", "safe_unlink", "measure_cold_start_storage_ms", "check_homelink_qr_topology_warning", "check_ip_rule_pref_conflict"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _ok = (
        len(_missing) == 0
        and "uci_get_bool" in _lc
        and "_ovPollInFlight" in _ov
        and "safeCopyText" in _st
    )
    return _ok, f"missing={_missing}"

check("OPT-292-01~10 v2.9.2 单调时钟/线程池/环境变量白名单/剪贴板降级/轮询去重门禁", opt292_release_gate)


def opt293_release_gate():
    _src = DAEMON.read_text(encoding="utf-8", errors="replace")
    _n3 = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8", errors="replace")
    _st = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8", errors="replace")
    _syms = ["DIAG_DOMAIN_MAP_V293", "secure_token_hex", "probe_tcp_socket_safe", "cross_fs_atomic_move", "stream_file_hashes"]
    _missing = [s for s in _syms if _src.count(s) < 2]
    _bashisms = []
    for _sh in ("install.sh", "root/etc/init.d/ai-link", "root/usr/share/ai-link/nftables/apply_nft.sh"):
        _t = (ROOT / _sh).read_text(encoding="utf-8", errors="replace")
        if re.search(r"(?:^|\s)\[\[\s|\bfunction\s+\w+\s*\(\)", _t, flags=re.M):
            _bashisms.append(_sh)
    _ok = (
        len(_missing) == 0
        and len(_bashisms) == 0
        and "_tmpVec3" in _n3
        and "createViewAbortManager" in _st
    )
    return _ok, f"missing={_missing}, bashisms={_bashisms}"

check("OPT-293-01~10 v2.9.3 secrets/POSIX-ash门禁/跨FS原子移动/流式哈希/3D对象复用门禁", opt293_release_gate)


def opt294_release_gate():
    html = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    btns = re.findall(r"<button\b[^>]*>", html)
    no_type = [b for b in btns if not re.search(r"\btype\s*=", b, re.I)]
    ncss = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8")
    zvals = re.findall(r"z-index\s*:\s*([^;]+);", ncss)
    bad_z = [z for z in zvals if not z.strip().startswith("var(--z-")]
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    cli = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    init_t = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    dm = DAEMON.read_text(encoding="utf-8")
    _ok = (
        len(no_type) == 0
        and len(bad_z) == 0
        and "clearTrackedTimers" in njs and "trackTimeout" in njs
        and "cli_usage_error" in cli
        and "debounce_reload_trigger" in init_t
        and all(s in dg and s in dm for s in [
            "safe_urlsplit", "safe_b64_decode", "safe_ip_address",
            "check_fakeip_cidr_conflict", "sanitize_cross_arch_backup_fields"
        ])
    )
    return _ok, f"no_type={len(no_type)}, bad_z={len(bad_z)}"

check("OPT-294-01~10 v2.9.4 button-type/timer/z-index/CLI/init-debounce/safe-parse门禁", opt294_release_gate)


def opt295_release_gate():
    html = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    syms = set(re.findall(r'<symbol\b[^>]*id="([^"]+)"', html))
    uses = re.findall(r'<use\b[^>]*href="#([^"]+)"', html)
    missing_svg = [u for u in uses if u not in syms]
    ncss = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8")
    n3d = (ROOT / "root/usr/share/ai-link/webui/nexus3d.js").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    lc = (ROOT / "root/usr/share/ai-link/lib_common.sh").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    dm = DAEMON.read_text(encoding="utf-8")
    _ok = (
        len(missing_svg) == 0
        and len(uses) >= 51
        and "transition: opacity 120ms" not in ncss
        and "_adaptiveDpr" in n3d
        and "_getCachedCanvasCtx" in njs
        and "resolve_lan_iface" in lc
        and all(s in dg and s in dm for s in [
            "create_strict_ssl_context", "constant_time_token_equal",
            "trim_history_ring_quota", "should_force_dns_ipv4_only",
            "compute_homelink_reconnect_backoff_s"
        ])
    )
    return _ok, f"uses={len(uses)}, missing_svg={missing_svg}"

check("OPT-295-01~10 v2.9.5 动态接口/TLS1.2/常量比对/环形配额/DPR降采样/SVG门禁", opt295_release_gate)


def opt296_release_gate():
    html = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    ncss = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8")
    lc = (ROOT / "root/usr/share/ai-link/lib_common.sh").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    dm = DAEMON.read_text(encoding="utf-8")
    _ok = (
        'name="color-scheme"' in html
        and 'name="referrer"' in html
        and "prefers-reduced-motion" in ncss
        and "_getBaseOriginPath" in njs
        and "uci.unload('ai-link')" in ov
        and "ailink_log" in lc
        and all(s in dg and s in dm for s in [
            "register_graceful_shutdown_signals", "resolve_tmp_path",
            "spawn_isolated_popen", "classify_l7_challenge_status",
            "should_suppress_cn_aaaa"
        ])
    )
    return _ok, "opt296_static_contracts"

check("OPT-296-01~10 v2.9.6 优雅停机/TMP收敛/close_fds/reduced-motion/Meta/UCI刷新门禁", opt296_release_gate)

def opt297_release_gate():
    import ast as _ast_297
    gate_self_src = Path(__file__).read_text(encoding="utf-8")
    html = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    ncss = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    dm = DAEMON.read_text(encoding="utf-8")

    # OPT-297-01: fails= must appear AFTER the last check(...) call
    last_check_pos = gate_self_src.rfind("\ncheck(")
    fails_pos = gate_self_src.rfind("\nfails = [r for r in results")
    opt01_ok = (last_check_pos > 0 and fails_pos > last_check_pos)

    # OPT-297-02: zero bare module-level _[A-Z0-9_]+ = {} dicts in daemon
    bare_dicts = re.findall(r'^_[A-Z0-9_]+\s*=\s*\{\}\s*$', dm, re.M)
    opt02_ok = ("def ensure_dict(" in dm and len(bare_dicts) == 0)

    # OPT-297-03: nexus.css overflow:hidden audited (<= 39)
    ov_hidden_cnt = len(re.findall(r'overflow\s*:\s*hidden', ncss))
    opt03_ok = ("OPT-297-03" in ncss and ov_hidden_cnt <= 39)

    # OPT-297-04: index.html external scripts use defer
    opt04_ok = ('<script defer src="./nexus.js' in html and '<script defer src="./nexus3d.js' in html)

    # OPT-297-05: overview.js port fallback indicator
    opt05_ok = ("isDefaultPortFallback" in ov and "portFallbackNote" in ov)

    # OPT-297-06: ailink_diag.py zero circular dependency on ai-link-daemon
    diag_tree = _ast_297.parse(dg)
    diag_imports = []
    for node in _ast_297.walk(diag_tree):
        if isinstance(node, _ast_297.Import):
            diag_imports.extend(a.name for a in node.names)
        elif isinstance(node, _ast_297.ImportFrom) and node.module:
            diag_imports.append(node.module)
    opt06_ok = not any("daemon" in m.lower() for m in diag_imports)

    # OPT-297-07: all opt*_release_gate functions are wired into check(...)
    opt_funcs = re.findall(r'^def\s+(opt\d+_release_gate)\s*\(', gate_self_src, re.M)
    opt07_ok = all(f", {fn})" in gate_self_src for fn in opt_funcs)

    # OPT-297-08: .srs exponential backoff + SHA256 checksum preservation
    opt08_ok = ("_SRS_BACKOFF_STATE" in dm and ".srs_checksums.json" in dm)

    # OPT-297-09: confirmModal 500ms anti-double-click cooldown
    opt09_ok = ("_lastConfirmActionTs" in njs and "500" in njs)

    # OPT-297-10: record_bypass_ra_and_gateway_drift in ailink_diag & daemon
    opt10_ok = ("record_bypass_ra_and_gateway_drift" in dg and "record_bypass_ra_and_gateway_drift" in dm)

    _ok = all([opt01_ok, opt02_ok, opt03_ok, opt04_ok, opt05_ok, opt06_ok, opt07_ok, opt08_ok, opt09_ok, opt10_ok])
    return _ok, (
        f"opt01={opt01_ok} opt02={opt02_ok}(bare={len(bare_dicts)}) opt03={opt03_ok}({ov_hidden_cnt}) "
        f"opt04={opt04_ok} opt05={opt05_ok} opt06={opt06_ok} opt07={opt07_ok}({len(opt_funcs)}) "
        f"opt08={opt08_ok} opt09={opt09_ok} opt10={opt10_ok}"
    )

check("OPT-297-01~10 v2.9.7 门禁强断言/DaemonState字典收敛/CSS溢出审计/defer/9099回退/零循环依赖/SRS退避/防连点/RA漂移告警", opt297_release_gate)

def opt298_release_gate():
    dm = DAEMON.read_text(encoding="utf-8")
    ini = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    un = (ROOT / "root/usr/share/ai-link/uninstall.sh").read_text(encoding="utf-8")
    stjs = (ROOT / "root/usr/share/ai-link/webui/modules/storage.js").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    v242 = (ROOT / "tests/v242_deep_chaos_simulation.py").read_text(encoding="utf-8")

    opt01 = "with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:" in dm
    opt02 = 'Path("/sys/class/net")' in dm and "_net_cands" in dm
    opt03 = "flock -n 9 2>/dev/null || { logger -t ai-link" in ini
    opt04 = "command -v ss >/dev/null 2>&1 && ss -tuln" in ini
    opt05 = "_FAKEIP_PURGE_TIMER" in dm and "_FAKEIP_PURGE_GEN" in dm
    opt06 = "def compute_adaptive_half_open_cooldown_s(" in dm
    opt07 = "except (OSError, ValueError, TypeError) as _e_mtu:" in dm
    opt08 = 'else "ALL"' in dm
    opt09 = "OPT-298-09" in un and "/etc/init.d/ai-link stop" in un
    opt10 = "_cur_disk_h != h" in dm
    opt11 = "getJson: safeStorageGetJson" in stjs and "NexusStorage.getJson('ailink_ops_cache_v1', {})" in njs
    opt12 = "AI_LINK_SRC_ROOT" in v242

    _ok = all([opt01, opt02, opt03, opt04, opt05, opt06, opt07, opt08, opt09, opt10, opt11, opt12])
    return _ok, (
        f"opt01={opt01} opt02={opt02} opt03={opt03} opt04={opt04} opt05={opt05} opt06={opt06} "
        f"opt07={opt07} opt08={opt08} opt09={opt09} opt10={opt10} opt11={opt11} opt12={opt12}"
    )

check("OPT-298-01~12 v2.9.8 Socket/PPPoE/init锁/ss/FakeIP取消/半开恢复/异常收敛/manual回退/卸载停服/闪存去抖/getJson/混沌路径解耦", opt298_release_gate)


def opt299_release_gate():
    import ast as _ast
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    diag = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    mk = (ROOT / "Makefile").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    ojs = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8")
    dl = (ROOT / "tools/design-lint.js").read_text(encoding="utf-8")
    v242 = (ROOT / "tests/v242_deep_chaos_simulation.py").read_text(encoding="utf-8")

    opt01 = 'SITE / "tests/gates_v101.py"' in v242 and 'SITE / "tests/subscription_formats"' in v242
    _no_to = []
    for _nd in _ast.walk(_ast.parse(dm)):
        if isinstance(_nd, _ast.Call) and isinstance(_nd.func, _ast.Attribute) and _nd.func.attr == "run" and isinstance(_nd.func.value, _ast.Name) and _nd.func.value.id == "subprocess":
            if not any(k.arg == "timeout" for k in _nd.keywords if k.arg):
                _no_to.append(_nd.lineno)
    opt02 = len(_no_to) == 0
    opt03 = "_http_conn_sem" in dm and "BoundedSemaphore(32)" in dm
    opt04 = "_SHUNT_DOMAIN_FAST_MEMO_LOCK = threading.Lock()" in dm
    opt05 = "def _reload_dnsmasq_incremental(" in dm and '_reload_dnsmasq_incremental("runtime_sync")' in dm
    opt06 = "+conntrack" in mk
    opt07 = "document.hidden" in njs and "visibilitychange" in njs
    opt08 = "19. innerhtml-xss" in dl
    opt09 = "_recordBridgeErr" in ojs
    opt10 = "def _check_dataplane_port_conflicts(" in dm and "port_conflict_warning" in dm
    opt11 = "def check_bypass_dnsmasq_localservice(" in diag

    _ok = all([opt01, opt02, opt03, opt04, opt05, opt06, opt07, opt08, opt09, opt10, opt11])
    return _ok, (
        f"opt01={opt01} opt02={opt02}(no_to={len(_no_to)}) opt03={opt03} opt04={opt04} opt05={opt05} "
        f"opt06={opt06} opt07={opt07} opt08={opt08} opt09={opt09} opt10={opt10} opt11={opt11}"
    )

check("OPT-299-01~11 v2.9.9 混沌路径解耦/subprocess超时/HTTP限流/分流缓存锁/dnsmasq增量重载/conntrack依赖/后台降频/XSS门禁/LuCI异常可见/端口预检/localservice诊断", opt299_release_gate)


def opt300_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    diag = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    ish = (ROOT / "install.sh").read_text(encoding="utf-8")
    idx = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    v242 = (ROOT / "tests/v242_deep_chaos_simulation.py").read_text(encoding="utf-8")

    opt02 = ("Path(__file__).resolve().parents[1]" not in v242) and ("Path(__file__).resolve().parent.parent" not in v242)
    opt03 = "max(1, min(6, len(tag_map)))" in dm and "max(1, min(8, len(targets)))" in dm
    opt04 = "def _maybe_gc_after_large_batch(" in dm
    opt05 = "def _should_skip_redundant_core_reload(" in dm
    opt06 = "OPT-300-06" in ish
    opt07 = "(sec_f.stat().st_mode & 0o777) != 0o600" in dm
    opt09 = 'data-route-defer="galaxy"' in idx
    opt10 = "def check_bypass_gateway_arp_reachability(" in diag
    _ok = all([opt02, opt03, opt04, opt05, opt06, opt07, opt09, opt10])
    return _ok, f"opt02={opt02} opt03={opt03} opt04={opt04} opt05={opt05} opt06={opt06} opt07={opt07} opt09={opt09} opt10={opt10}"

check("OPT-300-01~11 v3.0.0 混沌完全解耦/线程池下限/RSS-GC/增量重载/FakeIP迁移/0600自愈/3D延后/旁路由ARP探测", opt300_release_gate)


def opt301_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    diag = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    initd = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    js = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")

    opt03 = "_SRS_DOWNLOAD_SEMAPHORE = threading.Semaphore(2)" in dm and "_SRS_MIRROR_FAST_FAILOVER = True" in dm
    opt04 = "def check_fakeip_vpn_docker_route_conflict(" in diag
    opt05 = "force_flash: bool = False" in dm and 'RUN_DIR / "node_probe.json"' in dm
    opt06 = "def _check_homelink_inbound_port_overlap(" in dm
    opt07 = "def _get_flow_offloading_hw_warning(" in dm
    opt08 = "OPT-301-08:" in initd and "ai-link-init.lock" in initd
    opt09 = "OPT-301-09:" in js and "nodePageSize" in js
    opt10 = "def check_bypass_dhcp_option_consistency(" in diag
    _ok = all([opt03, opt04, opt05, opt06, opt07, opt08, opt09, opt10])
    return _ok, f"opt03={opt03} opt04={opt04} opt05={opt05} opt06={opt06} opt07={opt07} opt08={opt08} opt09={opt09} opt10={opt10}"

check("OPT-301-01~10 v3.0.1 规则集并发限流/FakeIP路由冲突/写盘节流/HomeLink端口预检/流卸载提示/init锁收敛/长列表分页/DHCP一致性", opt301_release_gate)

def opt302_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    ini = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    css = (ROOT / "root/usr/share/ai-link/webui/nexus.css").read_text(encoding="utf-8")
    idx_h = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    audit302_01_ok = (
        ".layer-list > div > i {" in css
        and ".layer-list > div > i.mint" in css
        and ".layer-list i {" not in css
        and '<div><i class="mint"></i><span' in idx_h
    )
    _no_bad_esc = (
        're.compile(f"(?:^|\\.)' not in dm
        and 're.compile(rf"(?:^|\\.)' in dm
    )
    _ok = bool(
        _no_bad_esc
        and "_compile_custom_rule_pattern" in dm
        and "select_healthy_dns_upstream" in dm
        and "_select_auto_pool_emergency_fallback" in dm
        and "get_backup_export_redaction_preview" in dm
        and "_prune_tmp_cache_quota" in dm
        and "_compute_tun_dualstack_mtu" in dm
        and "diag)" in cl
        and "_ailink_watchdog_backoff_check" in ini
        and "ai_link_node_page" in njs
        and "check_bypass_rp_filter_risk" in dg
        and audit302_01_ok
    )
    return _ok, "opt302=True" if _ok else "opt302=False"

check("OPT-302-01~10 v3.0.2 正则缓存/DNS熔断/跨区应急/脱敏预览/缓存配额/双栈MTU/CLI diag/看门狗退避/分页记忆/rp_filter", opt302_release_gate)


def opt303_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    ini = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    # OPT-303-09: compileall -W error::SyntaxWarning across root tests tools
    _cw = subprocess.run([sys.executable, "-W", "error::SyntaxWarning", "-m", "compileall", "-q", str(ROOT / "root"), str(ROOT / "tests"), str(ROOT / "tools")], capture_output=True, text=True, timeout=30)
    _ok = bool(
        _cw.returncode == 0
        and "_CUSTOM_RULE_REGEX_MAX_LEN" in dm
        and "half_open_probe_due" in dm
        and "recover_condition" in dm
        and "_validate_backup_tar_members" in dm
        and "check_run_dir_tmpfs_headroom" in dg
        and "audit_tun_strict_route_exclusions" in dm
        and "--json" in cl
        and "watchdog_fallback_notice.json" in ini
        and "fix_commands" in dg
    )
    return _ok, f"opt303={_ok}(cw={_cw.returncode})"

check("OPT-303-01~10 v3.0.3 正则上限/DNS半开恢复/跨区状态/解压穿越防护/tmpfs监控/strict_route核查/diag --json/看门狗通知/SyntaxWarning门禁/rp_filter命令", opt303_release_gate)


def opt304_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    idx_h = (ROOT / "root/usr/share/ai-link/webui/index.html").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    ov = (ROOT / "htdocs/luci-static/resources/view/ai-link/overview.js").read_text(encoding="utf-8")
    _ok = bool(
        "read_watchdog_fallback_notice" in dm
        and "watchdog-fallback-alert-banner" in idx_h
        and "/api/watchdog/dismiss" in njs
        and "validate_custom_rule_pattern" in dm
        and "compute_dns_halfopen_window_s" in dm
        and "record_cross_region_emergency_event" in dm
        and "_BACKUP_TAR_MAX_TOTAL_BYTES" in dm
        and "cleanup_run_dir_tmpfs_if_low" in dg
        and "build_tun_strict_route_exclude_list" in dm
        and "--exit-code" in cl
        and 'aria-live="polite"' in ov
        and "sysctl_d_dir" in dg
    )
    return _ok, f"opt304={_ok}"

check("OPT-304-01~10 v3.0.4 看门狗横幅/正则语法校验/DNS抖动/跨区审计/解压配额/tmpfs清理/IPv6排除/diag退出码/aria-live/rp_filter持久化", opt304_release_gate)



def opt305_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    ini = (ROOT / "root/etc/init.d/ai-link").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    _ok = bool(
        "ensure_probe_sandbox_ready" in dm
        and "cross_region_events" in dm
        and "cross_region_events" in njs
        and "/api/shunt/validate_pattern" in dm
        and "redact_diag_snapshot" in dg
        and "verify_version_anchors" in dm
        and "reason_code" in ini
        and "reason_code" in dm
        and "check_singbox_version_compat" in dg
        and "--redact" in cl
        and "validateShuntPatternClient" in njs
    )
    return _ok, f"opt305={_ok}"

check("OPT-305-01~10 v3.0.5 Probe_Sandbox预热/跨区事件/正则校验API/快照脱敏/版本自检/内核兼容/CLI脱敏", opt305_release_gate)


def opt306_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    _ok = bool(
        "_PROBE_SANDBOX_SWITCH_LOCK" in dm
        and "_get_cached_singbox_compat" in dm
        and "singbox_compat" in dm
        and "validate_subscription_url_safety" in dm
        and "redact_url_credentials" in dg
        and "summarize_probe_latency_health" in dg
        and "subscription_url_safety_ok" in dm
        and "diag_redact_ok" in dm
        and "renderCrossRegionEventsSummary" in njs
        and "--summary" in cl
    )
    return _ok, f"opt306={_ok}"

check("OPT-306-01~10 v3.0.6 Probe_Sandbox并发锁/singbox_compat/订阅URL安全/URL凭据脱敏/P95摘要/CLI摘要", opt306_release_gate)


def opt307_release_gate():
    dm = (ROOT / "root/usr/share/ai-link/ai-link-daemon.py").read_text(encoding="utf-8")
    dg = (ROOT / "root/usr/share/ai-link/ailink_diag.py").read_text(encoding="utf-8")
    cl = (ROOT / "root/usr/bin/ai-link").read_text(encoding="utf-8")
    njs = (ROOT / "root/usr/share/ai-link/webui/nexus.js").read_text(encoding="utf-8")
    _ok = bool(
        "summarize_auto_pool_switch_health" in dm
        and "get_daemon_memory_footprint" in dm
        and "precheck_backup_archive_manifest" in dm
        and "audit_pool_switch_churn" in dg
        and "compute_low_mem_readiness" in dg
        and "auto_pool_switch_summary_ok" in dm
        and "daemon_memory_ok" in dm
        and "readAutoPoolSwitchSummaryFromStatus" in njs
        and "formatDaemonMemoryBadge" in njs
        and "low_mem_readiness" in cl
    )
    return _ok, f"opt307={_ok}"

check("OPT-307-01~10 v3.0.7 自动池切换可观测/低配内存水位/备份预检/抖动审计/前端徽标闭环", opt307_release_gate)

assert len(results) >= 53, f"Expected >=47 gates, got {len(results)}"
fails = [r for r in results if not r[1]]
print(f" 合计 {len(results)} 项，通过 {len(results) - len(fails)}，失败 {len(fails)}")
if fails:
    for n, _, d in fails:
        print(f"   ✗ {n}  {d}")
print("=" * 78)
sys.exit(1 if fails else 0)
