# AI-LINK v3.0.6 (r92) 全量检查与重构验收报告

- **目标版本**：`v3.0.6` (`3.0.6-release-20261204-r92` / `PKG_VERSION:=3.0.6` / `PKG_RELEASE:=92` / `r92`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.5`）**：依据 `FEEDBACK-Local-v3.0.5.md`、`FEEDBACK-Local-v3.0.5-r91.md` 与 `00_STATE.json`，线上正式版 **`v3.0.5` (`r91`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #469171778`、Commit `00f748985b0109857b0f952f93765733d9f30335`、`cloudflare_url`: `https://ai-link-official.pages.dev`、`cloudflare_deployment`: `b4e99430`）。  
  - **本轮升版开发（`v3.0.6` / `PKG_RELEASE:=92` / `r92`）**：依据 `FEEDBACK-Local-v3.0.5.md` 与体系化稳定性/安全/可观测性优化，完整落地 **`OPT-306-01 ~ OPT-306-10`**，并同步推进版本号与全仓资源指纹。

## 一、v3.0.6 (r92) OPT-306-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-306-01` | Probe\_Sandbox 并发锁 | `ensure_probe_sandbox_ready()` 新增 `_PROBE_SANDBOX_SWITCH_LOCK` 串行写锁与 2s 同节点幂等去重，防止并发 L7 探测抢占 `:7895` 沙盒出口 | 已通过 (`构建容器`) |
| `OPT-306-02` | 内核兼容状态暴露 | `/api/status` 与 `lite_fields` 新增 `singbox_compat`（`_get_cached_singbox_compat()` 60s 缓存），实时暴露 sing-box 内核版本基线兼容性 | 已通过 (`构建容器`) |
| `OPT-306-03` | 订阅 URL 安全校验 | 新增 `validate_subscription_url_safety()` 校验订阅协议（仅 http/https）、主机名、端口范围与非法控制字符，接入 `/api/subscriptions/add` 与 `/api/subscriptions/sync` | 已通过 (`构建容器`) |
| `OPT-306-04` | URL 凭据深度脱敏 | `ailink_diag.py` 新增 `redact_url_credentials()` 并接入 `redact_diag_snapshot()`，脱敏 URL 内嵌 `user:pass@` 与 `token=`/`key=`/`secret=` 查询参数 | 已通过 (`构建容器`) |
| `OPT-306-05` | 自检断言扩展 | `--self-test` 新增 `version_anchors_ok`、`subscription_url_safety_ok` 与 `diag_redact_ok` 自检断言 | 已通过 (`构建容器`) |
| `OPT-306-06` | 前端正则与事件渲染 | `nexus.js` `validateShuntPatternClient()` 补充正则末尾未闭合反斜杠校验，并新增 `renderCrossRegionEventsSummary()` 安全渲染跨区事件 | 已通过 (`构建容器`) |
| `OPT-306-07` | 延迟健康分位数摘要 | `ailink_diag.py` 新增 `summarize_probe_latency_health()` 输出 P50/P95/抖动与健康评级（`excellent`/`good`/`degraded`/`empty`） | 已通过 (`构建容器`) |
| `OPT-306-08` | CLI 单行摘要 | `root/usr/bin/ai-link` `diag` 子命令新增 `--summary` 参数，输出单行 \`AI-LINK DIAG \[OK | WARN\]\` 健康摘要 |
| `OPT-306-09` | 四方版本与指纹同步 | 全仓版本锚点与 `index.html` 14 处 `?v=3.0.6-<md5_8>` 静态资源指纹全量同步至 `v3.0.6 (r92)` | 已通过 (`构建容器`) |
| `OPT-306-10` | 门禁与混沌闭环 | `tests/gates_v101.py` 新增 `opt306_release_gate`、`tests/test_diag_module.py` 新增 `test_opt306_04/07`、`tests/v242_deep_chaos_simulation.py` 新增 `Stage 7.83` 全闭环验证 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **字节码零警告编译 (`python3 -W error::SyntaxWarning -m compileall`, 构建容器)**：`PASS`（0 警告）。  
- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`52/52 PASS`（含 `opt306_release_gate`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`34/34 PASS`（含 `test_opt306_04_redact_url_credentials`、`test_opt306_07_summarize_probe_latency_health`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=118, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `146/146 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `146/146 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.6` / `PKG_RELEASE:=92`  
- `root/etc/ai-link/version`: `3.0.6`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.6"` / `APP_BUILD = "3.0.6-release-20261204-r92"`  
- `IPK control`: `Version: 3.0.6-r92`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.6-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.6` / `r92`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.6.tar.gz` | `1352890` (1,352,890 B) | `7f748196b0e62e2a0ebccdd6d70234dd` | `7e44175aea1abf0cf441c847cde6f8355464c9ae1a00e9c9c16488a9369b207b` |
| `luci-app-ai-link_3.0.6-r92_all.ipk` | `954200` (954,200 B) | `2d79f38acc497f459be4b0d2d3ba333f` | `6a61a517112c69dae6bd5cf66421009914919b11efa2e7f2819f8144582084a5` |
| `v242_deep_chaos_simulation.py` | `451104` (5679 行 / 451,104 B) | `7378722f053787679953908d031dc6c7` | `4db352ac99f7ac7ead4c66500c52b8234fdd6f1d54d0292f64b3e7bd65d2bba2` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1993337` (35271 行 / 1,993,337 B) | `f88f320abdc99905fbc8b585c4a71492` | `a8cee55816d402e1b8db85f399f609103629926417b82faa530b123f130fbc30` |
| `root/usr/share/ai-link/webui/nexus.js` | `642490` (11095 行 / 642,490 B) | `35cc34e0a1c16cbc06615a1d69cd2b5e` | `ef62b1f209e3ab4f9268b9641e9f96b9bcfcbf5ecf60f9cb2d023d542f10dadc` |
| `root/usr/share/ai-link/webui/index.html` | `78961` (1007 行 / 78,961 B) | `c894e87b8b405b775b89c218703cab24` | `b62ae358a67bb4ee24c2b6896ead4cb20222dc1f34b3ae97022b3a7907fd5ada` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41283` (783 行 / 41,283 B) | `34bbf1b5c31b2ff027610348969b85c2` | `d2395993cd242278af38f70bb87ed0394d2b228a05b15791e9adab2be7dda9a3` |
| `Makefile` | `4497` (96 行 / 4,497 B) | `78f9dd6d8455ea3a100f7058ee386e6a` | `fc3b484608b91bd12686fe0e86c55bb4fed452fed5396918e91d37f5745d0d2d` |
| `CHANGELOG.md` | `198296` (979 行 / 198,296 B) | `489af40138affcbd29ae757c1c4c5f04` | `3a5024ba8a92c100b1b51f5ea8b71923f78f999951f7a7d27555e20f08616a37` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.6.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.6-r92_all.ipk`（含 `conffiles` 与 `Version: 3.0.6-r92`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.6-云端交接包-20261204.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_6.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.6"`、`internal_revision = "r92"`、`base_released_version = "v3.0.5"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.6 (r92)` 五件套与 `OPT-306-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。