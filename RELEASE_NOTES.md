# AI-LINK v3.0.4 (r90) 全量检查与重构验收报告

- **目标版本**：`v3.0.4` (`3.0.4-release-20261204-r90` / `PKG_VERSION:=3.0.4` / `PKG_RELEASE:=90` / `r90`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.3`）**：依据 `FEEDBACK-Local-v3.0.3-r89.md` 与 `00_STATE.json`，线上正式版 **`v3.0.3` (`r89`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #468758137`、Commit `f39e70eb5043465dada67745a5ea9fb2a3039448`、`cloudflare_url`: `https://ai-link-official.pages.dev`、`cloudflare_deployment`: `b8c57539`）。  
  - **本轮升版开发（`v3.0.4` / `PKG_RELEASE:=90` / `r90`）**：依据 `AUDIT-Hydrogen-v3.0.3.md` 全部 10 项穿透优化建议，完整落地 **`OPT-304-01 ~ OPT-304-10`**，并同步推进版本号与全仓资源指纹。

## 一、v3.0.4 (r90) OPT-304-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-304-01` | 看门狗横幅 | `ai-link-daemon.py` 新增 `read_watchdog_fallback_notice()` / `dismiss_watchdog_fallback_notice()`、暴露 `/api/status` 与 `POST /api/watchdog/dismiss`；`index.html` 与 `nexus.js` 新增 `#watchdog-fallback-alert-banner` 与一键消除交互 | 已通过 (`构建容器`) |
| `OPT-304-02` | 正则诊断 | `ai-link-daemon.py` 新增 `validate_custom_rule_pattern()` 捕获 `re.error` 并返回明确中文错误提示（`自定义分流正则表达式语法错误：...`），接入 `_compile_custom_rule_pattern()` | 已通过 (`构建容器`) |
| `OPT-304-03` | DNS 抖动 | `ai-link-daemon.py` 新增 `_DNS_FAILOVER_HALFOPEN_JITTER_S = 15.0` 与 `compute_dns_halfopen_window_s()`，为 `select_healthy_dns_upstream()` 注入 ±15s 随机抖动窗口防止惊群探测 | 已通过 (`构建容器`) |
| `OPT-304-04` | 跨区事件 | `ai-link-daemon.py` 新增 `record_cross_region_emergency_event()` 与 `load_cross_region_emergency_events()`，在 `_select_auto_pool_emergency_fallback()` 触发时以 `_atomic_write_text` 持久化至 `cross_region_events.json` | 已通过 (`构建容器`) |
| `OPT-304-05` | 备份配额 | `ai-link-daemon.py` 在 `_validate_backup_tar_members()` 新增 `_BACKUP_TAR_MAX_TOTAL_BYTES = 32 * 1024 * 1024`（`32 MB`）总解压字节配额校验并拦截 `quota_exceeded` | 已通过 (`构建容器`) |
| `OPT-304-06` | tmpfs 自清理 | `ailink_diag.py` 新增 `cleanup_run_dir_tmpfs_if_low()` 并扩展 `check_run_dir_tmpfs_headroom(..., auto_cleanup=False, min_free_pct=15.0)`，低于 15% 时截断超大日志（\>256KB）并清理 `.tmp`/`tmp_cache*` | 已通过 (`构建容器`) |
| `OPT-304-07` | IPv6 TUN 排除 | `ai-link-daemon.py` 新增 `build_tun_strict_route_exclude_list()` 与 `audit_tun_strict_route_exclusions()`，在 `ipv6_enabled=True` 且 `strict_route=True` 时自动追加 `fc00::/7` 与 `fe80::/10` | 已通过 (`构建容器`) |
| `OPT-304-08` | CLI 退出码 | `root/usr/bin/ai-link` `diag` 子命令支持 `--json` 与 `--exit-code` 任意顺序解析，检出严重问题（`ok is False`）时返回退出码 `2` | 已通过 (`构建容器`) |
| `OPT-304-09` | LuCI 无障碍 | `htdocs/luci-static/resources/view/ai-link/overview.js` 为 `#luci-ailink-msg` 补充 `role="status"` 与 `aria-live="polite"` | 已通过 (`构建容器`) |
| `OPT-304-10` | sysctl 持久化 | `ailink_diag.py` 扩展 `check_bypass_rp_filter_risk(..., sysctl_d_dir="/etc/sysctl.d")` 审计 `/etc/sysctl.d/*.conf` 持久化覆盖，输出 `persistent_ok`、`missing_persistence_keys` 与 `persist_commands` | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **字节码零警告编译 (`python3 -W error::SyntaxWarning -m compileall`, 构建容器)**：`PASS`（0 警告）。  
- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`50/50 PASS`（含 `opt304_release_gate`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`32/32 PASS`（含 `test_opt304_06_tmpfs_auto_cleanup`、`test_opt304_10_rp_filter_sysctl_d_persistence`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=118, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `144/144 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `144/144 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.4` / `PKG_RELEASE:=90`  
- `root/etc/ai-link/version`: `3.0.4`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.4"` / `APP_BUILD = "3.0.4-release-20261204-r90"`  
- `IPK control`: `Version: 3.0.4-r90`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.4-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.4` / `r90`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.4.tar.gz` | `1346207` (1,346,207 B) | `a2136f468f1e0025842bee334f792277` | `fbe63da7e3a2379ecd1c65c3e1f05b418a3cd71583bf00a2b04971c37f7b07dc` |
| `luci-app-ai-link_3.0.4-r90_all.ipk` | `951077` (951,077 B) | `d46a263f72839a95ab3886e7558116d9` | `a7586e5d9bce1e4f3ae6ad68aabfa8d459718af55ee047a2885659189bf679e8` |
| `v242_deep_chaos_simulation.py` | `443118` (5620 行 / 443,118 B) | `2221ca0b2aae3ac2f9b50c115d5c7c50` | `163015b4e6a1408c48ab540e268c4ca7121d571ffad98a1d9ed1a2be9e294641` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1988320` (35170 行 / 1,988,320 B) | `b7210ce1400326dbeed186ec6f0b0f43` | `7bbad236419eefb6ff593a6a7f39d6bc11165d2109e9528aa279ab131e2c9260` |
| `root/usr/share/ai-link/webui/nexus.js` | `641148` (11068 行 / 641,148 B) | `1d035d9f0a6a440b6f6dd5169c72c970` | `27cdeae2097bab846defc6c020556ba3d61dffd472bb69ac7087f9d6d6f42a37` |
| `root/usr/share/ai-link/webui/index.html` | `78961` (1007 行 / 78,961 B) | `024221318bc36a3a9049bd4ceb56c870` | `f73e0d4afa806122abe772c5626ffef2c1e624ca75fc85f0c44421b49e3eafbf` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41283` (783 行 / 41,283 B) | `676f5f1681b9e9ff04120b8b4416ae8b` | `d309351853f2775a452aeabe0cb827e88982e9a8dd9857a84a3982df430747f6` |
| `Makefile` | `4497` (96 行 / 4,497 B) | `441cd1de30d6333c340bbc697d71e4fd` | `c30ee2e9e4952225982117d5eec2f84315ed87e7b66557e6c02729bb52c77695` |
| `CHANGELOG.md` | `195283` (952 行 / 195,283 B) | `fe2ec9880f8d2b8dca10c2f6cd6eb5fa` | `04ecdbb9966e9d06142d804a6dc274e5aa41499e73f3587523a6d58759d0abfc` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.4.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.4-r90_all.ipk`（含 `conffiles` 与 `Version: 3.0.4-r90`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.4-云端交接包-20261204.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_4.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.4"`、`internal_revision = "r90"`、`base_released_version = "v3.0.3"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.4 (r90)` 五件套与 `OPT-304-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。