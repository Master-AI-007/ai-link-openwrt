# AI-LINK v3.0.2 (r84) 全量检查与重构验收报告

- **目标版本**：`v3.0.2` (`3.0.2-release-20261202-r84` / `PKG_VERSION:=3.0.2` / `PKG_RELEASE:=84` / `r84`)  
- **线上基线与版本推进依据**：  
  - **已确认验收并上线的基线版本（`v3.0.1`）**：依据 `FEEDBACK-Local-v3.0.1.md` 与 `00_STATE.json`，线上正式版 **`v3.0.1` (`r81`)** 已在真机 `10.10.10.77` 全绿通过 12 步验收并正式全量发布上线（GitHub `Release #462681834`、Commit `80a072fcff189efc0ed403cdb458f66da2fda005`、`cloudflare_url`: `https://ai-link-official.pages.dev`）。  
  - **本轮真机验收打回闭环（`r83 → r84`）**：已全量修复 `FEEDBACK-Local-v3.0.2.md` 全部 3 项问题：`LOCAL-302-01`（`ai-link-daemon.py:25548` `rf"(?:^|\.)..."` 消除 Python 3.13 `SyntaxWarning`）、`LOCAL-302-02`（`test_v102_full_regression.py:1588` `/\s+/g` 消除 `SyntaxWarning`）、`LOCAL-302-03`（`v242_deep_chaos_simulation.py` Stage 7.75 裸逗号元组改写为 `bool(...)` 与 `any(...)`），并通过 `python3 -W error::SyntaxWarning -m compileall -q` 全仓零警告校验。  
  - **本轮审计缺陷闭环（`r82 → r83`）**：已修复 `AUDIT-302-01`（「双层净网护盾架构」第 4 行改回 3 个直接子元素并收窄 `.layer-list > div > i` 与补充 `.mint` 背景）、`AUDIT-302-02`（`file_metrics` 强校验 64 位 SHA-256）、`AUDIT-302-03`（第七节基线校准为 `v3.0.1`）。  
  - **本轮升版开发（`v3.0.2` / `PKG_RELEASE:=84` / `r84`）**：依据 `AUDIT-Hydrogen-v3.0.1.md` 全部 10 项穿透优化建议，完整落地 `OPT-302-01 ~ OPT-302-10`。

## 一、v3.0.2 (r84) OPT-302-01 \~ 10 优化闭环对照表

| 编号 | 模块 | 优化说明 | 状态 |
| :---- | :---- | :---- | :---- |
| `OPT-302-01` | 正则缓存 | `ai-link-daemon.py` 新增 `_CUSTOM_RULE_REGEX_CACHE` / `_compile_custom_rule_pattern()` 预编译缓存 5×3 自定义分流规则 | 已通过 (`构建容器`) |
| `OPT-302-02` | DNS 熔断 | `ai-link-daemon.py` 新增 `select_healthy_dns_upstream()` 实现 DoH/DoT 双轨上游连续超时自动熔断切换 | 已通过 (`构建容器`) |
| `OPT-302-03` | 跨区应急 | `ai-link-daemon.py` 新增 `_select_auto_pool_emergency_fallback()` 在同区全灭且开启应急开关时按最低 RTT 临时接管并标注「跨区应急」 | 已通过 (`构建容器`) |
| `OPT-302-04` | 脱敏预览 | `ai-link-daemon.py` 新增 `get_backup_export_redaction_preview()` 导出 `.tgz` 前展示订阅 Token、HomeLink 私钥、面板口令哈希脱敏清单 | 已通过 (`构建容器`) |
| `OPT-302-05` | 缓存配额 | `ai-link-daemon.py` 新增 `_prune_tmp_cache_quota()` 于 `cleanup_temp_and_rotate_backups()` 中清理 `/tmp/ai-link-cache` 孤立临时文件 | 已通过 (`构建容器`) |
| `OPT-302-06` | 双栈 MTU | `ai-link-daemon.py` 新增 `_compute_tun_dualstack_mtu()` 针对 PPPoE+IPv6 场景协同下发 `mtu <= 1380` 与 `strict_route` 校验 | 已通过 (`构建容器`) |
| `OPT-302-07` | CLI 诊断 | `root/usr/bin/ai-link` 新增 `diag` 子命令，SSH 无浏览器场景一键输出 `ailink_diag` 摘要 | 已通过 (`构建容器`) |
| `OPT-302-08` | 看门狗退避 | `root/etc/init.d/ai-link` 新增 `_ailink_watchdog_backoff_check()` 汇总近 5 次退出码并在高频崩溃时安全回退直连 | 已通过 (`构建容器`) |
| `OPT-302-09` | 分页记忆 | `nexus.js` 新增 `ai_link_node_page` (`sessionStorage`) 页码记忆与平滑滚动复位，3s 轮询保持当前页码 | 已通过 (`构建容器`) |
| `OPT-302-10` | `rp_filter` 校验 | `ailink_diag.py` 新增并导出 `check_bypass_rp_filter_risk()` 检查旁路由非对称路由丢包风险 | 已通过 (`构建容器`) |

