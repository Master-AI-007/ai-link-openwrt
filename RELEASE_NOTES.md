# AI-LINK v2.9.9 全量检查与重构验收报告

- **目标版本**：`v2.9.9` (`2.9.9-release-20261129-r78` / `PKG_VERSION:=2.9.9` / `PKG_RELEASE:=78` / `r78`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v2.9.8`）**：依据 `FEEDBACK-Local-v2.9.8.md` 与 `00_STATE.json`，线上正式版 **`v2.9.8` (`r76`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #461670163`、Commit `968508f01fd9c1ca0d08c24a0fab914949d932c7`、`cloudflare_url`: `https://ai-link-official.pages.dev`）。  
  - **本轮功能开发与审计闭环（`v2.9.9` / `PKG_RELEASE:=78` / `r78`）**：响应 `AUDIT-Hydrogen-v2.9.8.md` `OPT-299-01 ~ OPT-299-11` 并全量闭环 `AUDIT-Hydrogen-v2.9.9.md` 指出的 `AUDIT-299-01 ~ AUDIT-299-03`。

## 一、v2.9.9 (r78) OPT-299-01 \~ 11 与审计闭环对照表

| 编号 | 类别 | 优化/修复内容与落地点 | 验证状态 |
| :---- | :---- | :---- | :---- |
| `OPT-299-01` | 测试解耦 | `tests/v242_deep_chaos_simulation.py` `fx_dir_253` 与 `gates_254_txt` 解耦至 `SITE` 相对路径 | 已通过 (`构建容器`) |
| `OPT-299-02` | 超时门禁 | 核验 `ai-link-daemon.py` 全量 `subprocess.run` 携带 `timeout=`，并在 `gates_v101.py` 新增 AST 门禁 | 已通过 (`构建容器`) |
| `OPT-299-03` | HTTP 限流 | `ThreadingHTTPServer` 新增 `BoundedSemaphore(32)` 并发连接限流与异常结构化诊断记录 | 已通过 (`构建容器`) |
| `OPT-299-04` | 并发锁 | 为 `_get_groups_domain_fast_map()` 增加 `_SHUNT_DOMAIN_FAST_MEMO_LOCK = threading.Lock()` | 已通过 (`构建容器`) |
| `OPT-299-05` | 增量重载 | 新增 `_reload_dnsmasq_incremental()`（优先 `killall -HUP dnsmasq`，失败回退重启），替换 3 处非结构性重启 | 已通过 (`构建容器`) |
| `OPT-299-06` | 固件依赖 | `Makefile` `DEPENDS` 补齐 `+conntrack`，防止精简固件缺失连接跟踪工具 | 已通过 (`构建容器`) |
| `OPT-299-07` | 前端降频 | `nexus.js` 1s/3s 定时轮询接入 `document.hidden` 后台暂停与 `visibilitychange` 切回即时刷新 | 已通过 (`构建容器`) |
| `OPT-299-08` | XSS 门禁 | `tools/design-lint.js` 新增 Gate `19. innerhtml-xss` 检查 `.innerHTML =` 转义覆盖（0 未转义） | 已通过 (`构建容器`) |
| `OPT-299-09` | 异常可见 | `overview.js` 在 `safeFsRead` 与 `ensureLuciToken` 异常分支增加 `_recordBridgeErr(ctx, err)` | 已通过 (`构建容器`) |
| `OPT-299-10` | 端口预检 | 新增 `_check_dataplane_port_conflicts()`，切换 `data_plane_mode` 时返回 `port_conflict_warning` | 已通过 (`构建容器`) |
| `OPT-299-11` | 旁路由诊断 | `ailink_diag.py` 新增 `check_bypass_dnsmasq_localservice()` 并纳入 `__all__` 与单元测试 | 已通过 (`构建容器`) |
| `AUDIT-299-01` | 哈希强断言 | 打包脚本对所有产物执行 `len(md5)==32` 与 `^[0-9a-f]32$` 强校验，杜绝 33 位非法哈希 | 已通过 (`构建容器`) |
| `AUDIT-299-02` | 文档自动化 | `ai_link_v2_9_9.md` 从 `Makefile`、`ai-link-daemon.py` 与实测数据自动注入，消除模板错乱 | 已通过 (`构建容器`) |
| `AUDIT-299-03` | 独立运行 | 清理 `v242_deep_chaos_simulation.py` 4 处 `parents[1]` 硬编码为 `SITE`，支持脱离 `tests/` 独立运行 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`45/45 PASS`（含 `OPT-299-01~11`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`25/25 PASS`（含 `check_bypass_dnsmasq_localservice`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=117, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规，含 `19. innerhtml-xss`）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `135/135 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `135/135 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=2.9.9` / `PKG_RELEASE:=78`  
- `root/etc/ai-link/version`: `2.9.9`  
- `ai-link-daemon.py`: `APP_VERSION = "2.9.9"` / `APP_BUILD = "2.9.9-release-20261129-r78"`  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=2.9.9-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `2.9.9` / `r78`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v2.9.9.tar.gz` | `1314380` (1,314,380 B) | `6c07e3f5abe0231a003147bab15b0218` | `abfc7331c7333377f9c6e310f8f5cf658c7d2ae992a7111e95e8097fd0c54c18` |
| `luci-app-ai-link_2.9.9-r78_all.ipk` | `933604` (933,604 B) | `514c75fabb0b741186e59283a8e688c0` | `304ba50d973d86e8f3d97cadd5be0051cce994767b5597c963472f3273d37911` |
| `v242_deep_chaos_simulation.py` | `398525` (5265 行 / 398,525 B) | `dacee5698fa097bc36682607421b017b` | `bef82be2b8eaf57102cfea5fd78985108a67213f2c6370dce13f68175bae2b61` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1959129` (34625 行 / 1,959,129 B) | `37f0bc5dc07b707722e5ebe459ff369b` | `52603bfaab0fa30cad39110a7e3d648ec91151e83b2597b6added3f249c19edf` |
| `root/usr/share/ai-link/webui/nexus.js` | `639570` (11041 行 / 639,570 B) | `126dbccba022b6f6d14545c3c97dd679` | `2cc27c9233bde40c7af5463c6e93c793cc4cc0581b700c4acbba6bef66655829` |
| `root/usr/share/ai-link/webui/index.html` | `78666` (1006 行 / 78,666 B) | `8f3b35f699704a7640b2346730d3d5f8` | `7429f8899e48910fe037bdd237d8372a243314acf218aa771c9ff1de8f392e4c` |
| `root/usr/share/ai-link/webui/nexus.css` | `151804` (4174 行 / 151,804 B) | `8420c07529ddfc9a02441ac7d3e8c440` | `fa31a78a5478b8b9873bfeea1c5c935280d553ea49c6c58e5f9a99d2e93f9b6b` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41250` (783 行 / 41,250 B) | `6c36ecc6f5f9016cdbad5d351cd79ece` | `c1dc2a70028211f1d938113f3256ef8ffafafd2c01580516da086997486633a1` |
| `Makefile` | `4394` (95 行 / 4,394 B) | `6d0f7bd6679c923db6443d88f6ba0feb` | `d874418ce893aa41ee86c9a262e85a694e8b0ce5804635184517bdc526283948` |
| `CHANGELOG.md` | `185109` (880 行 / 185,109 B) | `6f572b4bba08f23bcfda24d2e7b15d77` | `e0842b144cd667c1a9ba0f1c8c1c503f38c11b0575f53a2f1374d4915b077b71` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v2.9.9.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_2.9.9-78_all.ipk`（含 `conffiles`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v2.9.9-云端交接包-20261129.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v2_9_9.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v2.9.9"`、`internal_revision = "r78"`、`base_released_version = "v2.9.8"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v2.9.9 (r78)` 五件套与 `AUDIT-299-01 ~ 03` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。