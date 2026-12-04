# AI-LINK v3.0.3 (r89) 全量检查与重构验收报告

- **目标版本**：`v3.0.3` (`3.0.3-release-20261203-r89` / `PKG_VERSION:=3.0.3` / `PKG_RELEASE:=89` / `r89`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.2`）**：依据 `FEEDBACK-Local-v3.0.2.md` 与 `00_STATE.json`，线上正式版 **`v3.0.2` (`r84`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #466677816`、Commit `b1e31b014b8eef43825b2d4e4aeed31153f4d49d`、`cloudflare_url`: `https://ai-link-official.pages.dev`）。  
  - **本轮真机驳回闭环（`r88 → r89`，`LOCAL-303-15 ~ 16`）**：`IsolatedProbePlane.probe_http` 显式捕获 `http.client.IncompleteRead`（在 `status_code > 0` 时抢救已读分块字节并继续解压校验）与 `http.client.HTTPException`；强校验 `PUT /proxies/Probe_Sandbox` 返回状态码（非 `200/204` 立即失败，严禁串节点假活）；`_quick_recheck_node_alive` 针对 AI 域名强制核查已知/实测出口地区并拦截 `UNSUPPORTED_AI_REGIONS`。  
  - **本轮真机驳回闭环（`r87 → r88`，`LOCAL-303-11 ~ 14`）**：`probe_node_service_l7` 在走 `:7895` `Probe_Sandbox` 前强制校验 `_is_node_test_budget_exceeded` 并记账 `_node_test_spend`；`_probe_real_node_http_region` 全量迁至 `:7895` `Probe_Sandbox`（零碰 `:7890` `Shunt_Google`/`Shunt_AI`/`AI_Best_Auto`）并在 Google 200 无重定向时通过 `cloudflare/chatgpt cdn-cgi/trace` 读取真实出口 `loc=`；`IsolatedProbePlane.probe_http` 提升读取上限至 256KB（`262144` B）并在解码前解压 gzip/deflate；`maintain_auto_node_pool_health` 默认 L7 超时提至 `5000ms` \+ 瞬时 TLS 重试 \+ 驱逐 `consecutive_fail >= 3` 死节点，`_quick_recheck_node_alive` 接入 `verify_url_ping_payload` 拦截 `sorry/index` 假活。  
  - **本轮架构级重构与真机复核闭环（`r86 → r87`，`USER_REPORTED-20261203-02` & `ARCH-AUTOPOOL-20261203` & `LOCAL-303-07 ~ 10`）**：抽离独立模块化引擎 `ailink_autopool.py`（`RegionClassifier` / `IsolatedProbePlane` / `PoolSelectionAndHealing` / `FailoverCoordinator`）；新增只回环探针入站 `probe-in (:7895)` 与 `Probe_Sandbox` 选择器及顶部路由规则，彻底隔离 L7 探测与用户流量；显式区分 `follow_redirects` 策略修复 Netflix `301` 假阴性；修复 `run_fail_open_check_once` 大小写无关匹配 `Auto_AI` 与 `_quick_recheck_node_alive` `node_id`/`target_url` 对齐；`maintain_auto_node_pool_health` 按 86400s TTL 重测过期 `svc` 并预排序 RTT。  
  - **本轮自动节点池长时观测与真机打回闭环（`r85 → r86`，`USER_REPORTED-20261203-01` & `LOCAL-303-01 ~ 06`）**：修复 `classify_node_region` `| SIN` 尾部误判串国；建立 `_probe_service_http_via_proxy` 真实 HTTP 状态码/Body 校验并解除 `gemini` 短接、恢复定期 300s L7 巡检；修复日志单目标抑制死锁与 `_quick_recheck_node_alive` 600ms 硬阈值并移除 `patrol_nodes[:4]` 截断；统一多线并发放宽逻辑与 Watchdog 防乒乓保护；增加游标式未测节点渐进探测；彻底隔离沙盒演练 `switch_history.json`。  
  - **本轮升版开发（`v3.0.3` / `PKG_RELEASE:=89` / `r89`）**：依据 `AUDIT-Hydrogen-v3.0.2.md` 全部 10 项穿透优化建议，完整落地 `OPT-303-01 ~ OPT-303-10`。

## 一、v3.0.3 (r89) OPT-303-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-303-01` | 正则上限 | `_compile_custom_rule_pattern()` 增加 `_CUSTOM_RULE_REGEX_MAX_LEN = 256` 与 `_CUSTOM_RULE_MAX_COUNT = 200` 上限防 ReDoS 回溯 | 已通过 (`构建容器`) |
| `OPT-303-02` | 半开恢复 | `select_healthy_dns_upstream()` 增加 300s 半开探测窗口 (`half_open_probe_due`) 避免长期滞留备用上游 | 已通过 (`构建容器`) |
| `OPT-303-03` | 跨区状态 | `_select_auto_pool_emergency_fallback()` 显式返回 `cooldown_remaining_s` 与 `recover_condition` | 已通过 (`构建容器`) |
| `OPT-303-04` | 解压防护 | `ai-link-daemon.py` 新增 `_validate_backup_tar_members()` 拦截 `.tgz` 路径穿越、绝对路径与 symlink 越界 | 已通过 (`构建容器`) |
| `OPT-303-05` | tmpfs 监控 | `ailink_diag.py` 新增并导出 `check_run_dir_tmpfs_headroom()` 监控 `/var/run/ai-link/` 内存目录空间 | 已通过 (`构建容器`) |
| `OPT-303-06` | `strict_route` | `ai-link-daemon.py` 新增 `audit_tun_strict_route_exclusions()` 核查 LAN 管理网段不被误吸入 TUN | 已通过 (`构建容器`) |
| `OPT-303-07` | CLI `--json` | `root/usr/bin/ai-link` `diag` 子命令支持 `--json` 机器可读紧凑输出 | 已通过 (`构建容器`) |
| `OPT-303-08` | 看门狗通知 | `init.d/ai-link` 看门狗触发回退直连后持久化写入 `$RUN_DIR/watchdog_fallback_notice.json` | 已通过 (`构建容器`) |
| `OPT-303-09` | 编译门禁 | 清理 `test_v102_full_regression.py:1609` `\s` 转义提示并在 `gates_v101.py` 固化 `-W error::SyntaxWarning` 全仓零警告门禁 | 已通过 (`构建容器`) |
| `OPT-303-10` | `rp_filter` 命令 | `check_bypass_rp_filter_risk()` 检出异常时自动生成可复制 `sysctl -w ...=2` 修复命令清单 `fix_commands` | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`49/49 PASS`（含 `OPT-303-01~10`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`32/32 PASS`（含 `OPT-303-05/10`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=117, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规，含 `19. innerhtml-xss`）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `143/143 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `143/143 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.3` / `PKG_RELEASE:=89`  
- `root/etc/ai-link/version`: `3.0.3`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.3"` / `APP_BUILD = "3.0.3-release-20261203-r89"`  
- `IPK control`: `Version: 3.0.3-r89`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.3-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.3` / `r89`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.3.tar.gz` | `1340648` (1,340,648 B) | `f3d656fd8fd3cf544968acfeb48dfeb8` | `6cc34570cf42c6ba25d27f7c016229747e9ad6f48f56415f6b4f6c58788d032d` |
| `luci-app-ai-link_3.0.3-r89_all.ipk` | `947781` (947,781 B) | `ee55f963e0d9dd133376b7c499be07b1` | `ed0297edc5885d3e0ee071bf36510d8c73c2275a9edab548d456daaa699d58d7` |
| `v242_deep_chaos_simulation.py` | `437527` (5579 行 / 437,527 B) | `c3a69ae4d38b8073e1119045912339f3` | `486fcf219c580233e73f801c0d827437f6ff6dc141946957b349e939f1e1d2a5` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1980980` (35022 行 / 1,980,980 B) | `b49a8b6956498c13152a11209c0a59f6` | `06a9344bb637f7b39580d4f777e6ed0a47426307585e47a0fac90ade154c8cad` |
| `root/usr/share/ai-link/webui/nexus.js` | `640216` (11051 行 / 640,216 B) | `2b63c97201ac332d4cd51b9c639606fc` | `68df4999a427f72a0d60488abaf0b2ed9e783c1003409f77217ffa48db979956` |
| `root/usr/share/ai-link/webui/index.html` | `78567` (1003 行 / 78,567 B) | `2634bed7c775a38d91666eb741611428` | `35b13b3a26494e8bba244c36227bf5d21724d5231d8a2d0f288f26c47bbf61a8` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41250` (783 行 / 41,250 B) | `9200d5252b655088fbe32f52d2b8c828` | `7787df8f4424077225925c0512b8854fb2e92efb891d465f7ae31471c58ff42a` |
| `Makefile` | `4497` (96 行 / 4,497 B) | `7020d12f7e7ff40089aea14bf65f7b7f` | `d73c11d168fbef90440f5ecf03a22d7383aa7bb06c6f54cfe68db780e8c3ad9e` |
| `CHANGELOG.md` | `193831` (938 行 / 193,831 B) | `7bff35fca5b09fd6b3b417df0455c71a` | `331cedb8d112d1245fcfd4efd8b0e3877b21d4009fd09748a4a2583bc53d9b03` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.3.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.3-r89_all.ipk`（含 `conffiles` 与 `Version: 3.0.3-r89`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.3-云端交接包-20261203.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_3.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.3"`、`internal_revision = "r89"`、`base_released_version = "v3.0.2"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.3 (r89)` 五件套与 `OPT-303-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。