## 二、构建容器门禁与回归测试实测（标注口径：构建容器）

- **全量门禁 (`tests/gates_v101.py`, 构建容器)**：`48/48 PASS`（含 `OPT-302-01~10`）。  
- **诊断模块单测 (`tests/test_diag_module.py`, 构建容器)**：`30/30 PASS`（含 `OPT-302-10`）。  
- **API-UI 契约对齐 (`tools/check_api_ui_parity.py`, 构建容器)**：`PASS`（`backend_keys=31, frontend_reads=22, api_routes=117, missing=[]`）。  
- **Aster Design Lint (`node tools/design-lint.js`, 构建容器)**：`19/19 PASS`（0 违规，含 `19. innerhtml-xss`）。  
- **全量测试套件 (`tests/run_all.py`, 构建容器)**：`15/15 套件 PASS`（含 `test_v102_full_regression.py` `154/154 PASS`、`v242_deep_chaos_simulation.py` `138/138 PASS`、`--self-test` `PASS`）。  
- **五件套独立混沌验证 (`AI_LINK_SRC_ROOT`, 构建容器)**：脱离 `tests/` 目录独立运行 `v242_deep_chaos_simulation.py` `138/138 PASS`。  
- **真机实测口径说明**：本报告以上数值均为**构建容器**隔离目录验证结果；物理真机 `10.10.10.77` 的 12 步实机验收将在 Hydrogen 审计完成后由本地 Antigravity 执行。

## 三、历史问题与 P0/P1 安全基线保全

- 完整保留 `AI_LINK_CONF_DIR` 隔离写盘、升级配置幂等（IPv6、国内分流、GeoIP、`require_lan_auth`、订阅与自动节点池）、`_CN_V4_BUCKETS`、`_SHUNT_DOMAIN_FAST_MEMO`、`_SB_LINK_DEAD_RE`、`.srs_stage_` 原子回滚与 `lib_common.sh` 共享原语。

## 四、版本锚点与四方一致性核对

- `Makefile`: `PKG_VERSION:=3.0.2` / `PKG_RELEASE:=84`  
- `root/etc/ai-link/version`: `3.0.2`  
- `ai-link-daemon.py`: `APP_VERSION = "3.0.2"` / `APP_BUILD = "3.0.2-release-20261202-r84"`  
- `IPK control`: `Version: 3.0.2-r84`（已解包验证与 `Makefile` 一致）  
- `index.html`: 含 `<meta name="referrer" content="no-referrer">`、`<script defer>` 与静态资源 `?v=3.0.2-<md5_8>` 全量刷新一致（`14/14`）  
- `CHANGELOG.md` & `overview.js` & `ailink_diag.py`: 全量同步至 `3.0.2` / `r84`

## 五、交付物 11 行指纹表（与实际字节逐一匹配）

