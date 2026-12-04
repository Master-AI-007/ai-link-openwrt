# AI-LINK v3.0.7 (r93) 全量检查与重构验收报告

- **目标版本**：`v3.0.7` (`3.0.7-release-20261205-r93` / `PKG_VERSION:=3.0.7` / `PKG_RELEASE:=93` / `r93`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.6`）**：依据 `FEEDBACK-Local-v3.0.6.md`、`FEEDBACK-Local-v3.0.6-r92.md` 与 `00_STATE.json`，线上正式版 **`v3.0.6` (`r92`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #469420543`、Commit `e1fe4e7bf0caa37e7e4280c3e7c5ce0c1862c7b6`、`cloudflare_url`: `https://ai-link-official.pages.dev`、`cloudflare_deployment`: `9fca4383`）。  
  - **本轮升版开发（`v3.0.7` / `PKG_RELEASE:=93` / `r93`）**：依据 `FEEDBACK-Local-v3.0.6.md` 持续改进建议（自动节点池切换可观测性、低配路由器内存占用与备份恢复端到端预检），完整落地 **`OPT-307-01 ~ OPT-307-10`**，并同步推进版本号与全仓资源指纹。

## 一、v3.0.7 (r93) OPT-307-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-307-01` | 自动池切换可观测 | 新增 `summarize_auto_pool_switch_health()` 并接入 `/api/status` 与 `lite_fields`，暴露总切换次数、近 1 小时切换与冷却突破统计 | 已通过 (`构建容器`) |
| `OPT-307-02` | 低配内存水位 | 新增 `get_daemon_memory_footprint()` 读取 `/proc/self/status` `VmRSS`/`VmHWM`，在 `/api/status` 暴露低配路由器内存占用与告警状态 | 已通过 (`构建容器`) |
| `OPT-307-03` | 备份恢复预检 | 新增 `precheck_backup_archive_manifest()`，在恢复前安全校验 `.tgz` 归档成员与核心配置文件完整性 | 已通过 (`构建容器`) |
| `OPT-307-04` | 切换抖动审计 | `ailink_diag.py` 新增 `audit_pool_switch_churn()` 滑动窗口检测节点池频繁切换抖动 | 已通过 (`构建容器`) |
| `OPT-307-05` | 自检断言扩展 | `--self-test` 新增 `auto_pool_switch_summary_ok` 与 `daemon_memory_ok` 自检断言 | 已通过 (`构建容器`) |
| `OPT-307-06` | 前端遥测消费 | `nexus.js` 新增 `readAutoPoolSwitchSummaryFromStatus()` 与 `formatDaemonMemoryBadge()` 安全渲染切换统计与内存徽标 | 已通过 (`构建容器`) |
| `OPT-307-07` | 低配内存评估 | `ailink_diag.py` 新增 `compute_low_mem_readiness()` 联合评估 RSS 与 tmpfs 剩余空间 | 已通过 (`构建容器`) |
| `OPT-307-08` | CLI 诊断扩展 | `root/usr/bin/ai-link` `diag` 补充 `low_mem_readiness` 指标并同步 `APP_VER="3.0.7"` | 已通过 (`构建容器`) |
| `OPT-307-09` | 四方版本与指纹同步 | 全仓版本锚点与 `index.html` 14 处 `?v=3.0.7-<md5_8>` 静态资源指纹全量同步至 `v3.0.7 (r93)` | 已通过 (`构建容器`) |
| `OPT-307-10` | 门禁与混沌闭环 | `tests/gates_v101.py` 新增 `opt307_release_gate`、`tests/test_diag_module.py` 新增 `test_opt307_04/07`、`tests/v242_deep_chaos_simulation.py` 新增 `Stage 7.84` 全闭环验证 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **字节码零警告编译 (`python3 -W error::SyntaxWarning -m compileall`, 构建容器)**：`PASS`（0 警告）。  
- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`53/53 PASS`（含 `opt307_release_gate`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`32/32 PASS`。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=118, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `147/147 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `147/147 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.7` / `PKG_RELEASE:=93`  
- `root/etc/ai-link/version`: `3.0.7`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.7"` / `APP_BUILD = "3.0.7-release-20261205-r93"`  
- `IPK control`: `Version: 3.0.7-r93`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.7-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.7` / `r93`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.7.tar.gz` | `1356129` (1,356,129 B) | `1eb926a519d8eb652b40181bec5d273f` | `4c8d102e0be52ede9d250a3d51934fb064346f19ecdf18e13157e6fbf3d5d2df` |
| `luci-app-ai-link_3.0.7-r93_all.ipk` | `956063` (956,063 B) | `b5c33dc5a8818073eb9564d9f1bf2c86` | `eb8f0f104fad95ec1dde6c66f9f43131ebf1bc4bedcbe11da6a08c0854002bca` |
| `v242_deep_chaos_simulation.py` | `456368` (5704 行 / 456,368 B) | `7144a03c598d2dd9630b41b8402c33fb` | `0b4fd7f29a85ee1db83677650e88b43699884456a1c8de6390843f124f3aac6f` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1996499` (35338 行 / 1,996,499 B) | `ca290ec0017c93c850d86e38de40b702` | `ef0723358a5b8e12bcd1cee26480447ca4f11d4c578686d98babe0a9efa6bc61` |
| `root/usr/share/ai-link/webui/nexus.js` | `643115` (11112 行 / 643,115 B) | `7dafdcb0f7157209d52cd9b03adc74ea` | `568320e3a85b0fa6989d3255c82cd5d1ef2925c40cbd671c240eb3c63b67bde1` |
| `root/usr/share/ai-link/webui/index.html` | `78961` (1007 行 / 78,961 B) | `9112ca91066a86b19dae84f2cc430b65` | `0f4368329fd3bec06aa558c3ceffc3f00c2e748306ebf82f976388dc189d49c8` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41283` (783 行 / 41,283 B) | `6e5a1505f1bf338ced8ae134e9cd6c3d` | `3e618aec58b6e40f24af00b46ede9e712c709a8994d0f28f9c61faa35ed216b6` |
| `Makefile` | `4497` (96 行 / 4,497 B) | `b234123460a40171cf412a7255a780e7` | `5c336fe82051b897e85de9c0b6a03f220c677d8ddc1f3d8ec893a7f4e70634fe` |
| `CHANGELOG.md` | `199640` (992 行 / 199,640 B) | `550be1b4e3d54a8fa8471cf2491a505b` | `888230e1af0292c5ac926a1b359e8d2ac2dda3590b9efaf3d4f9ac39fce06909` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.7.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.7-r93_all.ipk`（含 `conffiles` 与 `Version: 3.0.7-r93`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.7-云端交接包-20261205.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_7.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.7"`、`internal_revision = "r93"`、`base_released_version = "v3.0.6"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.7 (r93)` 五件套与 `OPT-307-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。