# AI-LINK v2.9.8 全量检查与重构验收报告

- **目标版本**：`v2.9.8` (`2.9.8-release-20261127-r76` / `PKG_VERSION:=2.9.8` / `PKG_RELEASE:=76` / `r76`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v2.9.7`）**：依据 `FEEDBACK-Local-v2.9.7.md` 与 `00_STATE.json`，线上正式版 **`v2.9.7` (`r75`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #460328108`、Commit `ba6139dcbbbbcbe55046d06aec4bb2e89bc2a5fa`、`cloudflare_url`: `https://ai-link-official.pages.dev`）。  
  - **本轮全栈架构优化落地（`v2.9.8` / `PKG_RELEASE:=76` / `r76`）**：响应 `AUDIT-Hydrogen-v2.9.7.md` 第四节 `OPT-298-01 ~ OPT-298-12`。

## 一、v2.9.8 (r76) OPT-298-01 \~ 12 增强闭环对照表

| 编号 | 类别 | 优化内容与落地点 | 验证状态 |
| :---- | :---- | :---- | :---- |
| `OPT-298-01` | Socket 释放 | `_udp_dns_query_a()` 改用 `with socket.socket(...)` 消除超时 FD 泄漏 | 已通过 (`构建容器`) |
| `OPT-298-02` | PPPoE 泛化 | `_detect_pppoe_adaptive_tun_mtu()` 动态扫描 `/sys/class/net/*/mtu` 兼容 `eth0.10`/`pppoe-wan2` | 已通过 (`构建容器`) |
| `OPT-298-03` | 并发锁退出 | `init.d/ai-link` `start_service()` 抢锁失败记录告警并安全退出，消除双实例并发 | 已通过 (`构建容器`) |
| `OPT-298-04` | 端口探测兼容 | `init.d/ai-link` 优先使用 `ss -tuln` 检测 `panel_port`，不可用时回退 `netstat` | 已通过 (`构建容器`) |
| `OPT-298-05` | 定时器防竞态 | `_delayed_fakeip_purge()` 增加 `_FAKEIP_PURGE_TIMER` 取消句柄与 `_FAKEIP_PURGE_GEN` 代数令牌 | 已通过 (`构建容器`) |
| `OPT-298-06` | 半开快恢 | 新增 `compute_adaptive_half_open_cooldown_s()` 支持低健康池缩短半开复测冷却 | 已通过 (`构建容器`) |
| `OPT-298-07` | 异常收敛 | 收窄 `_delayed_fakeip_purge()` 与 `_detect_pppoe_adaptive_tun_mtu()` 异常捕获口径 | 已通过 (`构建容器`) |
| `OPT-298-08` | 地区回退修正 | `_normalize_group_shunt_params()` `manual` 模式非法地区默认回退修正为 `"ALL"` | 已通过 (`构建容器`) |
| `OPT-298-09` | 卸载先停服 | `uninstall.sh` 先执行 `/etc/init.d/ai-link stop` 与 `disable` 再清理进程与文件 | 已通过 (`构建容器`) |
| `OPT-298-10` | 闪存减负 | `_record_applied_core_rule_hash()` 同哈希跳过闪存重写，减少路由器闪存擦写 | 已通过 (`构建容器`) |
| `OPT-298-11` | 存储收敛 | `NexusStorage.getJson(key, fallback)` 收敛 `nexus.js` 6 处重复内联解析代码 | 已通过 (`构建容器`) |
| `OPT-298-12` | 路径解耦 | `v242_deep_chaos_simulation.py` 支持 `AI_LINK_SRC_ROOT` 环境变量与多级路径解析 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`44/44 PASS`（含 `opt298_release_gate`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`24/24 PASS`。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=117, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`18/18 PASS`（0 违规）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `134/134 PASS`、`--self-test` `PASS`）。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=2.9.8` / `PKG_RELEASE:=76`  
- `root/etc/ai-link/version`: `2.9.8`  
- `ai-link-daemon.py`: `APP_VERSION = "2.9.8"` / `APP_BUILD = "2.9.8-release-20261127-r76"`  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=2.9.8-<md5_8>` 全量刷新一致  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `2.9.8` / `r76`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v2.9.8.tar.gz` | `1310771` (1,310,771 B) | `444e2d30842d8de2263c0290d81c9945` | `b6e4b29aec84596114dfc6a33be90216095aa2443af6b95ddbc175fc35ff4ef7` |
| `luci-app-ai-link_2.9.8-r76_all.ipk` | `932028` (932,028 B) | `b8c6ef645c4210c86526f0123c68bef0` | `1f91d89b95445051ea5921d56ab46426c27448a687362553eb05036809c198c5` |
| `v242_deep_chaos_simulation.py` | `394538` (5234 行 / 394,538 B) | `d97b99aa0d30c053301c7cc4a2013853` | `18e684e04393d6b2d74c5d72c360c5c3f8395f059ac4db67748b2e6eb1bfc865` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1955930` (34564 行 / 1,955,930 B) | `cfd0aa6856db293192648674dc394158` | `b26679d65d9920a6a8fe9bc3b8e57924318a024a1fb37cca84891446c800eadf` |
| `root/usr/share/ai-link/webui/nexus.js` | `639210` (11038 行 / 639,210 B) | `71c5526fd9f605be2d2f289b0b9104c8` | `95a0de2233f7e4d8ae2c01d80046215efa60a19477a18f2ce8cd144c1309da5b` |
| `root/usr/share/ai-link/webui/index.html` | `78666` (1006 行 / 78,666 B) | `18712e23aed0ee7d9f68201918af5fd7` | `b5ed69e29f541c65446d3cadb81f27718a52201035084ff12905e9d13ddae42e` |
| `root/usr/share/ai-link/webui/nexus.css` | `151804` (4174 行 / 151,804 B) | `8420c07529ddfc9a02441ac7d3e8c440` | `fa31a78a5478b8b9873bfeea1c5c935280d553ea49c6c58e5f9a99d2e93f9b6b` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `40725` (774 行 / 40,725 B) | `9d0524bac5d9301af487530f190565c5` | `b31664ec564baabdc46023842edff30c7b45bf85b45d1c23c9733f5a4479246d` |
| `Makefile` | `4383` (95 行 / 4,383 B) | `92db093d403a66f75e59611afa9103c9` | `b59af6eafa48450013b57cd55982eb475af654e2bf5a125cacdbcd53a868d5d8` |
| `CHANGELOG.md` | `183600` (866 行 / 183,600 B) | `1d436e59c76e51f064512ddb8b14b5fc` | `f1d9e070373b5155787b98af19833b7782b6efb705d954b76b69c8fe9aa7d5f1` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v2.9.8.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_2.9.8-r76_all.ipk`（含 `conffiles`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v2.9.8-云端交接包-20261127.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v2_9_8.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT`）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v2.9.8"`、`pkg_release = 76`、`build_revision = "r76"`、`base_released_version = "v2.9.7"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v2.9.8 (r76)` 五件套与 `OPT-298-01 ~ 12`；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。