| 文件 | 字节大小（行数） | MD5 | SHA-256 |
| :---- | :---- | :---- | :---- |
| `AI-LINK-v3.0.2.tar.gz` | `1324783` (1,324,783 B) | `3ffb3f93da722a218799ac6472717e4f` | `943e21328d70d5b97d1cb207d8d0aa350b31e5456dc75dd5d75f2b3261f91867` |
| `luci-app-ai-link_3.0.2-r84_all.ipk` | `938828` (938,828 B) | `49079e35734f5cd51d1289ad14e0376f` | `dc8147ac830102627ef05356fb7e95b7eb45f231f0a1f8838b2a6eed5e36284b` |
| `v242_deep_chaos_simulation.py` | `415314` (5348 行 / 415,314 B) | `4de497bea70f55b13373d156043a6b29` | `d200b6d0c60598d4d8156e5d7deb0f552779e1a249b475568345b7ace9ecf8b2` |
| `root/usr/share/ai-link/ai-link-daemon.py` | `1968901` (34847 行 / 1,968,901 B) | `03c46ac187fa73ef78a0abda528f1ed1` | `0f783f8e236b1ec670207be892756101c6914a1ef486a46541e72a77ba6045f1` |
| `root/usr/share/ai-link/webui/nexus.js` | `640216` (11051 行 / 640,216 B) | `2b63c97201ac332d4cd51b9c639606fc` | `68df4999a427f72a0d60488abaf0b2ed9e783c1003409f77217ffa48db979956` |
| `root/usr/share/ai-link/webui/index.html` | `78567` (1003 行 / 78,567 B) | `0c6a36e35c7795615b6f62de9c664fac` | `004ddd7e949b15ac0afd99685e882d275a220964bca706a0307c1b41cb92b6b4` |
| `root/usr/share/ai-link/webui/nexus.css` | `151902` (4174 行 / 151,902 B) | `23a0f09eebeb29053f09d36b8d820eff` | `25fd985ae60a0285d4437f524cb65a3e3c32676e9fa0f8ad3160851a8e62b643` |
| `root/usr/share/ai-link/webui/nexus3d.js` | `88291` (2060 行 / 88,291 B) | `7d6990a7079f76b53f1fbd08925fb2c3` | `7e1955374f2d2449745bdb7ad9f90f141ff04e614b46b45951ea56072e216814` |
| `htdocs/luci-static/resources/view/ai-link/overview.js` | `41250` (783 行 / 41,250 B) | `c69da600bd5e0823bbc6e22eb9862d8d` | `6bedae67551a469451d7ee1ae680929a9161a97d44b680769c9fbd0f9aed1772` |
| `Makefile` | `4394` (95 行 / 4,394 B) | `f49b47fe401c941f7996bca222beb36c` | `53a8ca9dc3d76bbaefea52ef2a121f7253c42760de65559ef5a81e2e1df8b478` |
| `CHANGELOG.md` | `189629` (914 行 / 189,629 B) | `06184f0ca1cb86bb30bbb0f12c4bdb08` | `eb775eb904799d5ed363214fce8c204c23e290c93c701fa9e5678e35b723196b` |

## 六、标准五件套清单（零冗余）

1. `AI-LINK-v3.0.2.tar.gz`（顶层唯一 `ai-link-openwrt/`，0 重复，0 CRLF）  
2. `luci-app-ai-link_3.0.2-r84_all.ipk`（含 `conffiles` 与 `Version: 3.0.2-r84`，与源码包核心文件逐字节一致）  
3. `AI-LINK-v3.0.2-云端交接包-20261202.zip`（含完整 `tests/`、`tools/`、ipk、源码包与交接文档）  
4. `ai_link_v3_0_2.md`（本报告）  
5. `v242_deep_chaos_simulation.py`（独立混沌测试脚本，支持 `AI_LINK_SRC_ROOT` 脱离 `tests/` 运行）

## 七、Hydrogen 复审与本地 QA 交接说明

- `00_STATE.json` 已更新为 `stage = "READY_FOR_AUDIT"`、`current_version = "v3.0.2"`、`internal_revision = "r84"`、`base_released_version = "v3.0.1"`。  
- 请 Hydrogen 按 `PROMPT-02` 复审 `v3.0.2 (r84)` 五件套与 `OPT-302-01 ~ 10` 闭环情况；通过后交由本地 `10.10.10.77` 执行 12 步实机验收。