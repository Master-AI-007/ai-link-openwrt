# AI-LINK v3.0.1 (r81) 全量检查与重构验收报告

- **目标版本**：`v3.0.1` (`3.0.1-release-20261130-r81` / `PKG_VERSION:=3.0.1` / `PKG_RELEASE:=81` / `r81`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.0`）**：依据 `FEEDBACK-Local-v3.0.0.md` 与 `00_STATE.json`，线上正式版 **`v3.0.0` (`r80`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #462401203`、Commit `9997b65ec8e8e0d9247fe07364154dc84629dc4b`、`cloudflare_url`: `https://ai-link-official.pages.dev`）。  
  - **本轮升版开发（`v3.0.1` / `PKG_RELEASE:=81` / `r81`）**：依据 `AUDIT-Hydrogen-v3.0.0.md` 全部 10 项穿透优化建议，完整落地 `OPT-301-01 ~ OPT-301-10`。

## 一、v3.0.1 (r81) OPT-301-01 \~ 10 优化闭环对照表

| 编号 | 类别 | 优化内容与落地点 | 验证状态 |
| :---- | :---- | :---- | :---- |
| `OPT-301-01` | 打包门禁 | 保持并强化打包后解包 `.ipk` `control` 校验 `Version: 3.0.1-r81` 与 `Makefile` 严格一致 | 已通过 (`构建容器`) |
| `OPT-301-02` | 文档门禁 | 自动校验 `ai_link_v3_0_1.md` 表格与 `OPT-301-01~10` 一一匹配，禁止任何旧编号残留 | 已通过 (`构建容器`) |
| `OPT-301-03` | 规则集并发 | `ensure_srs_rulesets` 新增 `_SRS_DOWNLOAD_SEMAPHORE(2)` 并发限流与 `_SRS_MIRROR_FAST_FAILOVER` 镜像快切 | 已通过 (`构建容器`) |
| `OPT-301-04` | 路由冲突 | `ailink_diag.py` 新增并导出 `check_fakeip_vpn_docker_route_conflict()` 检测 Fake-IP 与 VPN/Docker 路由重叠 | 已通过 (`构建容器`) |
| `OPT-301-05` | 写盘节流 | `save_node_probe_store(..., force_flash=False)` 高频探测仅写 `RUN_DIR`，状态跃迁或 `force_flash` 时才镜像闪存 | 已通过 (`构建容器`) |
| `OPT-301-06` | 端口预检 | `ai-link-daemon.py` 新增 `_check_homelink_inbound_port_overlap()` 预检与 `panel`/`tproxy`/`mixed` 端口重叠 | 已通过 (`构建容器`) |
| `OPT-301-07` | 流卸载提示 | `ai-link-daemon.py` 新增 `_get_flow_offloading_hw_warning()` 检测硬件流卸载可能绕过 TProxy 策略路由 | 已通过 (`构建容器`) |
| `OPT-301-08` | 锁收敛 | `init.d/ai-link` `restart()` 与 `reload_service()` 收敛 `/var/lock/ai-link-init.lock` 防并发交错 | 已通过 (`构建容器`) |
| `OPT-301-09` | 长列表分页 | `nexus.js` 强化 \>500 节点列表分页兜底（`nodePageSize` 默认有界渲染） | 已通过 (`构建容器`) |
| `OPT-301-10` | DHCP 核查 | `ailink_diag.py` 新增并导出 `check_bypass_dhcp_option_consistency()` 核查旁路由 LAN DHCP Option 3/6 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`47/47 PASS`（含 `OPT-301-01~10`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`28/28 PASS`（含 `OPT-301-04` 与 `OPT-301-10`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=117, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规，含 `19. innerhtml-xss`）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `137/137 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `137/137 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.1` / `PKG_RELEASE:=81`  
- `root/etc/ai-link/version`: `3.0.1`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.1"` / `APP_BUILD = "3.0.1-release-20261130-r81"`  
- `IPK control`: `Version: 3.0.1-r81`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.1-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.1` / `r81`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.1.tar.gz` | `1320022` (1,320,022 B) | `9bef4eeed5f9aa061d46947f78c0bfe2` | `4712dae23a06672319e6ab6a8a61e2293422316a6be35d7cedcc49d62dd6c7a0` |
| `luci-app-ai-link_3.0.1-r81_all.ipk` | `935729` (935,729 B) | `cea4e020fa0f6a245323890f8aee8352` | `b49fea5767226409b4451456ab7d532e7283bc1635916916657240dc6d7a4bb1` |
| `v242_deep_chaos_simulation.py` | `407926` (5314 行 / 407,926 B) | `76ea56ac97ff3bffcdbd00ab2287eb65` | `6ae584a92d1747d64fab3eb8964f0878cb6f007e6a3c672aa24c66eb770b168b` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1961803` (34685 行 / 1,961,803 B) | `ef4e5d4105aeca26de3e133283e2450e` | `79fee3790beb106928568fe027fafd7751a7fe21f414e4e547d3fec3edf46a51` |
| `root/usr/share/ai-link/webui/nexus.js` | `639640` (11042 行 / 639,640 B) | `4530b50447e64293737bf01ac8f4cb29` | `ff877959359446947c2fdde6f0780dd64a7208b71907443b626ea0fcb41d8df0` |
| `root/usr/share/ai-link/webui/index.html` | `78692` (1006 行 / 78,692 B) | `1d24c9fcc6ed09f009046eb010512147` | `991d166a8a051d288d85bce70b3f31caea5d96f4fbaa659e2e692e67f5c8a101` |
| `root/usr/share/ai-link/webui/nexus.css` | `151804` (4174 行 / 151,804 B) | `8420c07529ddfc9a02441ac7d3e8c440` | `fa31a78a5478b8b9873bfeea1c5c935280d553ea49c6c58e5f9a99d2e93f9b6b` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41250` (783 行 / 41,250 B) | `474995e1f712a3c8f6686f1e31d6b752` | `9c6a14402b987edd19b48e2847018e984c5e75bc5c1b6e8a0e4f008aaf7b6fcb` |
| `Makefile` | `4394` (95 行 / 4,394 B) | `e60fdbc8046b4e70f6d8da4315504ee5` | `22003b813858bc41f599868c1d6484e36dd83ece16203d31102f11691311386d` |
| `CHANGELOG.md` | `187589` (900 行 / 187,589 B) | `5f166912514fdb7f4ff979681e86ea61` | `8ce9c7725a656abb7ea344642a4496072cd6de08dd56bd2c5851964ec9761f95` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.1.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.1-r81_all.ipk`（含 `conffiles` 与 `Version: 3.0.1-r81`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.1-云端交接包-20261130.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_1.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.1"`、`internal_revision = "r81"`、`base_released_version = "v3.0.0"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.1 (r81)` 五件套与 `OPT-301-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。