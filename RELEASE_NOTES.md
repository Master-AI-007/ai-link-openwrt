# AI-LINK v3.0.5 (r91) 全量检查与重构验收报告

- **目标版本**：`v3.0.5` (`3.0.5-release-20261204-r91` / `PKG_VERSION:=3.0.5` / `PKG_RELEASE:=91` / `r91`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.4`）**：依据 `FEEDBACK-Local-v3.0.4.md`、`FEEDBACK-Local-v3.0.4-r90.md` 与 `00_STATE.json`，线上正式版 **`v3.0.4` (`r90`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #468933443`、Commit `0d2eb64dc8ac8960e98d4eea86d94698cdfd2967`、`cloudflare_url`: `https://ai-link-official.pages.dev`、`cloudflare_deployment`: `7ecadb8b`）。  
  - **本轮升版开发（`v3.0.5` / `PKG_RELEASE:=91` / `r91`）**：依据 `FEEDBACK-Local-v3.0.4.md` 行动计划与体系化稳定性/安全/可观测性优化，完整落地 **`OPT-305-01 ~ OPT-305-10`**，并同步推进版本号与全仓资源指纹。

## 一、v3.0.5 (r91) OPT-305-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-305-01` | Probe\_Sandbox 预热 | `ai-link-daemon.py` 新增 `ensure_probe_sandbox_ready()`，在单次服务可用性探测前通过 Clash API (`PUT /proxies/{PROBE_SANDBOX_OUTBOUND_TAG}`) 预热 `:7895` 沙盒出口并接入 `probe_node_service_l7()` | 已通过 (`构建容器`) |
| `OPT-305-02` | 跨区事件暴露 | `/api/status` 与 `lite_fields` 暴露最近 5 条 `cross_region_events`，`nexus.js` 新增 `readCrossRegionEventsFromStatus()` 消费实时跨区切换历史 | 已通过 (`构建容器`) |
| `OPT-305-03` | 分流正则预检 API | `ai-link-daemon.py` 新增 `POST /api/shunt/validate_pattern` 路由，保存前即时调用 `validate_custom_rule_pattern()` 返回语法校验与中文定位提示 | 已通过 (`构建容器`) |
| `OPT-305-04` | 诊断快照脱敏 | `ailink_diag.py` 新增 `redact_diag_snapshot()` 与 `_SENSITIVE_DIAG_KEYS`（覆盖 token/secret/password/key/cookie/auth），导出至 `__all__` | 已通过 (`构建容器`) |
| `OPT-305-05` | 四方版本锚点自检 | `ai-link-daemon.py` 新增 `verify_version_anchors()` 并在 `--self-test` 注入 `version_anchors_ok` 校验，确保源码包内版本串同源一致 | 已通过 (`构建容器`) |
| `OPT-305-06` | 看门狗原因码与 ISO 时间 | `root/etc/init.d/ai-link` 在 `watchdog_fallback_notice.json` 写入 `"reason_code":"crash_loop"`，`read_watchdog_fallback_notice()` 补齐 `reason_code` 与 UTC `ts_iso` | 已通过 (`构建容器`) |
| `OPT-305-07` | sing-box 内核兼容检查 | `ailink_diag.py` 新增 `check_singbox_version_compat()` 校验内核版本是否满足 `>= 1.11.0` 基线要求并导出至 `__all__` | 已通过 (`构建容器`) |
| `OPT-305-08` | CLI 诊断脱敏与内核检查 | `root/usr/bin/ai-link` `diag` 子命令新增 `--redact` 参数脱敏输出快照，并默认附带 `singbox_compat` 兼容结果 | 已通过 (`构建容器`) |
| `OPT-305-09` | 前端正则预校验 | `nexus.js` 新增 `validateShuntPatternClient(pattern)`，拦截空规则及前端可见括号/语法错误减少无效请求 | 已通过 (`构建容器`) |
| `OPT-305-10` | 门禁与混沌闭环 | `tests/gates_v101.py` 新增 `opt305_release_gate`、`tests/test_diag_module.py` 新增 `test_opt305_04/07`、`tests/v242_deep_chaos_simulation.py` 新增 `Stage 7.82` 全闭环验证 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **字节码零警告编译 (`python3 -W error::SyntaxWarning -m compileall`, 构建容器)**：`PASS`（0 警告）。  
- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`51/51 PASS`（含 `opt305_release_gate`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`32/32 PASS`（含 `test_opt305_04_redact_diag_snapshot`、`test_opt305_07_singbox_version_compat`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=118, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `145/145 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `145/145 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.5` / `PKG_RELEASE:=91`  
- `root/etc/ai-link/version`: `3.0.5`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.5"` / `APP_BUILD = "3.0.5-release-20261204-r91"`  
- `IPK control`: `Version: 3.0.5-r91`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.5-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.5` / `r91`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.5.tar.gz` | `1349825` (1,349,825 B) | `89429aeb20ea6c05ff71309121edf668` | `c8c6eeaafe3de7249032c968f5e3b22a0dccab4d25e63cc0be1aa9bc7b740468` |
| `luci-app-ai-link_3.0.5-r91_all.ipk` | `952663` (952,663 B) | `4a0099dff4192873cb6fec092bd62b7d` | `36cc97ae9c7781d236c4521dab07de7c6d52ce09c7075b9fc81e554d6812f78f` |
| `v242_deep_chaos_simulation.py` | `446538` (5658 行 / 446,538 B) | `17905dfe5590bfcc5b0647b144adcd28` | `4dc4d52fe8d1af3a817011f508a22939f28551ad45edab4a150b85f5dec7fc87` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1990608` (35219 行 / 1,990,608 B) | `8e86e50f941ec2e45934d81a0c9f968e` | `ae17899335202d0a0a215287c51803eb9c8f17edc70545525f2631a8e978bdeb` |
| `root/usr/share/ai-link/webui/nexus.js` | `641945` (11085 行 / 641,945 B) | `feefef1486230d0f3bdf6addc75b902d` | `4f7fccde2907f43f63fc3c0d56474fc08fa5e534da2bc352c2ee59b4470f03b2` |
| `root/usr/share/ai-link/webui/index.html` | `78961` (1007 行 / 78,961 B) | `08342d52af3c7fa263e72a8003f603b4` | `b8cf0a302c9906f4bca46b0425d75d652083f99eaa3501a167acfec238654440` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41283` (783 行 / 41,283 B) | `168970a6b09c882bc03000e530379523` | `6beb9b0e0cb4ee58221a18af7469e30cf0de04edda282e254e0e2321a9a9ff05` |
| `Makefile` | `4497` (96 行 / 4,497 B) | `107734ff68f4063962e7538a3c1c6826` | `1c5e792d44aa9895b34c7dd3300da6af4f3df60e5716f0aebee406461eb34865` |
| `CHANGELOG.md` | `196801` (966 行 / 196,801 B) | `9e0c7e04ad91162791e184c4aefe0488` | `31c6589caf2968f7ef47aae1f1c82d126033786699bbb952c98fc428cc54fb78` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.5.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.5-r91_all.ipk`（含 `conffiles` 与 `Version: 3.0.5-r91`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.5-云端交接包-20261204.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_5.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.5"`、`internal_revision = "r91"`、`base_released_version = "v3.0.4"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.5 (r91)` 五件套与 `OPT-305-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。