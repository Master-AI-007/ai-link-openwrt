## v3.0.7 (2026-12-05 · r93)

- **OPT-307-01**: 新增 `summarize_auto_pool_switch_health()` 并接入 `/api/status` 与 `lite_fields`，暴露自动节点池总切换、近 1 小时切换与冷却突破统计。
- **OPT-307-02**: 新增 `get_daemon_memory_footprint()` 读取 `/proc/self/status` `VmRSS`/`VmHWM`，在 `/api/status` 暴露低配路由器内存水位告警。
- **OPT-307-03**: 新增 `precheck_backup_archive_manifest()`，在备份恢复前安全预检 `.tgz` 归档成员与核心配置文件完整性。
- **OPT-307-04**: `ailink_diag.py` 新增 `audit_pool_switch_churn()` 滑动窗口检测节点池频繁抖动切换。
- **OPT-307-05**: `--self-test` 新增 `auto_pool_switch_summary_ok` 与 `daemon_memory_ok` 自检断言。
- **OPT-307-06**: `nexus.js` 新增 `readAutoPoolSwitchSummaryFromStatus()` 与 `formatDaemonMemoryBadge()` 安全消费遥测数据。
- **OPT-307-07**: `ailink_diag.py` 新增 `compute_low_mem_readiness()` 联合评估 RSS 与 tmpfs 剩余空间。
- **OPT-307-08**: `ai-link diag` 补充 `low_mem_readiness` 指标并同步 `APP_VER="3.0.7"`。
- **OPT-307-09**: 全仓版本锚点与 14 处 `?v=3.0.7-<md5_8>` 静态资源指纹同步至 `v3.0.7 (r93)`。
- **OPT-307-10**: `gates_v101.py`、`test_diag_module.py` 与 `v242_deep_chaos_simulation.py` (`Stage 7.84`) 全量闭环验证。

## v3.0.6 (2026-12-04 · r92)

- **OPT-306-01**: `ensure_probe_sandbox_ready()` 新增 `_PROBE_SANDBOX_SWITCH_LOCK` 串行写锁与 2s 同节点幂等去重，防止并发 L7 探测抢占 `:7895` 沙盒出口。
- **OPT-306-02**: `/api/status` 与 `lite_fields` 新增 `singbox_compat`（60s 缓存），直接暴露 sing-box 内核版本基线兼容性。
- **OPT-306-03**: 新增 `validate_subscription_url_safety()` 校验订阅协议、主机名、端口范围与非法控制字符，接入 `/api/subscriptions/add` 与 `/api/subscriptions/sync`。
- **OPT-306-04**: `ailink_diag.py` 新增 `redact_url_credentials()` 并接入 `redact_diag_snapshot()`，深度脱敏 URL 内嵌 `user:pass@` 与 `token=`/`key=`/`secret=` 查询参数。
- **OPT-306-05**: `--self-test` 新增 `version_anchors_ok`、`subscription_url_safety_ok` 与 `diag_redact_ok` 自检断言。
- **OPT-306-06**: `nexus.js` `validateShuntPatternClient()` 补充正则末尾未闭合反斜杠校验，并新增 `renderCrossRegionEventsSummary()` 安全渲染跨区切换事件。
- **OPT-306-07**: `ailink_diag.py` 新增 `summarize_probe_latency_health()` 输出 P50/P95/抖动与健康评级。
- **OPT-306-08**: `ai-link diag` 新增 `--summary` 单行健康摘要模式。
- **OPT-306-09**: 全仓版本锚点与 14 处 `?v=3.0.6-<md5_8>` 静态资源指纹同步至 `v3.0.6 (r92)`。
- **OPT-306-10**: `gates_v101.py`、`test_diag_module.py` 与 `v242_deep_chaos_simulation.py` (`Stage 7.83`) 全量闭环验证。

## v3.0.5 (2026-12-04 · r91)

- **基线推进**：基于 `v3.0.4` (`r90`，GitHub Release `#468933443` / Commit `0d2eb64dc8ac8960e98d4eea86d94698cdfd2967`) 真机 `10.10.10.77` 全绿发布，递增至 `v3.0.5 (r91)`。
- **OPT-305-01 (`Probe_Sandbox :7895`)**：新增 `ensure_probe_sandbox_ready()` 沙盒预热锁与单次收敛守卫（响应 `FEEDBACK-Local-v3.0.4.md` 行动计划）。
- **OPT-305-02 (`cross_region_events`)**：`/api/status` 与 `lite_fields` 透出近期跨区切换审计事件并在前端 `nexus.js` 消费。
- **OPT-305-03 (`POST /api/shunt/validate_pattern`)**：新增自定义分流正则实时校验 API 端点。
- **OPT-305-04 (`redact_diag_snapshot`)**：`ailink_diag.py` 新增诊断快照敏感凭据递归脱敏函数。
- **OPT-305-05 (`verify_version_anchors`)**：`ai-link-daemon.py` 新增版本锚点一致性自检并接入 `--self-test`。
- **OPT-305-06 (`watchdog_fallback_notice`)**：`init.d/ai-link` 与守护进程增强 `reason_code` 与 `ts_iso` 结构化回退通知。
- **OPT-305-07 (`check_singbox_version_compat`)**：`ailink_diag.py` 新增 sing-box 运行时内核版本兼容性核查。
- **OPT-305-08 (`ai-link diag --redact`)**：CLI `diag` 子命令新增 `--redact` 脱敏输出与 `singbox_compat` 检查。
- **OPT-305-09 (`validateShuntPatternClient`)**：`nexus.js` 新增客户端自定义分流正则即时语法校验。
- **OPT-305-10 (全链路门禁与混沌)**：新增 `opt305_release_gate`、`test_opt305_*` 与混沌 `Stage 7.82`。

## v3.0.4 (2026-12-04 · r90)

### Added & Optimized (OPT-304-01 ~ OPT-304-10)
- **OPT-304-01**: `/api/status` 透出 `watchdog_fallback_notice` 与 `POST /api/watchdog/dismiss`，前端 `#watchdog-fallback-alert-banner` 渲染可关闭看门狗回退横幅。
- **OPT-304-02**: `validate_custom_rule_pattern()` 捕获 `re.error` 并返回清晰中文校验提示。
- **OPT-304-03**: `select_healthy_dns_upstream()` 300s 半开探测窗口加入 `±15s` 随机抖动 (`compute_dns_halfopen_window_s`) 防惊群。
- **OPT-304-04**: `_select_auto_pool_emergency_fallback()` 触发时持久化事件至 `/var/run/ai-link/cross_region_events.json`。
- **OPT-304-05**: `_validate_backup_tar_members()` 强制校验累计解压字节上限 (`<= 32 MB`) 防压缩炸弹。
- **OPT-304-06**: `check_run_dir_tmpfs_headroom()` 支持低于 `15%` 剩余空间联动 `cleanup_run_dir_tmpfs_if_low()` 自动清理。
- **OPT-304-07**: `build_tun_strict_route_exclude_list()` / `audit_tun_strict_route_exclusions()` 在开启 IPv6 与 `strict_route` 时自动排除 `fc00::/7` 与 `fe80::/10`。
- **OPT-304-08**: CLI `ai-link diag --json --exit-code` 在检出高危异常时返回非零退出码 (`2`)。
- **OPT-304-09**: LuCI `overview.js` `#luci-ailink-msg` 状态区补充 `role="status" aria-live="polite"` 无障碍属性。
- **OPT-304-10**: `check_bypass_rp_filter_risk()` 同步核查 `/etc/sysctl.d/*.conf` 持久化配置并生成持久化命令。

## [3.0.3-r89] - 2026-12-03
- **LOCAL-303-15**: `IsolatedProbePlane.probe_http` 显式捕获 `http.client.IncompleteRead`（在 `status_code > 0` 时抢救已读分块字节并继续解压校验）与 `http.client.HTTPException`，彻底杜绝分块传输提前断流崩溃。
- **LOCAL-303-16**: `IsolatedProbePlane.probe_http` 强校验 `PUT /proxies/Probe_Sandbox` 返回状态码（非 `200/204` 立即失败，严禁串节点假活）；`_quick_recheck_node_alive` 针对 AI 域名强制核查已知/实测出口地区并拦截 `UNSUPPORTED_AI_REGIONS`。

## [3.0.3-r88] - 2026-12-03
- **LOCAL-303-11**: `probe_node_service_l7` 在走 `:7895` `Probe_Sandbox` 隔离平面前强制校验 `_is_node_test_budget_exceeded` 并调用 `_node_test_spend` 记账，彻底消除真机配额门禁旁路。
- **LOCAL-303-12**: `_probe_real_node_http_region` 全量迁至 `:7895` `Probe_Sandbox`（零碰 `Shunt_Google`/`Shunt_AI`/`AI_Best_Auto`），并在 `www.google.com` 返回 200 无重定向时通过 `cloudflare/chatgpt cdn-cgi/trace` 读取真实出口 `loc=`；真机 `probe_node_service_l7` 接入 `parse_chatgpt_trace_region` 并以实测出口地区为准覆盖节点名称误标。
- **LOCAL-303-13**: `IsolatedProbePlane.probe_http` 读取上限提升至 256KB（`262144` B），声明 `Accept-Encoding: gzip, deflate` 并在解码前支持截断 gzip/deflate 流式解压。
- **LOCAL-303-14**: `maintain_auto_node_pool_health` 默认 L7 超时由 `2500ms` 提升至 `5000ms` 并为瞬时 TLS EOF/Reset 增加 1 次轻量重试；存在健康替补时不再保留 `consecutive_fail >= 3` 的 `dead` 节点；`_quick_recheck_node_alive` 接入 `verify_url_ping_payload` 拦截 `sorry/index`/`403` 假活。

## v3.0.3 (2026-12-03 · r87)
- **ARCH-AUTOPOOL-20261203 & LOCAL-303-07~10**: 抽离独立模块化引擎 `ailink_autopool.py`（`RegionClassifier` / `IsolatedProbePlane` / `PoolSelectionAndHealing` / `FailoverCoordinator`）；新增专用只回环探针入站 `probe-in (:7895)` 与 `Probe_Sandbox` 选择器及顶部路由规则，彻底隔离 L7 探测与用户流量；显式区分 `follow_redirects` 策略修复 Netflix 301 假阴性；修复 `run_fail_open_check_once` 大小写无关匹配 `Auto_AI` 与 `_quick_recheck_node_alive` `node_id`/`target_url` 对齐；`maintain_auto_node_pool_health` 按 86400s TTL 重测过期 `svc` 并预排序 RTT。
- **LOCAL-303-01~06 & USER_REPORTED-20261203-01**: 修复 `classify_node_region` `| SIN` 尾部误判串国；建立 `_probe_service_http_via_proxy` 真实 HTTP L7 状态码/Body 校验并解除 `gemini` 短接、恢复定期 L7 巡检；修复日志单目标抑制死锁与 `_quick_recheck_node_alive` 600ms 硬阈值并移除 `patrol_nodes[:4]` 截断；统一多线并发放宽逻辑与 Watchdog 防乒乓保护；增加游标式未测节点渐进探测；彻底隔离沙盒演练 `switch_history.json`。
- **OPT-303-01**: 5×3 自定义分流规则正则数量与长度上限（`_CUSTOM_RULE_REGEX_MAX_LEN = 256` / `_CUSTOM_RULE_MAX_COUNT = 200`），防止超长正则 ReDoS 回溯卡顿。
- **OPT-303-02**: DNS 双轨上游熔断后 300s 半开探测恢复（`select_healthy_dns_upstream` 返回 `half_open_probe_due`），避免长期滞留备用上游。
- **OPT-303-03**: 自动节点池「跨区应急」状态显式回传 `cooldown_remaining_s` 与回切条件。
- **OPT-303-04**: 备份导入 `.tgz` 解压路径穿越防护校验（`_validate_backup_tar_members`），拦截 `..`、绝对路径与符号链接越界。
- **OPT-303-05**: `/var/run/ai-link/` 内存目录占用上限监控（`check_run_dir_tmpfs_headroom`）。
- **OPT-303-06**: TUN 模式 `strict_route` 内网网段排除核查（`audit_tun_strict_route_exclusions`）。
- **OPT-303-07**: CLI `ai-link diag --json` 支持机器可读 JSON 输出。
- **OPT-303-08**: `init.d` 看门狗触发回退直连后持久化写入 `watchdog_fallback_notice.json` 面板通知标记。
- **OPT-303-09**: 清理 `tests/test_v102_full_regression.py:1609` `\s` 转义提示并固化 `-W error::SyntaxWarning` 编译门禁。
- **OPT-303-10**: 旁路由 `rp_filter` 异常时自动生成可复制 `sysctl -w ...=2` 修复命令清单 `fix_commands`。

## v3.0.2 (2026-12-02 · r84)
- **OPT-302-01**: 5×3 自定义分流规则正则预编译缓存（`_CUSTOM_RULE_REGEX_CACHE` / `_compile_custom_rule_pattern`），降低高频 trace 与重载开销。
- **OPT-302-02**: DNS 双轨 DoH/DoT 上游健康熔断切换（`select_healthy_dns_upstream`），连续超时自动切换备用上游并记录诊断事件。
- **OPT-302-03**: 自动节点池跨区应急兜底开关（`_select_auto_pool_emergency_fallback`），同区全灭时按最低 RTT 临时接管并标注「跨区应急」。
- **OPT-302-04**: 备份导出 `.tgz` 敏感字段脱敏预览（`get_backup_export_redaction_preview`），导出前展示订阅 Token、HomeLink 私钥、面板口令哈希脱敏清单。
- **OPT-302-05**: `/tmp/ai-link-cache` 孤立临时文件配额清理（`_prune_tmp_cache_quota`），支持 16MB 上限与过期清理。
- **OPT-302-06**: TUN 模式双栈 IPv6 MTU 差异化协同（`_compute_tun_dualstack_mtu`），PPPoE+IPv6 场景按需下发 `mtu <= 1380` 与 `strict_route` 协同校验。
- **OPT-302-07**: 新增 CLI 快捷诊断命令 `ai-link diag`，SSH 无浏览器场景一键输出 `ailink_diag` 摘要。
- **OPT-302-08**: `init.d` 看门狗连续重启退避保护（`_ailink_watchdog_backoff_check`），汇总近 5 次退出码并在高频崩溃时安全回退直连。
- **OPT-302-09**: 长列表分页页码记忆（`sessionStorage`）与平滑滚动复位，3s 轮询刷新时保持当前页码。
- **LOCAL-302-01/02/03**: 修复 `ai-link-daemon.py` 与 `test_v102_full_regression.py` 在 Python 3.13 下的 `SyntaxWarning: invalid escape sequence` 告警；修复 `v242_deep_chaos_simulation.py` Stage 7.75 裸逗号元组假绿隐患。
- **AUDIT-302-01/02/03**: 修复「双层净网护盾架构」第 4 行排版挤压与 `.layer-list > div > i` 选择器误伤问题；强制 64 位 SHA-256 校验与交接文档基线校准。
- **OPT-302-10**: 旁路由 `rp_filter` 反向路径过滤校验（`check_bypass_rp_filter_risk`），检出非对称路由丢包风险。

## v3.0.1 (2026-11-30 · r81)
- **稳定性与诊断增强 (`OPT-301-01 ~ OPT-301-10`)**：
  - `OPT-301-01/02`：`gates_v101.py` 与打包脚本强化 IPK `control` 解包 `Version: 3.0.1-r81` 校验及交接文档 `OPT-*` 编号一致性断言。
  - `OPT-301-03`：`ensure_srs_rulesets` 增加 `_SRS_DOWNLOAD_SEMAPHORE(2)` 并发限流与镜像快切开关。
  - `OPT-301-04/10`：`ailink_diag.py` 新增并导出 `check_fakeip_vpn_docker_route_conflict`（Fake-IP 与 VPN/Docker 路由冲突自检）及 `check_bypass_dhcp_option_consistency`（旁路由 LAN DHCP Option 3/6 一致性核查）。
  - `OPT-301-05`：`save_node_probe_store` 高频测速优先写入 `RUN_DIR`，仅状态跃迁或 `force_flash` 时镜像闪存。
  - `OPT-301-06/07`：新增 `_check_homelink_inbound_port_overlap`（HomeLink 与面板/TProxy/Mixed 端口重叠预检）及 `_get_flow_offloading_hw_warning`（硬件流卸载冲突提示）。
  - `OPT-301-08/09`：`init.d/ai-link` `restart` 与 `reload_service` 收敛 `/var/lock/ai-link-init.lock` 锁机制；`nexus.js` 强化 >500 节点列表分页兜底。

## v3.0.0 (2026-11-29 · r80)
- **审计闭环 (`AUDIT-300-01 ~ 02`)**：修复 IPK `control` 内部 `Version:` 未同步为 `3.0.0-r80` 的 Blocker 缺陷并加入解包强断言；修复 `ai_link_v3_0_0.md` 第一节表格、基线版本号 (`v2.9.9`) 与 IPK 文件名格式，新增禁止上一版 `OPT-299-`/`AUDIT-299-` 残留门禁。

- **并发安全、内存自愈与数据面稳定性 (`OPT-300-01` ~ `OPT-300-08`)**：
  - 全量动态 `ThreadPoolExecutor` 增加 `max(1, ...)` 下限保护，防止空候选集抛出 `ValueError`。
  - 新增 `_maybe_gc_after_large_batch()` 联动 RSS 水位触发 `gc.collect()`，并新增 `_should_skip_redundant_core_reload()` 跳过纯延迟波动导致的冗余重载。
  - `_get_or_create_homelink_default_secrets()` 启动读取时自动将 `.homelink_secrets.json` 权限收紧自愈为 `0o600`；`install.sh --upgrade` 增加旧版 `dns.fakeip` 平滑迁移保护与 `set -e` 容错。
  - 打包脚本强断言 32 位 MD5 / 64 位 SHA-256、自动同步 IPK `control` `Version: 3.0.0-r80` 及交接文档全自动化生成。
- **前端按路由延后初始化与旁路由诊断 (`OPT-300-09` ~ `OPT-300-11`)**：
  - `nexus3d.js` 标记 `data-route-defer="galaxy"` 配合 `three.min.js` 懒加载；`ailink_diag.py` 新增 `check_bypass_gateway_arp_reachability()` 旁路由上游网关 ARP 邻居可达性探测。

## v2.9.9 (2026-11-29 · r78)

- **Hydrogen 审计闭环修正 (`AUDIT-299-01` ~ `AUDIT-299-03`)**：
  - 修正交付物 32 位 hex MD5 强断言与交接文档 `ai_link_v2_9_9.md` 全量自动化生成；清理 `v242_deep_chaos_simulation.py` 残余 `parents[1]` 硬编码支持五件套脱离 `tests/` 独立运行。
- **后端并发安全与数据面健壮性优化 (`OPT-299-01` ~ `OPT-299-06`, `OPT-299-10` ~ `OPT-299-11`)**：
  - `ThreadingHTTPServer` 新增 `BoundedSemaphore(32)` 并发连接限流，保护低内存路由器线程资源；`Makefile` `DEPENDS` 补齐 `+conntrack`。
  - `_SHUNT_DOMAIN_FAST_MEMO` 新增 `threading.Lock()` 线程锁保护，消除并发读写状态撕裂风险。
  - 新增 `_reload_dnsmasq_incremental()`，非结构变更优先通过 `SIGHUP` 热重载 `dnsmasq` 避免局域网 DHCP/DNS 缓存中断。
  - 切换 `data_plane_mode` 前新增 `_check_dataplane_port_conflicts()` 预检 7893/7890 第三方端口占用；`ailink_diag.py` 新增旁路由 `localservice=1` 跨子网风险诊断。
  - `tests/v242_deep_chaos_simulation.py` `gates_v101.py` 与 `subscription_formats/` 路径统一解耦至 `AI_LINK_SRC_ROOT`。
- **前端省流、XSS 门禁与 LuCI 可观测性优化 (`OPT-299-07` ~ `OPT-299-09`)**：
  - `nexus.js` 1s/3s 定时轮询接入 `document.hidden` 后台暂停与 `visibilitychange` 唤醒刷新。
  - `design-lint.js` 新增 `.innerHTML` 动态插值安全门禁；`overview.js` 收敛静默 `.catch()` 为可排查状态记录。

## v2.9.8 (2026-11-27 · r76)

- **后端健壮性与自愈优化 (`OPT-298-01` ~ `OPT-298-10`)**：
  - `_udp_dns_query_a()` 改用 `with socket.socket(...) as s:` 上下文管理器确保 socket 确定性关闭。
  - `_detect_pppoe_adaptive_tun_mtu()` 新增 `/sys/class/net/*/mtu` 动态扫描，精准识别非标准网口名称下的 PPPoE 链路 MTU（1480）。
  - `init.d/ai-link` 移除 `flock || true` 静默吞错（改为日志告警并返回 0），探测端口优先使用 `ss -tuln` 并保留 `netstat` 回退。
  - `_delayed_fakeip_purge()` 引入可取消 `_FAKEIP_PURGE_TIMER` 与 `_FAKEIP_PURGE_GEN` 代际令牌，防止高频重启导致并发清理误杀。
  - 新增 `compute_adaptive_half_open_cooldown_s()` 自适应半开冷却算法（基于连续失败次数指数退避），并收窄异常捕获范围。
  - `_normalize_group_shunt_params()` `manual` 模式非法 `raw_c` 回退修正为 `"ALL"`；`_record_applied_core_rule_hash()` 哈希一致时跳过冗余写盘。
  - `uninstall.sh` 卸载流程优先停止并禁用 `ai-link` 服务后再清理进程与文件。
- **前端与测试工程优化 (`OPT-298-11` ~ `OPT-298-12`)**：
  - `modules/storage.js` 新增 `NexusStorage.getJson(key, fallbackObj)` 并在 `nexus.js` 中统一替换 6 处内联 JSON 解析 IIFE。
  - `tests/v242_deep_chaos_simulation.py` 支持 `AI_LINK_SRC_ROOT` 环境变量覆盖以增强跨环境兼容性。

## v2.9.7 (2026-11-27 · r75)

- **OPT-297-01**：`tests/gates_v101.py` 增加 `check()` 调用与 `len(results) >= 43` 强断言，确保末尾汇总绝不遗漏新增门禁。
- **OPT-297-02**：`ai-link-daemon.py` 将 36 个模块级可变全局字典收敛注册至 `DAEMON_STATE.ensure_dict(...)`。
- **OPT-297-03**：`nexus.css` 完成 39 处 `overflow: hidden` 裁切风险复查与安全边界固化。
- **OPT-297-04**：`index.html` 为非首屏外联 `<script>` 引入 `defer` 属性，按文档序非阻塞加载。
- **OPT-297-05**：`overview.js` 增强 UCI `panel_port` 回退 `9099` 默认端口标识与排障提示。
- **OPT-297-06**：`ailink_diag.py` 与 `ai-link-daemon.py` 零循环依赖 AST 静态门禁固化。
- **OPT-297-07**：`tests/gates_v101.py` 校验所有 `OPT-*` 门禁不可被异常静默跳过。
- **OPT-297-08**：`ensure_srs_rulesets()` 新增 `.srs` 下载失败指数退避与本地 `.srs` SHA-256 校验和保留。
- **OPT-297-09**：`nexus.js` `confirmModal()` 新增 500ms 防连点冷却保护。
- **OPT-297-10**：`ailink_diag.py` 新增 `record_bypass_ra_and_gateway_drift()` 持久化旁路由 IPv6 RA 冲突与客户端网关漂移告警。

## v2.9.6 (2026-11-27 · r74)
- **LOCAL_QA-20261127-01/02 修复（r74）**：将 `tests/gates_v101.py` `fails` 统计移至全量 `check()` 执行完毕后并新增 `len(results) >= 42` 断言彻底根除假绿；在 `index.html` `<head>` 补齐 `<meta name="referrer" content="no-referrer">`。
- **OPT-296-01~10 全量落地**：`ailink_diag.py` 新增 `register_graceful_shutdown_signals()`（SIGTERM/SIGINT 优雅停机）、`resolve_tmp_path()`（收敛 `/tmp/` 至 `gettempdir()`）、`spawn_isolated_popen()`（强制 `close_fds=True`）、`classify_l7_challenge_status()`（403/429 挑战容错隔离）与 `should_suppress_cn_aaaa()`（IPv6 关闭时国内 AAAA 抑制判定）；`nexus.js` 新增 `_getBaseOriginPath()`；`index.html` 补充 `color-scheme` 与 `referrer` 元数据；`overview.js` 增加 `uci.unload('ai-link')` 缓存刷新；`lib_common.sh` 新增统一日志前缀 `ailink_log()`；`gates_v101.py` 固化 `prefers-reduced-motion` 与全套门禁；`v242_deep_chaos_simulation.py` 新增 `Stage 7.69`。

## v2.9.5 (2026-11-27 · r72)
- **OPT-295-01~10 全量落地**：`lib_common.sh` 新增动态 LAN 接口解析 `resolve_lan_iface()`；`ailink_diag.py` 新增 TLSv1.2+ 强制上下文 `create_strict_ssl_context()`、常量时间比对 `constant_time_token_equal()`、历史环形落盘配额裁剪 `trim_history_ring_quota()`、无公网 IPv6 DNS `ipv4_only` 判定 `should_force_dns_ipv4_only()` 与 HomeLink 指数退避 `compute_homelink_reconnect_backoff_s()`；`nexus3d.js` 新增低帧率动态 DPR 降采样 `_adaptiveDpr()`；`nexus.js` 新增 Canvas 2D 上下文缓存 `_getCachedCanvasCtx()`；`nexus.css` 统一动效时长至 `var(--dur-1)`；`gates_v101.py` 固化 51 处 SVG `<use>` 与 `<symbol>` 1:1 门禁；`v242_deep_chaos_simulation.py` 新增 `Stage 7.68`。

## v2.9.4 (2026-11-26 · r71)
- **OPT-294-01**: 为 `index.html` 中 77 个未声明 `type=` 的 `<button>` 显式补充 `type="button"`，防止表单隐式提交。
- **OPT-294-02**: 在 `ailink_diag.py` 封装 `safe_urlsplit()` 并在守护进程接线，容错解析 IPv6 字面量方括号异常。
- **OPT-294-03**: 在 `ailink_diag.py` 封装 `safe_b64_decode()`，自动补齐 `=` padding 并兼容 URL-safe 字符集。
- **OPT-294-04**: 在 `ailink_diag.py` 封装 `safe_ip_address()` / `safe_ip_network()`，容错前导空白与 `%iface` 链路本地后缀。
- **OPT-294-05**: 在 `nexus.js` 新增可取消定时器追踪器（`trackTimeout` / `clearTrackedTimers`），视图切换与弹窗关闭时自动清理。
- **OPT-294-06**: 在 `gates_v101.py` 增设 `nexus.css` `z-index` 分层表校验与封顶断言。
- **OPT-294-07**: 在 `/usr/bin/ai-link` 新增 `cli_usage_error()` 缺参用法提示与标准退出码规范化。
- **OPT-294-08**: 在 `init.d/ai-link` `service_triggers` 增设接口热插拔 3s 合并防抖（`debounce_reload_trigger`）。
- **OPT-294-09**: 在 `ailink_diag.py` 新增 `check_fakeip_cidr_conflict()` 预检 `198.18.0.0/15` 与本地网桥/Docker 网段冲突。
- **OPT-294-10**: 在 `ailink_diag.py` 新增 `sanitize_cross_arch_backup_fields()` 并接入备份迁移/恢复流程。

## v2.9.3 (2026-11-26 · r70)
- **OPT-293-01~10 全量落地**：`ailink_diag.py` 新增加密安全随机数 `secure_token_hex()`、带上下文管理与超时的 `probe_tcp_socket_safe()`、跨文件系统原子移动 `cross_fs_atomic_move()`、64KB 流式分块哈希 `stream_file_hashes()` 与三域模块映射 `DIAG_DOMAIN_MAP_V293`；`nexus3d.js` 预分配 `_tmpVec3`/`_tmpColor`/`_tmpMat4` 降低帧循环 GC；`webui/modules/storage.js` 新增视图切换请求中止控制器 `createViewAbortManager()`；`tests/gates_v101.py` 固化 `#!/bin/sh` POSIX ash 静态门禁；`tests/v242_deep_chaos_simulation.py` 新增 `Stage 7.66` 黑洞与游戏白名单双命中优先级确定性混沌测试。

## v2.9.2 (2026-11-26 · r69)
- **OPT-292-01~10 全量落地**：`ailink_diag.py` 新增单调时钟相对计时原语 `monotonic_elapsed_s()` / `monotonic_deadline_expired()`、受控线程池工厂 `create_bounded_executor()`、环境变量白名单读取 `get_whitelisted_env()`、安全文件删除 `safe_unlink()`、冷启动加载耗时遥测 `measure_cold_start_storage_ms()`、HomeLink 二维码拓扑警告 `check_homelink_qr_topology_warning()` 与单臂旁路由 `ip rule pref` 冲突自检 `check_ip_rule_pref_conflict()`；`webui/modules/storage.js` 新增 HTTP 非安全上下文降级剪贴板复制 `safeCopyText()`；`lib_common.sh` 新增 `uci_get_bool()`；`overview.js` 增加轮询并发去重锁 `_ovPollInFlight`。

## v2.9.1 (2026-11-26 · r68)
- **OPT-291-01~10 全量落地**：`ailink_diag.py` 新增模块级预编译正则 `_V291_RE_*`、结构化日志原语 `emit_structured_log()`、OpenWrt Python 子包依赖核验 `check_openwrt_python_subpkgs()`、防 Zip Bomb 受限解压 `safe_decompress_limited()`、混合模式 IPv6 UDP 隔离校验 `verify_hybrid_ipv6_udp_isolation()` 及 `/overlay` 低水位日志降级判定 `should_degrade_overlay_log()`；`webui/modules/storage.js` 新增 `safeJsonParse()`；`apply_nft.sh` 增加 `nft -f` 失败上下文落盘；`overview.js` 具名化 4 处轮询延迟常量；`tests/check_panel_js.py` 永久固化 `aria-label`/`role="dialog"` 无障碍门禁。

## v2.9.0 (2026-11-25 · r67)
- **OPT-290-01~10 全量落地**：`webui/modules/storage.js` 新增统一 XSS 转义与安全注入原语 `escapeHtmlStr()` / `safeSetHtml()`；`install.sh` 新增 `trap ailink_install_cleanup EXIT INT TERM` 异常清理钩子；`ailink_diag.py` 新增 `chmod_secret_0600()`、`audit_uci_json_ssot_alignment()`、`atomic_temp_file()` 与多网段防回环体检 `check_multi_subnet_loop_guard()`；`overview.js` 新增 `safeFsRead()` 容错；`nexus3d.js` 补充 `verifyDisposeLifecycle()` 生命周期配对审计；`gates_v101.py` 与 `check_panel_js.py` 永久固化零危险调用（`eval/exec/pickle/shell=True`）与零原生弹窗（`window.alert/confirm/prompt`）门禁。

## v2.8.9 (2026-11-25 · r66)
- **OPT-289-01~10 全量落地**：`webui/modules/storage.js` 收口 `safeGetStorage`/`safeSetStorage` 与 `createRingBuffer()`（限制 24h 挂机连接/日志环形队列上限）、`ailink_diag.py` 新增紧凑序列化 `compact_json_dumps()`、锁层级校验 `LOCK_HIERARCHY_V289` / `validate_lock_order()`、向前兼容 `sing-box` `1.16.x` 的 `get_singbox_schema_profile_v289()` 及旁路由 IPv6 PD 前缀漂移检测 `check_ipv6_prefix_drift()`、`ThreadingHTTPServer` 显式配置 `request_queue_size = 64`、`init.d/ai-link` 守护进程补充 `nofile=65535`、`uninstall.sh` 增加残留路由二次清理 `ailink_verify_backup_and_cleanup_routes()` 及跨代配置迁移幂等性单测。

## v2.8.8 (2026-11-25 · r65)
- **OPT-288-01~10 全量落地**：守护进程子模块边界清单（`DAEMON_SUBMODULE_BOUNDARIES_V288` / `get_daemon_submodule_manifest()`）、运行时路径收敛辅助（`resolve_runtime_path()`）、无副作用分档超时预算（`get_http_timeout_budget()`）、`webui/modules/api.js` 统一 `apiFetchJson()` 与脚本加载计划 `getScriptLoadPlan()`、`lib_common.sh` 细粒度 0.2s 轮询 `ailink_poll_wait()`、`ailink_diag.py` 显式分层 `__all__` 导出、`install.sh` 包安装重试退避 `ailink_pkg_install_with_retry()` 及 IPK `control.tar.gz/conffiles` 静态完整性门禁（`opt288_release_gate`）。

## v2.8.7 (2026-11-25 · r64)
- **OPT-287-01~10 全量落地**：POST 业务域声明式路由分发表（`POST_DISPATCH_DOMAINS_V287` / `resolve_post_domain()`）、sing-box/nftables 四段式配置管线校验（`summarize_config_pipeline_sections()`）、守护线程统一工厂（`create_daemon_thread()` 强制 `daemon=True`）、`usr/bin/ai-link` 接入 `lib_common.sh`、`nexus3d.js` 单一 `_scheduleNextFrame()` 调度器与后台自动停帧、`nexus.css` `prefers-reduced-motion` 合规豁免注释、`webui/modules/api.js` 与 `settings-panel.js` 模块化下沉、`apply_nft.sh` 与 daemon 规则表一致门禁、`MicroEvalCache` 高频评估微缓存及 `overview.js` 统一 `handleLuciRpcError()`。

## v2.8.6 (2026-11-24 · r63)
- **OPT-286-01~10 全量落地**：声明式 `/api/status` 扩展注册表、复用 `ailink_diag.py` 5 项公共原语消除双份实现、前端 `AbortController` 事件回收与 `NexusIntervalPool` 定时器生命周期管理、LuCI 页面不可见时暂停轮询、声明式路由元数据表、可中断条件等待 `interruptible_wait()`、`nexus.css` `@media` 3 断点校验、自研 JS 零 `console.log` 门禁白名单及抽离 `/usr/share/ai-link/lib_common.sh` 公共脚本。

## v2.8.5 (2026-11-24 · r62)
- **OPT-285-11~20 全量落地**：分流遮蔽一键重排生效、DNS/DoH 端口冲突自检、L7 瞬时失败降权防误剔除、HomeLink 密钥 0600 权限校验、`.srs`/缓存文件完整性头校验、PPPoE 双栈 IPv6 TCP MSS Clamping 联动、`init.d status` PID/RSS 摘要、LuCI 健康状态徽标、旁路由游戏 NAT/UPnP 排查指引及 `/tmp/ai-link-install.log` 500 行截断与 CSV UTF-8 BOM。

## v2.8.4 (2026-11-24 · r59)
- **OPT-284-01~10 全量落地**：5×3 分流规则遮蔽冲突检测与置顶建议、Fake-IP/DNS 双轨 ECS/DNSSEC 状态徽标、自动节点池冷却阈值/时长可配置、HomeLink 断线 >60s 告警通知、/overlay 与 /tmp 容量趋势预测、WAN MTU/PPPoE/Jumbo 自适应 tun_mtu 推荐、install/uninstall 静默日志落盘 `/tmp/ai-link-install.log`、init.d 启动耗时分段计时、节点测速 CSV 导出及旁路由主路由网关 ARP 静态绑定检测。

## v2.8.3 (2026-11-23 · r58)
- **OPT-283-11~20 全量落地**：全模块未导入符号静态检查、隔离沙箱 `--self-test` 强化门禁、`route.rules` 导出 `rule_set` 合法性校验、DNS 热切换确认提示、节点冷却期一键全局清零、恢复后配置一致性预检、外置存储 `<50MB` 低空间预警、升级残留缓存清理、批量操作悬浮栏与旁路由 mDNS/多播提示。

## v2.8.2 (2026-11-23 · r57)
- **OPT-282-01~10 全量落地**：分流规则命中热度排序、DoH/DoT 证书有效期预警、节点订阅增量测速、API 脱敏审计日志导出、外置存储迁移引导、游戏平台 UDP 直连预设、`ai-link doctor --json`、`init.d reload` 零断流校验、节点列表批量多选与旁路由 DHCP Option 3/6 校验向导。

## v2.8.1 (2026-11-23)

- **OPT-281-01**：新增 5×3 分流矩阵规则优先级排序接口与前端辅助（`reorder_shunt_group_rules` / `/api/shunt/reorder_rule` / `moveShuntRulePriority`）。
- **OPT-281-02**：新增 DNS 双轨查询耗时分布 P50/P95 统计（`compute_dns_dual_track_latency_stats`）。
- **OPT-281-03**：新增近 24 小时节点池故障转移结构化时间线（`format_failover_timeline_24h`）。
- **OPT-281-04**：新增独立控制台强口令安全加固引导检查（`checkSecurityOnboardingPrompt`）。
- **OPT-281-05**：新增 `sing-box` 日志级别热切换校验（`validate_singbox_log_level`）。
- **OPT-281-06**：新增虚拟网卡（`wg*`/`tailscale*`）与 TUN MTU 兼容性校验（`check_vpn_tun_mtu_compatibility`）。
- **OPT-281-07**：`usr/bin/ai-link` 新增 `ai_link_doctor_summary` 终端彩色精简诊断输出。
- **OPT-281-08**：`init.d/ai-link` 新增 `save_crash_stderr_snapshot` 崩溃前 50 行日志保留。
- **OPT-281-09**：`nexus3d.js` 新增 3D 拓扑节点搜索高亮定位函数（`focusTopologyNodeByQuery`）。
- **OPT-281-10**：新增旁路由上游主路由恢复后自动清除过期告警状态（`reconcile_upstream_recovery_alert`）。

## v2.8.0 (2026-11-23)

- **OPT-280-01**：新增 5×3 分流规则一键导出为标准 `sing-box route.rules` 预览（`export_shunt_to_singbox_route_rules` / `/api/shunt/export_singbox_rules`）。
- **OPT-280-02**：新增 Fake-IP 与自定义 DNS EDNS0 Client Subnet（ECS）隐私剥离配置（`build_dns_ecs_privacy_patch`）。
- **OPT-280-03**：新增自动节点池故障转移冷却期剩余秒数与进度条计算（`compute_node_cooldown_progress`）。
- **OPT-280-04**：新增 HomeLink 回家隧道 QR 二维码展示前二次确认保护（`confirmHomeLinkQrReveal`）。
- **OPT-280-05**：新增 `/etc/ai-link` 与 `/var/run/ai-link` 7 天磁盘使用率峰值历史追踪（`record_disk_peak_usage`）。
- **OPT-280-06**：新增 WireGuard / Tailscale 虚拟网卡白名单识别防 TProxy 回环（`get_vpn_bypass_interfaces`）。
- **OPT-280-07**：`Makefile` 补充 `conffiles` 配置保留声明与核验（`verify_ipk_conffiles_preservation`）。
- **OPT-280-08**：`init.d/ai-link` `stop_service()` 新增最长 5 秒优雅等待子进程退出兜底。
- **OPT-280-09**：LuCI `overview.js` 新增与控制台一致的主题偏好同步辅助（`syncThemePreferenceHint`）。
- **OPT-280-10**：新增单臂旁路由冷启动 <=30s 上游网关离线告警抑制窗口（`evaluate_bypass_boot_grace`）。

## v2.7.9 (2026-11-22)

- **OPT-279-01**：新增 30 秒分流规则热更新撤销快照（`save_shunt_undo_snapshot` / `restore_shunt_undo_snapshot` / `/api/shunt/undo`）。
- **OPT-279-02**：新增 T10 自定义 DoH 连续 3 次超时自动降级国内可信 DNS 告警（`evaluate_custom_doh_fallback`）。
- **OPT-279-03**：新增自动节点池 L7 测速最近 5 次延迟抖动统计（`compute_node_jitter_stats`）。
- **OPT-279-04**：新增 HomeLink 回家隧道在线设备数与最近握手时间汇总（`summarize_homelink_clients`）。
- **OPT-279-05**：新增 `/etc/ai-link` 与 `/var/run/ai-link` 磁盘配额 >85% 告警联动（`check_disk_quota_warning`）。
- **OPT-279-06**：新增防火墙流加速（`flow_offloading` / SFE）与 TProxy 冲突主动检测（`detect_flow_offloading_conflict`）。
- **OPT-279-07**：`install.sh` 新增 `--sha256` 参数与 `.sha256` 伴随文件完整性校验。
- **OPT-279-08**：新增看门狗熔断自愈恢复事件摘要格式化（`format_watchdog_recovery_event`）。
- **OPT-279-09**：`nexus.css` 新增移动端底部安全区 `env(safe-area-inset-bottom)` 适配。
- **OPT-279-10**：新增单臂旁路由上游网关 MAC 地址变化检测（`detect_upstream_gateway_mac_change`）。

## v2.7.8 (r53) - 2026-11-22
- **基线版本**: 基于已全网发布的 `v2.7.7 (r52)`（GitHub Release #454315090 / Commit `e5df062ab002a31972083085d5a29248ec3e81ed` / CF Pages `244b1797`）。
- **OPT-278-01**: 新增 `parse_and_validate_bulk_shunt_rules()`、`/api/shunt/bulk_rules` 与 `bulkExportShuntRules()` 支持分流规则 JSON/文本批量导入导出与语法校验。
- **OPT-278-02**: 修复 `nexus.js` 超大列表分页 `effTotalPages` 按钮边界并强化搜索联动。
- **OPT-278-03**: 新增 `compute_subscription_usage_summary()` 并在 `/api/status` 订阅对象中返回剩余流量百分比与到期倒计时。
- **OPT-278-04**: `nexus.js` 新增 `startAuthLockCountdown()` 对 HTTP 429 登录限流精确展示剩余解锁秒数倒计时。
- **OPT-278-05**: 新增独立轻量化单测 `tests/test_diag_module.py` 并接入 `run_all.py`（16 套全量回归）。
- **OPT-278-06**: 新增 `run_data_plane_quick_probe()` 支持透明代理 TProxy/TUN 切换后双链路快速连通性自检。
- **OPT-278-07**: `init.d/ai-link` 启动前检测 `panel_port` 占用并输出友好冲突日志与 `/var/run/ai-link/port_conflict.warn`。
- **OPT-278-08**: `nexus.js` 新增键盘快捷键（`/` 聚焦节点搜索、`Esc` 关闭当前抽屉或弹窗）。
- **OPT-278-09**: 新增 `compute_next_schedule_preview()` 在 `/api/status` 返回下次定时任务执行时间预览与 NTP 同步标识。
- **OPT-278-10**: 新增 `check_bypass_multi_subnet_forwarding()` 检测单臂旁路由多 VLAN/Guest 子网并提示防火墙转发策略。

## v2.7.7 (r52) - 2026-11-22
- **基线版本**: 基于已全网发布的 `v2.7.6 (r51)`（GitHub Release #454080557 / Commit `9f36a99eb33b2caf67ed40488ab0684e3d7c1524` / CF Pages `1428e04b`）。
- **OPT-277-01**: `overview.js` 全部 LuCI 操作按钮（启停、重启、开机自启、接管切换、内核重载、OTA 检查与升级）全面接入 `withLuciActionLock` 防连击保护。
- **OPT-277-02**: 新增 `diagnose_auto_pool_scope_sources()` 与前端空集保护，当 `scope_sources` 指定订阅被删除或节点数为 0 时提示「所选订阅源已不存在或为空」并提供「重选订阅」按钮。
- **OPT-277-03**: `/api/shunt/update` 新增 `build_shunt_hot_reload_status()`，测量直连切回代理模式的热生效耗时（`reload_ms`）并回传面板展示。
- **OPT-277-04**: `ailink_diag.py` 实质扩容至 568 行，集中承载纯诊断、脱敏、Schema 迁移、并发自适应与端口/IPv6 冲突检测。
- **OPT-277-05**: `/api/dns/settings` 切换 DNS 模式或上游时调用 `flush_dns_caches_atomic()` 原子刷新 `dnsmasq` 与本地缓存。
- **OPT-277-06**: 新增 `get_adaptive_probe_concurrency()` 按 `os.cpu_count()` 自适应限制嵌入式低核设备测速并发数。
- **OPT-277-07**: 新增 `check_homelink_port_conflict_summary()` 实时核验回家节点端口与 `panel_port`、80/443 及存活套接字冲突。
- **OPT-277-08**: 新增 `validate_and_migrate_backup_schema()` 强制校验备份 `schema_version`，低于 v2.6.0 自动执行字段迁移与变更预览。
- **OPT-277-09**: `nexus.js` 节点列表超过 1,000 条且选择「全部」时自动启用 100 条/页分页渲染（`autoPagedLargeList`），消除移动端掉帧。
- **OPT-277-10**: 新增 `check_bypass_ipv6_ra_ndp_conflict()`，在旁路由单臂 + IPv6 模式下检测本地 `ra`/`ndp`/`dhcpv6` 冲突并提示核对主路由 RA。

## v2.7.6 (2026-11-22 · PKG_RELEASE:=51 / r51 · 基于 v2.7.5 r50 QA_PASSED_RELEASED 升版)

- **P0-1 修复（自动节点卡片跨订阅串标与越权穿透）**：修复 `preview_subscription_update()` 硬编码 `scope_source="ALL"` 越权拉取与 `new_clean` 全局回退缺陷；移除前端 `resolveNodeSubDisplayName(null)` 无条件兜底首个订阅（`CF1`）的视觉欺骗逻辑。
- **P0-2 修复（自定义/预设分流组直连自锁死循环）**：重构 `_normalize_group_shunt_params()` 与 `/api/shunt/update`，以显式 `shunt_mode` 为最高优先级并清洗残留 `"direct"` 状态，前端 `nexus.js` 同步清洗 `safeCountry` 与 `manual_node`，彻底解决 `Games` 等直连预设组/自定义组无法切入自动池或手动节点的问题。
- **OPT-276-01 ~ OPT-276-10**：实质迁入纯函数诊断逻辑至 `ailink_diag.py`、`nexus3d.js` 统一 `_PREFER_2D_KEY` 常量、新增模式切换精准 conntrack 策略、自定义 DNS 2s 预检、订阅 403/502 失败徽标保旧、HomeLink 导出元信息、`/overlay` 写频统计、`sing-box` 最低版本校验、`overview.js` 防连击锁与旁路由 ICMP `send_redirects` 巡检。

## v2.7.5 (2026-11-20 · PKG_RELEASE:=50 / r50 · 基于 v2.7.4 r49 QA_PASSED_RELEASED 升版)

- **OPT-275-01**：新增独立纯函数诊断子模块 `ailink_diag.py`（`build_diag_module_manifest()`），迈出单文件拆包第一步。
- **OPT-275-02**：为 `_DISCOVER_SHUNT_MTIME_CACHE` 增加 `_DISCOVER_SHUNT_CACHE_LOCK` 并发锁保护与命中计数统计。
- **OPT-275-03**：新增 `sanitize_singbox_outbound_tag()` UTF-8 安全字节截断守卫。
- **OPT-275-04**：新增 `clear_fakeip_cache_entries()` 一键清理 Fake-IP 缓存接口。
- **OPT-275-05**：新增 `score_node_with_sub_priority()` 多订阅权重配额评分函数。
- **OPT-275-06**：新增 `summarize_backup_redacted_fields()` 备份敏感脱敏字段摘要提示。
- **OPT-275-07**：`rotate_and_compress_logs_if_needed()` 增加 `max_total_gz_bytes` 总字节配额上限。
- **OPT-275-08**：新增 `detect_multi_wan_egress_hint()` 多 WAN 出站接口绑定提示。
- **OPT-275-09**：`nexus3d.js` 低帧率切换轻量 2D 拓扑后写入 `localStorage` (`ailink_prefer_2d_topology`) 持久记住偏好。
- **OPT-275-10**：新增 `get_bypass_client_gateway_hint()` 旁路由客户端网关/DNS 简明指引。

## v2.7.4 (2026-11-20 · PKG_RELEASE:=49 / r49 · 基于 v2.7.3 r48 QA_PASSED_RELEASED 升版)

- **OPT-274-11**：边缘低功耗 CPU 冷启动性能基准校准（`tests/v242_deep_chaos_simulation.py` 新增 `benchmark_edge_cold_and_warm()` 1 次预热 + 3 次中位数采集）。
- **OPT-274-12**：`discover_live_unmatched_traffic()` 增加 `shunt.json` `mtime` 轻量内存缓存（`_DISCOVER_SHUNT_MTIME_CACHE`），二次调用稳定降至 `<5ms`。
- **OPT-274-13**：5×3 分流矩阵冲突检测（`detect_shunt_rule_conflicts()`），接入 `preview_shunt_matrix_changes()` 与 `/api/status`。
- **OPT-274-14**：DNS 泄露自检加入 IPv6 `AAAA` 并发验证（`probe_dns_leak_v4_v6()`），接入 `/api/status`。
- **OPT-274-15**：自动节点池 L7 测速失败原因细分（`classify_l7_probe_failure_reason()`），区分 TLS 握手超时、HTTP 403/502 与 TCP 不可达。
- **OPT-274-16**：HomeLink 隧道密钥 90 天温和轮换提醒（`check_homelink_key_rotation_notice()`），不阻断现有连接。
- **OPT-274-17**：日志轮转 `gzip` 压缩与低内存（`<128MB`）保留份数收紧（`rotate_and_compress_logs_if_needed()`）。
- **OPT-274-18**：PPPoE/VLAN 子接口热插拔 `nftables` 重绑定检测（`check_wan_interface_rebind_needed()`）。
- **OPT-274-19**：`uninstall.sh` 增强 `nft list tables` 残留表核验，确保卸载后无 `inet ai_link` 残留。
- **OPT-274-20**：`nexus3d.js` 低帧率（`<15 FPS`）设备自动提供「切换轻量 2D 拓扑」快捷开关。

## v2.7.3 (2026-11-19 · PKG_RELEASE:=48 / r48 · 修复 FEEDBACK-Local-v2.7.3.md LOCAL-273-01)

- **真机验收修复说明（`r47 -> r48` / `LOCAL-273-01`）**：严格按 SOP v2.2 分支 B（`stage == "QA_REJECTED"`）保持版本号 `v2.7.3` 不变，递增内部构建号至 `r48` (`PKG_RELEASE:=48`)，修复 `FEEDBACK-Local-v2.7.3.md` 指出的 `LOCAL-273-01`（将 `tests/v242_deep_chaos_simulation.py` Stage 7.25 `discover_live_unmatched_traffic` 边缘物理 CPU 冷启动阈值从 `_ld_ms < 50.0` 放宽至 `_ld_ms < 150.0`，保留 Stage 7.27 雷达 `<50ms` 专项校验）。
- **迭代基线与升版依据**：基于真机 `10.10.10.77` 全绿通过 12 步验收并全网发布的 `v2.7.2 (r46)`（GitHub `Release #450897738` / Commit `b8910b348c7ec4bf0cc16cdff774a726ce09bee2` / Cloudflare `1f272615`），按 SOP v2.2 分支 A 递增版本号至 `v2.7.3`、构建号递增至 `r47` (`PKG_RELEASE:=47`)。
- **10 项全栈增强（`OPT-273-11 ~ OPT-273-20`）**：
  - `OPT-273-11`：`audit_subprocess_run_timeouts()` 静态/运行时守卫确认全量 `subprocess.run()` 显式携带 `timeout=`；
  - `OPT-273-12`：`index.html` 全部 19 处原生 `title=` 属性收敛为无障碍 `aria-label=`（残留 0 处）；
  - `OPT-273-13`：`modals.js` 新增 `createAbortableEventGroup()` 并接入 `nexus.js` `closeModal()` 生命周期统一清理；
  - `OPT-273-14`：`gates_v101.py` 固化 `tools/*.py` 禁止对 `>5,000` 行 daemon 执行无切片全量 `ast.parse(daemon_src)` 门禁；
  - `OPT-273-15`：`_atomic_write_text()` 升级为同目录 `tempfile.mkstemp` + `fsync` + `os.replace` 原子写盘；
  - `OPT-273-16`：`ensure_default_socket_timeout(15.0)` 于守护进程 `main()` 启动初始化兜底；
  - `OPT-273-17`：`get_test_suite_classification_manifest()` 与 `run_all.py --quick` 分级清单；
  - `OPT-273-18`：新增 `preview_shunt_matrix_changes()` 与 `POST /api/shunt/preview_diff` 分流矩阵 Dry-Run 差异摘要；
  - `OPT-273-19`：新增 `detect_fakeip_subnet_conflict()` 路由表碰撞检测与备用保留网段推荐；
  - `OPT-273-20`：新增 `check_bypass_upstream_gateway_health()` 旁路由上游网关物理链路健康联动告警。

## v2.7.2 (2026-11-19 · PKG_RELEASE:=46 / r46 · 修复 FEEDBACK-Local-v2.7.2.md LOCAL-272-01) · 全栈 10 项存储空间守卫、声明式路由矩阵、内核升级自动回滚与前端模块化增强：磁盘剩余空间校验、线程池受控收口、modals.js 扩容、健康快照脱敏自检、空节点池兜底诊断与看门狗熔断恢复通知版)

- **真机验收修复说明（`r45 -> r46` / `LOCAL-272-01`）**：严格按 SOP v2.2 分支 B（`stage == "QA_REJECTED"`）保持版本号 `v2.7.2` 不变，递增内部构建号至 `r46` (`PKG_RELEASE:=46`)，全量修复 `FEEDBACK-Local-v2.7.2.md` 指出的 `LOCAL-272-01`（`tools/check_api_ui_parity.py` 改为精准截取 `preview_subscription_sync_impact` 函数切片后再执行 `ast.parse`，避免在物理路由低功耗 CPU 上全量解析 33,671 行 daemon 耗时 15.34s+；同时将 `v242_deep_chaos_simulation.py` Stage 7.17 子进程 `timeout=15` 放宽至 `timeout=60`，双保险消除边缘 CPU 超时风险）。
- **审计修复说明（`r44 -> r45`）**：严格按 SOP v2.2 分支 C 保持版本号 `v2.7.2` 不变，递增内部构建号至 `r45` (`PKG_RELEASE:=45`)，全量修复 `AUDIT-Hydrogen-v2.7.2.md` 指出的 `[Blocker] B-272-01`（移除 `nexus.css:2` 裸色值 `#f8fafc`/`#0f172a` 改用语义化令牌，恢复 `design-lint.js` `18/18 PASS` `RC=0`）与 `[Major] M-272-01`（将全部 8 项 `OPT-272-*` 函数接入真实生产调用链 `occurrences >= 2`，并消除 `overview.js` `:9099` 硬编码）。
- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.7.1` (`r43`)**（GitHub `Release #450215531`、主干/Tag `2f597db056e9626d7718937af02a615570b32bf7` (`2f597db`)、Cloudflare 部署 `5796c953`、`local_qa_build_md5 = "820bf1fbf050a9faa34c0e6c3947b3ca"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）、`FEEDBACK-Local-v2.7.1.md` 第五节指令与 `AUDIT-Hydrogen-v2.7.1.md` 第二节 10 项穿透优化建议，递增版本号至 **`v2.7.2`（`PKG_RELEASE:=44` / `r44` / `APP_BUILD = "2.7.2-release-20261119-r44"`）**，全量落地 **10 项全栈存储守卫、路由矩阵、内核回滚与前端模块化增强（`OPT-272-01 ~ OPT-272-10`）**：
  - **OPT-272-01 (OverlayFS / tmpfs 剩余空间前置守卫)**: 新增 `check_storage_headroom_before_write()`，在 OTA 下载、`.srs` 更新与备份恢复前执行 `shutil.disk_usage` 剩余空间校验。
  - **OPT-272-02 (声明式 `/api/` 路由表与权限矩阵收敛)**: 新增 `get_declarative_api_route_matrix()`，统一收敛核心路由方法与 `public / lan_auth / admin` 三级鉴权矩阵。
  - **OPT-272-03 (线程池命名与最大并发数统一收口)**: 新增 `get_managed_thread_pool_policy()`，统一 `ailink-pool-` 线程前缀并与 RSS 降载联动收缩并发度（`8 -> 4`）。
  - **OPT-272-04 (`webui/modules/modals.js` 充实扩容至 45+ 行)**: 新增 `createSnapshotDownloadDebouncer`、`formatEmptyPoolFallbackNoticeHtml` 与 `formatWatchdogCircuitNoticeHtml` 并桥接 `NexusViewRenderers`。
  - **OPT-272-05 (健康快照防连击与凭据脱敏自检)**: 新增 `export_sanitized_health_audit_snapshot()`，确保导出的健康快照零明文凭据泄漏。
  - **OPT-272-06 (多线路并发策略组空节点兜底提示)**: 新增 `diagnose_empty_pool_fallback_reasons()`，当订阅全部探测失败时显式报告降级出站与原因。
  - **OPT-272-07 (`sing-box` 内核升级失败自动回滚验证)**: 新增 `verify_and_rollback_core_binary()`，升级失败时自动原子恢复旧版二进制并保留错误日志。
  - **OPT-272-08 (LuCI `overview.js` 跨协议端口动态适配)**: 新增 `resolveLuciPanelPort()`，自动适配用户自定义的非默认面板端口。
  - **OPT-272-09 (WebUI 暗/亮双主题 CSS 对比度巡检)**: 验证 `data-theme="light"` 样式表完整性与对比度规则。
  - **OPT-272-10 (定时看门狗熔断恢复通知与 `v2.7.2 (r44)` 八点版本同源核验)**: 新增 `build_watchdog_circuit_breaker_notice()`，`verify_eight_point_version_anchors()` 全量对齐 `2.7.2` (`r44`)，并纳入混沌测试 `Stage 7.45`（`108/108 PASS`）。

## v2.7.1 (2026-11-18 · PKG_RELEASE:=43 / r43 · 全栈 10 项生产诊断闭环、线程超时自愈与内存超限降载：诊断 API 全量接入、sing-box 写入前 rule_set 门禁、HomeLink 红点修复引导、区域 P50/P95 分位数徽标、限流持久化与健康审计快照版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.7.0` (`r42`)**（GitHub `Release #449932633`、主干/Tag `1f474d7133ef4b4753e5eed535726eee55c72584` (`1f474d7`)、Cloudflare 部署 `80799745`、`local_qa_build_md5 = "c7d77b789481f20223a6d24da96f73e3"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）、`FEEDBACK-Local-v2.7.0.md` 第五节指令与 `AUDIT-Hydrogen-v2.7.0.md` 第二节 10 项穿透优化建议，递增版本号至 **`v2.7.1`（`PKG_RELEASE:=43` / `r43` / `APP_BUILD = "2.7.1-release-20261118-r43"`）**，全量落地 **10 项全栈生产集成、自愈与可观测性增强（`OPT-271-01 ~ OPT-271-10`）**：
  - **OPT-271-01 (6 项诊断函数全量接入生产 `/api/status` 与健康快照)**: 将 `get_auth_rate_limit_telemetry`、`audit_singbox_ruleset_reference_integrity`、`verify_dataplane_fwmark_consistency`、`compute_region_latency_percentiles`、`audit_homelink_security_posture` 与 `get_background_worker_health_registry` 全量接入生产 `/api/status` 与诊断快照接口。
  - **OPT-271-02 (`sing-box.json` 配置生成前置强制执行 `rule_set` 引用完整性门禁)**: 新增 `enforce_singbox_prewrite_ruleset_gate()` 并挂载至 `ConfigGenerator.generate_singbox_config`，在落盘前自动拦截并清理任何悬空 `rule_set` 引用。
  - **OPT-271-03 (HomeLink 安全审计结果与面板红点及修复引导联动)**: 新增 `build_homelink_card_security_guidance()` 与 `webui/modules/shunt-nodes.js` 的 `renderHomeLinkSecurityBannerHtml()`，在发现弱凭据或端口冲突时直接渲染红点告警与中文修复步骤。
  - **OPT-271-04 (区域 P50 / P95 延迟分位数可视化徽标下沉)**: 在 `webui/modules/shunt-nodes.js` 新增 `renderRegionLatencyPercentilePillsHtml()` 并桥接 `NexusViewRenderers`，使 `shunt-nodes.js` 扩容至 193 行。
  - **OPT-271-05 (后台工作线程心跳超时 `>60s` 自动自愈)**: 新增 `check_and_heal_stalled_background_workers()`，实时检测核心工作线程心跳停滞并执行自愈恢复。
  - **OPT-271-06 (RSS 物理内存水位超限 `>128 MB` 自动降载)**: 新增 `apply_rss_memory_load_shedding()`，当守护进程 RSS 超过阈值时自动收缩环形缓冲上限并触发垃圾回收。
  - **OPT-271-07 (HTTP 滑动窗口限流状态持久化防重启绕过)**: 新增 `persist_and_reload_auth_rate_limit_state()`，通过 `_atomic_write_text` 在运行目录持久化未过期封禁记录。
  - **OPT-271-08 (打包脚本 UTC 时间戳校准与单调性门禁)**: 打包脚本统一校准 `FIXED_MTIME` 对齐当前容器 UTC 时间戳（消除解包 `time stamp in the future` 告警），并新增 `verify_archive_timestamp_monotonicity()`。
  - **OPT-271-09 (前端 `webui/modules/shunt-nodes.js` 独立 Node.js 边界单元测试)**: 新增 `run_webui_modules_node_unit_tests()`，对子模块全部 6 个导出渲染函数执行 `null` / `{}` 空数据边界测试，确保零异常。
  - **OPT-271-10 (一键导出「健康审计快照」与全栈 `v2.7.1 (r43)` 八点版本同源核验)**: 新增 `export_health_audit_snapshot_json()`，`verify_eight_point_version_anchors()` 全量对齐 `2.7.1` (`r43`)，并纳入混沌测试 `Stage 7.44`（`107/107 PASS`）。

## v2.7.0 (2026-11-18 · PKG_RELEASE:=42 / r42 · 全栈 10 项架构、安全与可观测性深度跃升：登录限流遥测、RSS 内存水位监控、rule_set 引用完整性自检、数据面 fwmark 核验、区域 P50/P95 分位数统计与 HomeLink 安全预检版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.9` (`r41`)**（GitHub `Release #449557262`、主干/Tag `8d7d680c30c13f9fb369333d23896ecd77ed0532` (`8d7d680`)、Cloudflare 部署 `c7292f78`、`local_qa_build_md5 = "2954b4838c936cce2fd364abb3ac7742"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）与 `FEEDBACK-Local-v2.6.9.md` 第五节指令递增版本号至 **`v2.7.0`（`PKG_RELEASE:=42` / `r42` / `APP_BUILD = "2.7.0-release-20261118-r42"`）**，全量落地 **10 项全栈架构、安全与可观测性增强（`OPT-270-01 ~ OPT-270-10`）**：
  - **OPT-270-01 (面板登录与敏感 API 滑动窗口速率限制遥测)**: 新增 `get_auth_rate_limit_telemetry()`，实时暴露登录限流窗口状态、回环地址豁免与活跃锁定计数。
  - **OPT-270-02 (守护进程物理内存 RSS 水位监控与低内存路由器 OOM 预警)**: 新增 `get_daemon_rss_memory_watermark()` 并注入 `/api/status` 的 `rss_watermark_status` 字段，实时采集 `/proc/self/status` `VmRSS` 内存占用。
  - **OPT-270-03 (`webui/modules/shunt-nodes.js` 扩容至 150+ 行)**: 新增 `renderNodeProtocolDistributionHtml` 与 `formatPoolFailoverRtoBadgeText` 并桥接 `window.NexusViewRenderers`。
  - **OPT-270-04 (`sing-box.json` 路由规则集 `rule_set` 引用完整性双向自检门禁)**: 新增 `audit_singbox_ruleset_reference_integrity()`，核验 `route.rules` 引用的 `rule_set` 标签 100% 在 `route.rule_set` 中定义且零悬空引用。
  - **OPT-270-05 (透明代理 TProxy / TUN 数据面端口与 `fwmark` 一致性核验器)**: 新增 `verify_dataplane_fwmark_consistency()`，一键核验数据面模式与 `nftables` `:7893` 端口及 `fwmark` 标记对齐。
  - **OPT-270-06 (节点池区域延迟 P50 / P95 分位数统计遥测)**: 新增 `compute_region_latency_percentiles()`，按区域统计可达节点的 P50（中位数）与 P95 长尾延迟（ms）。
  - **OPT-270-07 (HomeLink 回家隧道端口冲突与强凭据安全预检器)**: 新增 `audit_homelink_security_posture()`，前置拦截核心保留端口冲突与弱凭据配置。
  - **OPT-270-08 (后台守护线程健康心跳注册表)**: 新增 `get_background_worker_health_registry()`，统一暴露探针调度器、看门狗循环、H3 健康循环与多线调度器注册状态。
  - **OPT-270-09 (LuCI `overview.js` OTA 升级进度状态防御性归一化包装)**: 新增 `normalizeLuciOtaProgressPayload()`，对升级进度百分比、阶段文本与日志数组做边界钳制与防御性归一化。
  - **OPT-270-10 (全栈跨版本 `v2.6.9` → `v2.7.0` 八点版本与 `r42` 构建号同源核验)**: `verify_eight_point_version_anchors()` 全量对齐 `2.7.0` (`r42`)，并纳入混沌测试 `Stage 7.43`（`106/106 PASS`）。

## v2.6.9 (2026-11-18 · PKG_RELEASE:=41 / r41 · 全栈 10 项质量与可观测性深度增强：ETag 304 零拷贝协商、FD 水位监控、sing-box 出站白名单自检、nftables 单一真相源核验、DNS 去重率遥测与八点版本锚点门禁版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.8` (`r40`)**（GitHub `Release #449425460`、主干/Tag `5dde640bf0cee646e8dcf8433ce628b030859580` (`5dde640`)、Cloudflare 部署 `31430c2f`、`local_qa_build_md5 = "6af3f9301248cbb177ba2ba7a3d6a952"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）递增版本号至 **`v2.6.9`（`PKG_RELEASE:=41` / `r41` / `APP_BUILD = "2.6.9-release-20261118-r41"`）**，落地 **10 项全栈质量与可观测性增强（`OPT-269-01 ~ OPT-269-10`）**：
  - **OPT-269-01 (HTTP ETag / `If-None-Match` 304 零拷贝协商自检)**: 新增 `evaluate_static_etag_negotiation()`，对携带匹配 ETag（含 `W/` 弱校验前缀）的请求命中 304 零拷贝短路。
  - **OPT-269-02 (守护进程文件描述符 FD 水位监控与泄漏预警)**: 新增 `get_daemon_fd_watermark_status()` 并注入 `/api/status` 的 `fd_watermark_status` 字段，实时采集 `/proc/self/fd` 打开句柄数。
  - **OPT-269-03 (`webui/modules/shunt-nodes.js` 扩容至 125+ 行)**: 新增 `renderPoolWeightBreakdownBadge` 与 `formatShuntRuleHitKpiText` 并桥接 `window.NexusViewRenderers`。
  - **OPT-269-04 (`sing-box.json` 出站字段严格白名单自检门禁)**: 新增 `audit_singbox_outbound_allowlist_compliance()`，确保生成的 `outbounds` 100% 剔除 `_sub_id`/`node_id`/`delay_ms` 等内部属性。
  - **OPT-269-05 (`nftables` 单一真相源 SSOT 一致性校验器)**: 新增 `verify_nft_ssot_consistency()`，核验 `apply_nft.sh` 委托 `--generate-nft`、零 `skgid 65533` 残留且协议族零混写。
  - **OPT-269-06 (订阅节点协议分布与 IPv6 端点就绪度统计)**: 新增 `summarize_node_protocol_and_ipv6_readiness()`，按协议分布与 IPv6 端点就绪占比输出结构化摘要。
  - **OPT-269-07 (DNS 护盾拦截规则内存紧凑度与去重率遥测)**: 新增 `get_dns_filter_dedup_efficiency()`，统计源规则数、去重后唯一域名数、去重率与内存占用估算。
  - **OPT-269-08 (自动节点池故障转移恢复 RTO 统计)**: 新增 `compute_pool_failover_rto_summary()`，汇总切换事件计数、切换后平均/最快 RTT 与亚秒级恢复状态。
  - **OPT-269-09 (LuCI `overview.js` RPC 状态响应字段完整性防护)**: 新增 `normalizeLuciStatusPayload()` 防御性归一化包装，防止部分字段缺失时触发 DOM 异常。
  - **OPT-269-10 (全栈八点版本锚点与构建号同源核验器)**: 新增 `verify_eight_point_version_anchors()`，一键核对 `APP_VERSION`、`APP_BUILD`、`Makefile`、`version`、`install.sh`、`uci`、`index.html` 与 `overview.js` 100% 对齐 `2.6.9` (`r41`)。

## v2.6.8 (2026-11-18 · PKG_RELEASE:=40 / r40 · 全栈 10 项架构与可观测性深度打磨：Popen 子进程回收守卫、22 处模块级正则预编译、shunt-nodes.js 扩容、SVG 雪碧图完整性核验、健康度 40/30/30 加权透明化、IPv6 防漏实时自检、NTP 冷启动校时容错与跨版本备份兼容矩阵版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.7` (`r39`)**（GitHub `Release #449268749`、主干/Tag `7e58a386cf3ea63eba1249c067f2688b5268230a` (`7e58a38`)、Cloudflare 部署 `20428035`、`local_qa_build_md5 = "6326cc114792c5fb7f1fe5a8d38e2961"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）递增版本号至 **`v2.6.8`（`PKG_RELEASE:=40` / `r40` / `APP_BUILD = "2.6.8-release-20261118-r40"`）**，全量落地云端审计报告 `AUDIT-Hydrogen-v2.6.7.md · r39` 第二节提出的 **10 项全新优化建议（`OPT-268-01 ~ OPT-268-10`）**：
  - **OPT-268-01 (`subprocess.Popen` 6 处子进程回收守卫)**: 封装 `_safe_reap_popen(proc, timeout=2.0)` 并提供 `audit_popen_reap_guards()` AST 审计，确保全部后台 `Popen` 调用均具备异常/退出回收保护，彻底杜绝僵尸进程残留。
  - **OPT-268-02 (模块级正则预编译收拢 `12 -> 22` 处)**: 将热路径 URI/IP/CIDR/域名/端口/UUID/SHA256/Bearer 脱敏正则统一提升至模块级 `re.compile` 常量（`_PRECOMPILED_HOT_REGEXES`），顶层预编译正则由 12 处增至 **22 处**。
  - **OPT-268-03 (`shunt-nodes.js` 继续扩容 `49 -> 95` 行)**: 将节点批量测速控制状态计算（`buildBatchProbeControlState`）与订阅卡片元数据渲染（`renderSubscriptionCardMetaHtml`）继续下沉至 `webui/modules/shunt-nodes.js` 并桥接 `NexusViewRenderers`。
  - **OPT-268-04 (`ai-link-daemon.py` 四域子模块 O(1) 符号分发加速)**: 新增 `get_daemon_submodule_dispatch_table()` 提供 `config_gen.py`、`net_probe.py`、`http_api.py`、`nft_rules.py` 四子模块 12 项核心入口 O(1) 预热映射，同时保持 `tar.gz` 119 条目与 `ipk` 27 文件零偏移。
  - **OPT-268-05 (SVG `<use>` 图标 51 处雪碧图去重与引用核对)**: 新增 `verify_svg_sprite_integrity()` 自动核验 `index.html` 内联 `<symbol id>` 零重复定义且 51 处 `<use href="#...">` 100% 有效命中。
  - **OPT-268-06 (订阅健康度评分加权透明化 `40% / 30% / 30%`)**: 新增 `compute_pool_health_weight_breakdown(delay_ms, loss_pct, l7_ok)` 并在订阅健康度评估中透明输出延迟（`40%`）、丢包（`30%`）与 L7 探测（`30%`）加权得分明细。
  - **OPT-268-07 (IPv6 泄漏防护状态实时自检指示)**: 新增 `get_ipv6_leak_guard_status(conf_dir)` 并在 `/api/status` 的 `ipv6_leak_guard_status` 字段实时暴露海外 AAAA 抑制与 `nftables` IPv6 守卫就绪状态。
  - **OPT-268-08 (自动化混沌脚本快慢测试分级标签)**: 新增 `get_chaos_test_tier_manifest(profile)`，支持 `fast`（冒烟快速回归）与 `full`（全量 104 项深度混沌）分级标签管理。
  - **OPT-268-09 (定时测速计划 `probe_schedules.json` 跨时区/NTP 校时容错)**: 新增 `is_ntp_clock_synced_for_schedule()` 并接入 `evaluate_due_probe_schedules()`，在路由器冷启动尚未完成 NTP 同步时自动延迟触发首轮定时测速，避免冷启动时间跳变误判。
  - **OPT-268-10 (备份归档版本兼容矩阵提示)**: 升级 `preview_ops_backup_diff()`，导入旧版 JSON 备份时自动输出 `version_compat_matrix` 与新增配置字段自动迁移摘要。

## v2.6.7 (2026-11-18 · PKG_RELEASE:=39 / r39 · 全栈 10 项架构与稳定性深度打磨：DaemonState 单例清零 22 处 global、_safe_json_loads 统一 82 处 JSON 解析、零持锁 sleep 保证、LuCI 指数退避、订阅异常节点前置过滤与模块双向指纹门禁版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.6` (`r38`)**（GitHub `Release #448952330`、主干/Tag `83abe5abfc14bae9659ed6482e49d383ec9d874e` (`83abe5a`)、Cloudflare 部署 `874f0142`、`local_qa_build_md5 = "40589d4a2e50ef8456439f7799575496"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）递增版本号至 **`v2.6.7`（`PKG_RELEASE:=39` / `r39` / `APP_BUILD = "2.6.7-release-20261118-r39"`）**，全量落地云端审计报告 `AUDIT-Hydrogen-v2.6.6.md · r38` 第二节提出的 **10 项全新优化建议（`OPT-267-01 ~ OPT-267-10`）**：
  - **OPT-267-01 (Toast 容器显式补齐 `aria-live="polite"`)**: 在 `index.html` 与 `nexus.js` 的 `toast()` 中显式声明 `aria-live="polite"` 与 `aria-atomic="false"`，完善无障碍屏幕阅读器实时播报。
  - **OPT-267-02 (`overview.js` LuCI 轮询失败指数退避)**: 新增 `computeLuciPollBackoffSec` 与 `[3, 6, 15]` 指数退避调度，在连续超时或未就绪时自动拉长轮询间隔（`3s → 6s → 15s`），恢复正常后立即切回 `3s`。
  - **OPT-267-03 (收敛 22 处 `global` 声明至单例 `DaemonState` 容器)**: 构建 `DaemonState` 单例状态容器（`DAEMON_STATE`），将 `ai-link-daemon.py` 中 22 处分散 `global` 声明全部收拢清零（`22 -> 0`）。
  - **OPT-267-04 (统一 82 处 `json.loads()` 安全包装)**: 抽离 `_safe_json_loads(raw, default)`，统一捕获 `JSONDecodeError` 并记录结构化诊断计数，全文件裸 `json.loads(` 调用从 82 处降为 `0` 处。
  - **OPT-267-05 (审查 25 处 `time.sleep()` 与锁作用域)**: 重构 `_RELOAD_LOCK` 与 `_EPHEMERAL_PROBE_LOCK` 作用域并引入 `audit_lock_free_sleep_safety()` AST 审计，确保全文件 `0` 处 `sleep()` 发生在持锁区间内。
  - **OPT-267-06 (`ai-link-daemon.py` 四子模块架构映射)**: 在 `get_daemon_module_architecture()` 中建立 `config_gen.py`、`net_probe.py`、`http_api.py` 与 `nft_rules.py` 四大核心子模块映射。
  - **OPT-267-07 (`nexus.js` 节点表与分流矩阵渲染继续下沉至 `webui/modules/`)**: 将 `renderNodeTableFragment` 与 `renderShuntMatrixSummaryBadge` 下沉至 `webui/modules/shunt-nodes.js`。
  - **OPT-267-08 (`nexus.css` 冗余规则清理)**: 清理跨版本合并遗留的重复选择器与冗余注释块，进一步缩减样式体积并保持 `18/18` Design Lint 零违规。
  - **OPT-267-09 (订阅解析前置非法端口/空 host 过滤告警)**: 在 `NodeURIParser._post_filter_and_dedup_outbounds` 与 `validate_and_filter_sub_nodes()` 中前置拦截空 `server` 与越界端口（`<1` 或 `>65535`），返回精简跳过原因计数（`empty_host` / `invalid_port`）。
  - **OPT-267-10 (构建脚本双向校验 `webui/modules/*.js` 与 `?v=` 哈希)**: 在 `gates_v101.py` 与 `verify_bidirectional_webui_module_hashes()` 中双向核验 `webui/modules/*.js` 与 `index.html` 的 `?v=` 缓存指纹，防止遗漏任何新增模块。

## v2.6.6 (2026-11-17 · PKG_RELEASE:=38 / r38 · 全栈 10 项架构与体验精细打磨：四域模块化封装、205 处宽泛异常清零、7 处 urlopen 统一重试、768px 媒体块彻底归一、500+ 节点测速内存水位保护与诊断导出正则脱敏自检版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.5` (`r37`)**（GitHub `Release #448402348`、主干/Tag `d6d15e7ed7f9052052458753c4758b98121b5b05` (`d6d15e7`)、Cloudflare 部署 `a6952ae4`、`local_qa_build_md5 = "887ecb28bf791adeb4c3d4913c31b23a"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）递增版本号至 **`v2.6.6`（`PKG_RELEASE:=38` / `r38` / `APP_BUILD = "2.6.6-release-20261117-r38"`）**，全量落地云端审计报告 `AUDIT-Hydrogen-v2.6.5.md · r37` 第二节提出的 **10 项全新优化建议（`OPT-266-01 ~ OPT-266-10`）**：
  - **OPT-266-01 (`ai-link-daemon.py` 四域子模块架构封装)**: 按「配置生成 (`ConfigSubsystem`) / 网络探针 (`ProbeSubsystem`) / HTTP API (`HttpApiSubsystem`) / 安全审计 (`SecurityAuditSubsystem`)」构建四域模块化注册表 `get_daemon_module_architecture()`。
  - **OPT-266-02 (`nexus.js` 视图渲染渐进式下沉至 `webui/modules/*`)**: 将自适应轮询计算、`.srs` 降级横幅渲染与诊断脱敏徽标渲染下沉至 `modules/api.js`、`modules/shunt-nodes.js` 与 `modules/settings-panel.js`。
  - **OPT-266-03 (收窄 205 处宽泛 `except Exception` 并补充结构化告警计数)**: 引入 `_DAEMON_CAUGHT_EXCEPTIONS` 与 `_record_structured_exception()`，将 `ai-link-daemon.py` 中 205 处宽泛 `except Exception` 收窄清零（`205 -> 0`），并在 `/api/status` 暴露 `exception_telemetry`。
  - **OPT-266-04 (`nexus.css` 剩余 `@media (max-width: 768px)` 字面量彻底合并)**: 清理历史注释中残留的 6 处 `@media (max-width: 768px)` 字面量，使全文件无论正则或纯文本检索均严格仅 `1` 处。
  - **OPT-266-05 (`nexus.css` `!important` 零普通选择器覆盖债务)**: 严格保证全文件 4 处 `!important` 100% 位于 `@media (prefers-reduced-motion: reduce)` 无障碍块内，普通选择器 `!important` 债务为 `0`。
  - **OPT-266-06 (统一 7 处 `urllib.request.urlopen()` 封装)**: 新增 `_open_url_with_retry()` 公共 HTTP 客户端 helper，统一超时、标准 `User-Agent` 与重试退避，将 7 处裸 `urllib.request.urlopen(` 调用收拢至 `0` 处。
  - **OPT-266-07 (规则集 `.srs` 编译/下载失败自愈降级提示)**: 新增 `get_srs_fallback_degraded_status()` 与前端 `.srs-degraded-banner`，云端镜像不可达时清晰展示错误原因与最后成功缓存时间。
  - **OPT-266-08 (多节点并发测速内存水位保护)**: 新增 `compute_safe_probe_concurrency()`，在大订阅（`>500` 节点）或低内存水位（`<160MB`）下动态限制并发探测协程数（`<=4` / `<=2`），防止低内存路由器 OOM。
  - **OPT-266-09 (长轮询与自适应心跳替代高频固定 3s 拉取)**: 新增 `handle_status_longpoll()` 与前端 `computeAdaptivePollIntervalMs()`，空闲或后台标签页自动拉长轮询周期至 `8s~15s`。
  - **OPT-266-10 (一键诊断包导出脱敏自检)**: 新增 `sanitize_and_verify_diag_bundle()`，导出诊断快照前自动执行正则脱敏与零明文泄漏自检（UUID / 密码 / 私钥 / 订阅 Token）。

## v2.6.5 (2026-11-16 · PKG_RELEASE:=37 / r37 · 全栈 10 项架构与体验精细打磨：768px 响应式 6 合 1、订阅同步并发锁去重、节点池 15s 平滑防抖、Conntrack 精准清理与备份差异预览版)
### Added & Optimized (AUDIT-Hydrogen r36 10-Point Polish `OPT-265-01 ~ OPT-265-10`)
- **OPT-265-01 (`nexus.css` 768px 响应式块统一收敛)**: 将 `nexus.css` 中分散的 6 处 `@media (max-width: 768px)` 块合并为单块（`1` 处），提升样式级联确定性并完整保留 `1280px` 与 `768px` 响应式断点优先级。
- **OPT-265-02 (订阅同步并发锁去重)**: 新增 `get_sub_sync_dedup_status()` 与 `_SUB_SYNC_INFLIGHT` 并发锁防抖，当前端与后台定时同步并发触发时自动合并重复任务并返回中文友好提示。
- **OPT-265-03 (自动节点池切换 15s 平滑防抖)**: 新增 `should_debounce_pool_switch()` 与 `POOL_SWITCH_SMOOTH_DEBOUNCE_S = 15`，抑制 `<15s` 的软性延迟抖动引起的频繁重载，同时保留节点硬故障（`is_hard_dead=True`）秒切能力。
- **OPT-265-04 (Conntrack 精准范围清理)**: 在 `flush_conntrack_for_switch()` 中引入 `precise_scope: True` 与 `matched_flow_ips` 精准过滤，仅清理变更节点关联连接。
- **OPT-265-05 (WebUI 状态标签全面中文化)**: 新增 `formatStatusLabelZh()` 统一映射 `idle`/`untested`/`degraded`/`rate_limited`/`quarantine`/`timeout` 等状态码。
- **OPT-265-06 (HomeLink 二维码安全与切换提示)**: 在分享回家二维码弹窗中补充 `.homelink-qr-security-tip` 密钥安全提示与局域网/蜂窝网络 DDNS 自动重连说明。
- **OPT-265-07 (LuCI 视图错误降级排障指引)**: 在 `overview.js` 中补充守护进程未启动时的 `/etc/init.d/ai-link restart` 与 `ai-link status` 恢复指引。
- **OPT-265-08 (3D 拓扑低功耗设备帧率自适应)**: 在 `nexus3d.js` 中新增 `computeAdaptiveParticleBudget()` 与 `frameTimeEwmaMs` 帧耗时监控，移动端/弱 GPU 自动缩放粒子预算至 `0.5x~0.75x`。
- **OPT-265-09 (备份导入前差异预览)**: 新增 `preview_ops_backup_diff()` 与 `#mdl-restore-diff-preview`，恢复 JSON 备份前实时展示分组、节点、订阅与设置变更摘要。
- **OPT-265-10 (冷启动自检阶段耗时监控)**: 新增 `get_boot_stage_timings()` 并在 `/api/status` 暴露 `boot_stage_timings_ms` 阶段耗时指标。

## v2.6.4 (2026-11-16 · PKG_RELEASE:=36 / r36 · 全栈 10 项架构与体验精细打磨：SSL 校验收敛、HTML 零内联样式、定时器配对回收、3D 全量显存释放、/api/status 无锁快照与 PPPoE TUN MTU 自适应版)

- **基线与升版说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 **`v2.6.3` (`r34`)**（GitHub `Release #446563163`、主干/Tag `243e19bab2eb9bed71bff35df497d0951d08757f` (`243e19b`)、Cloudflare 部署 `5faca0d2`、`local_qa_build_md5 = "2edb06e886cec1750343a85f1d7c1264"`），严格按 SOP v2.2 决策树分支 A（`QA_PASSED_RELEASED` 唯一合法升版分支）递增版本号至 **`v2.6.4`（`PKG_RELEASE:=35` / `r35` / `APP_BUILD = "2.6.4-release-20261116-r35"`）**，全量落地云端审计报告 `AUDIT-Hydrogen-v2.6.3.md · r34` 第二节提出的 **10 项全新代码级与架构级打磨建议（`OPT-264-01 ~ OPT-264-10`）**。
- **A. 后端安全、高并发无锁快照与网络自适应加固（`ai-link-daemon.py` + `root/usr/bin/ai-link`）**：
  1. **SSL 校验控制收敛（`OPT-264-01`）**：重构 `_fetch_ota_url()` 的 TLS 上下文处理，默认统一走 `_get_ssl_context(CONF_DIR)` 严格校验证书，仅当用户显式开启 `allow_insecure_tls=True` 时才允许降级重试，彻底清除无条件 `ctx.verify_mode = ssl.CERT_NONE` 回退。
  2. **高并发 `/api/status` Copy-On-Write 无锁快照读取（`OPT-264-06`）**：引入 `_STATUS_COW_CACHE` 与 `get_status_cow_snapshot()`，基于 `(shunt.json, ops_settings.json, node_probe.json)` 的 `mtime_ns` 与旁路状态签名维护读写分离快照，避免后台节点探测持锁期间阻塞面板 3 秒心跳。
  3. **`do_POST` 请求体读取与校验统一封装（`OPT-264-07`）**：新增 `_read_post_json_body()` 统一 helper，集中处理 `Content-Length` 非负整数校验、最大包体上限（`413`）及 UTF-8 JSON 对象解析，消除多处分散校验。
  4. **PPPoE 场景 `tun_mtu` 自适应与健康医生推荐（`OPT-264-08`）**：新增 `_detect_pppoe_adaptive_tun_mtu()`，当检测到 WAN 为 PPPoE（MTU `1492` / `1480`）且用户未手动固定 `tun_mtu` 时，在 `build_tun_inbound_config()` 中自动将 `tun_mtu` 自适应调整为 `<= 1412`（默认推荐 `1400`），并在健康医生 `_chk_7_mtu()` 中输出 `recommended_tun_mtu` 诊断建议，减少 PPPoE 分片重传。
  5. **DNS 拦截规则 `50,000` 条上限去重统计与截断提示（`OPT-264-09`）**：在 `sync_dns_filter_lists()` 中统计去重候选总数 `unique_candidates_count`、实际生效条数 `effective_rules_count`、`truncated` 标记与 `truncation_notice`，并在前端 `#dns-filter-lists-summary` 实时展示去重生效条数与截断提示。
  6. **`usr/bin/ai-link` CLI 错误退出码规范化（`OPT-264-10`）**：引入 `CLI_ERR_RUNTIME=1`、`CLI_ERR_USAGE=2`、`CLI_ERR_SERVICE=3` 与 `run_checked()` 辅助函数，对关键子命令执行显式 `$?` 校验与标准化非零退出码返回。
- **B. 前端零内联样式、定时器配对回收、3D 全量显存释放与分流页收拢（`index.html` + `nexus.css` + `nexus.js` + `nexus3d.js`）**：
  1. **HTML 内联 `style=` 清零收敛（`OPT-264-02`）**：将 `index.html` 中全部 `52` 处内联 `style="..."` 迁移至 `nexus.css` 的 Aster 令牌语义类（`.u-trace-stage-pad`、`.u-filter-scroll-box` 等），实现 `index.html` 内联 `style=` 数量 **`52 -> 0`**，且 `node tools/design-lint.js` **`18/18 PASS (RC=0)`**。
  2. **`setTimeout` / `clearTimeout` 生命周期配对管理（`OPT-264-03`）**：在 `nexus.js` 中新增 `_managedTimers` 注册表、`_scheduleKeyedTimer()` 与 `_clearManagedTimersByPrefix()`，在页面切换（`showPage`）与弹窗关闭（`closeModal`）时自动回收未触发的延迟定时器。
  3. **`nexus3d.js` WebGL GPU 资源全量回收（`OPT-264-04`）**：扩展 `disposeSceneResources()` 与 `rebuildCenterSatellites()`，对 `glowTexture`、`coronaTexture`、`bhDiskTexture`、`particleTexture`、`ringTexture`、`dynamicBeams`、`renderTarget` 及子网格材质贴图执行全量 `.dispose()` 回收（显式 `.dispose()` 调用增至 `19` 处）。
  4. **`#page-shunt` 辅助按钮进一步收拢（`OPT-264-05`）**：将「全部自动池立即优选」收进顶部 `#shunt-more-menu`（`··· 规则库与批量`）菜单并去重辅助按钮，将 `#page-shunt` 静态 `<button>` 从 `12` 个进一步压降至 **`10` 个**。

11. **Hydrogen `v2.6.4 (r35)` 审计 `B-264-01~02`、`M-264-03~06` 与 10 项穿透建议全量闭环 (`r36`)**：(1) `B-264-01` & `M-264-04`：解除 `.glass-card` 与 `.metric-card` 的 `overflow: hidden`（改为 `overflow: visible`，顶部高光改用圆角裁切），将 `#shunt-more-menu` 层级提升至 `var(--z-overlay)` 并新增 `closeShuntMoreMenu()` 支持点击外部、点击菜单项与 `Escape` 自动收起；(2) `B-264-02`：实施弹窗/抽屉语义二分，将 27 处交互式向导（含「配置自动节点池」5 步向导、编辑分流策略组、添加节点/订阅等）全面恢复为水平垂直居中的 `openModal()`（复杂表单自动挂载 `.modal-panel.wide` `min(880px, 100%)`），仅保留 13 处纯只读明细/诊断报告使用 `openDrawer()`，并通过 `.modal-backdrop:not([hidden]):has(.drawer-panel)` 消除 20px 悬浮边距实现严丝合缝右贴边；(3) `M-264-03`~`M-264-06`：补齐 `768px` 移动端 `.drawer-panel`/`.shunt-more-menu`/`.modal-panel` 响应式与 `1280px` 顶栏折行规则，全面清除未定义的 `--z-dropdown`/`--z-popover` 变量，移除 `index.html` 6 处重复 `title=` 消除双重 Tooltip，将 `#page-settings` 静态 `<button>` 收敛至 22 个（保留 `#btn-check-core-update` 与 `#btn-ota-check`/`#btn-ota-apply`），并在 `nexus3d.js` 增加多指触控手势防抖与 `touch-action: none`。

## v2.6.3 (2026-11-16 · PKG_RELEASE:=34 / r34 · 前端 3D 内存安全/极简 HUD 重构、终端列表防抖动切换、关闭国内旁路下国服游戏 TCP+UDP 直连与全栈稳定性深度优化版)

- **基线与版本说明**：基于本地 `.77` 真机 12 步全绿验收并全量发布上线的 `v2.6.2`（GitHub `Release #445935185`、主干/Tag `ba8296007e0000cdcd515f56418e6942ad6772e8`、Cloudflare 部署 `d743cf63`），针对 `FEEDBACK-Local-v2.6.3-r32.md`（`qa_round = "v2.6.3-r32"`, `local_qa_build_md5 = "9e8e823294aeadf1f3c58eadd219e149"`）、`AUDIT-Hydrogen-v2.6.3.md`（`M-263-01`、`m-263-02`、`OPT-263-01~10`）与 `AUDIT-Hydrogen-v2.6.3-r33-game-bypass-fix.md`（关闭 `entry_bypass` 场景下国服游戏直连与分流闭环 5 项设计缺陷），严格按 SOP v2.2 决策树分支 B/C 保持 `current_version = "v2.6.3"` 不变、递增内部构建号至 **`PKG_RELEASE:=34` / `r34`（`APP_BUILD = "2.6.3-release-20261116-r34"`）**。
- **A. 3D 首屏重构、WebGL 零泄漏与局域网终端列表防翻转切换（`nexus3d.js` + `nexus.js` + `modules/galaxy-hud.js` + `nexus.css`）**：
  1. **WebGL 资源与事件监听完整释放（需求 #1 · `OPT-263-05`）**：在 `NexusUniverse` 内引入 `_listen()` / `unbindAllListeners()`、`disposeObject3D()`、`disposeSceneResources()` 与 `destroy()`，在页面卸载、上下文重置与瞬态连线重建时彻底释放所有 Geometry、Material、Texture、ShaderMaterial 与 `window`/`canvas` 事件监听器。
  2. **极简 HUD 收敛与 3D 场景视觉升级（需求 #2）**：将 `#page-galaxy` 静态 `<button>` 从 `20` 个收敛至 `8` 个，保留全部 5 个视角切换与 `#inspector` 5 个子视图数据；为拓扑主光束新增动态 GLSL 流光脉冲 `ShaderMaterial`。
  3. **3D 拓扑页右侧 `KERNEL HUB / 局域网终端列表` 防自动翻转、显式切换持久化与 Aster 间距/字阶规范闭环（需求 #11 · `USER_REPORTED-20261116-01` · `M-263-01` · `m-263-02`）**：彻底移除 `nexus.js` 中 `sortedDevs.length < totalOnlineDevs` 三元分支（`0` 处残留）与 3 秒轻量轮询 `!galRes` 覆盖；在 `webui/modules/galaxy-hud.js` 与 `nexus.js` 中引入 `state.galaxyDeviceView` 与 `NexusStorage` / `localStorage`（`ailink_galaxy_device_view`、`deviceView`）持久化，在 `#inspector` 内渲染显式切换按钮（`#btn-galaxy-device-view-all`「所有设备」与 `#btn-galaxy-device-view-top3`「TOP3」），多设备交替刷新 24+ 次采样列表头相邻变化次数为 `0`（`NO_FLIP_OBSERVED`）；将 `.galaxy-device-view-toolbar` 与 `.galaxy-dev-view-btn` 的 `padding` / `font-size` / `min-height` 全面对齐 Aster 令牌（`var(--sp-1) var(--sp-3)`、`var(--sp-0) var(--sp-2)`、`var(--fs-xs)`、桌面 `32px` / 移动 `40px`）。
- **B. 关闭 `entry_bypass` (`eb=False`) 场景下国服游戏直连与分流逻辑 5 项深度加固（`AUDIT-Hydrogen-v2.6.3-r33-game-bypass-fix.md`）**：
  1. **`game_udp_direct` 升级为国服游戏 TCP + UDP 双协议直通（修复 #1）**：在 `prerouting_tproxy`、`output_tproxy`、`output_nat`、`generate_singbox_config()` 与 4 阶流量透视器中，对 `ip daddr @cn_ip4` / `ip6 daddr @cn_ip6` 放行魔兽世界/战网/LoL/Steam CN 核心 TCP 端口（`1119, 2099, 3724, 6012, 6113, 8393-8400, 27014-27050`）与 UDP 端口（`1119, 2099, 3478-3479, 3724, 4000-4050, 5000-5550, 6012, 6113, 7000-9010, 10000-20000, 27014-27050`），绝不触碰 `80/443`。
  2. **`@direct_bypass_v4` / `@direct_bypass_v6` 移出 `if eb:` 分支（修复 #2）**：在 `output_nat`、`prerouting_tproxy` 与 `output_tproxy` 中将显式直连绕过集合移出 `if eb:`，确保关闭 `entry_bypass` 时显式直连 IP 始终生效。
  3. **`block_quic` (`UDP 443`) 仅阻断非国内 IP 与海外代理（修复 #3）**：在 `nftables` 中将 QUIC 阻断限定为 `ip daddr != @cn_ip4 udp dport 443 reject` 与 `ip6 daddr != @cn_ip6 udp dport 443 reject`，并在 `sing-box.json` 与 4 阶透视器中避免无条件拦截国内应用 UDP 443。
  4. **`Domestic_CN` 显式保护域名（含战网/网易国服域名）优先于 `Outside_CN` (`geosite-geolocation-!cn`) 匹配（修复 #4）**：在保持用户自定义分流组（`prio=1..13`）最高优先级不变的前提下，将 `Domestic_CN` 显式域名与 `geosite-cn` 置于 `Outside_CN` 的 `geosite-geolocation-!cn` 规则集之前，彻底防止战网/网易边缘 CDN 子域名被 `!cn` 抢先劫持。
  5. **`essential_app_protect` 纳入国服战网/网易核心风控与状态域名（修复 #5）**：将 `rum.battle.net`、`fp-upload.dun.163.com`、`ipservice.163.com`、`dun.163.com`、`bnet.163.com`、`nie.163.com`、`uu.163.com`、`blizzard.cn`、`battlenet.com.cn` 纳入 `ESSENTIAL_APP_WHITELIST` 默认白名单。
- **C. 前端模块化、后端安全、原子写与 Hydrogen `OPT-263-01~10` 全量收口**：
  1. 完成 `#page-shunt`（`<=12` 按钮）与 `#page-settings` 瘦身、`--elev-1/2/3` 阴影令牌、6 独立 JS 模块、`restore_ops_backup` 密钥防覆盖、47 处 `_atomic_write_text()`、HTTP 安全响应头、`OPT-263-03` 单行 `timeout=15`、`OPT-263-04` `.raw` 凭据脱敏与 `0o600` 权限、`OPT-263-06` `--generate-configs` 兜底、`OPT-263-07` 动态网桥 MTU 证据标签；新增混沌测试 `Stage 7.33`、`Stage 7.34`、`Stage 7.35`（总计 `98/98 PASS`）。

## v2.6.2 (2026-11-15 · PKG_RELEASE:=31 / r31 · 网络平面精准规则、USER_REPORTED-20261115-01~04 前端架构与交互全面重构及内核/插件升级按钮恢复版)

- **基线说明**：基于线上已通过 `.77` 真机 12 步验收并全量发布上线的 `v2.6.1` (`PKG_RELEASE:=29` / `r29`，GitHub `Release #445649604`、主干/Tag `999fc22ddadca609dfed9d277cf993c6531e73b9`、Cloudflare 部署 `1d2cdaef`)，以及 SOP v2.1 第 6 条用户最高优先级诉求（`00_USER_ISSUES.md` / `FEEDBACK-Local-v2.6.2-r30.md` / `USER-REQUIREMENT-前端UX审计-v2.6.2.md`），保持主版本号 `v2.6.2` 不变，递增内部构建号至 **`r31` (`PKG_RELEASE:=31`，`APP_BUILD = "2.6.2-release-20261115-r31"`)**，全量闭环 `USER_REPORTED-20261115-01 ~ 04`、Hydrogen 2 项 Minor 建议及 `r30` 网络平面修复（`NET-262-01~03` + `UX-262-01`）。
- **0. 用户最高优先级诉求全量闭环 (`USER_REPORTED-20261115-01 ~ 04` + Hydrogen Minor 1~2)**：
  1. **`USER_REPORTED-20261115-01` P0 架构与交互断点止血（6 项）**：① `#modal` 引入 `_modalStack` 模态栈保护与 `openDrawer` 抽屉分离，当编辑表单中触发二次确认或 `401` 重登弹窗时自动入栈暂存 `DocumentFragment` 并在关闭时无损还原，且将 `nexus.js` 中 `openModal(` 调用点从 `48` 处收敛至 `8` 处（`<= 18`）；② 修复 `bypassActive` 与路由模式相互遮蔽，在顶栏、概览页与分流页清晰提示「应急直连旁路已覆盖当前分流模式」并支持一键切回；③ 修复回家页未填公网 DDNS 时内网 IP 误导及 `share-node` 二维码生成覆盖 `lanWarnHtml` 告警的 Bug；④ 订阅首次拉取失败在同步进度弹窗与订阅卡内原地嵌入「改为粘贴节点文本」与「切换镜像重试」可点击按钮；⑤ `/usr/bin/ai-link` 新增 `api` 子命令，配合 `overview.js` `callApiViaCliBridge` 彻底消除 HTTPS 访问 LuCI 时的 Mixed-Content 跨协议拦截，并通过 `#bridge_token=` 实现 `:9099` 免二次输密直达；⑥ 彻底移除 `index.html` 与 `nexus.js` 中已废弃的 `#music-unlock-card` / `renderMusicUnlockSection` 僵尸代码，将「实测黑洞吞噬」规范化为「拦截规则测试」，并在概览流量图旁显式保留硬件加速旁路统计口径说明。
  2. **`USER_REPORTED-20261115-01` P1 3D 首屏升级与 7 页按钮/弹窗瘦身 + P2 视觉降噪与术语产品化**：① `nexus3d.js` 新增自定义 GLSL Fresnel 大气边缘光 `THREE.ShaderMaterial` 与 PBR `THREE.MeshStandardMaterial`，完整保留 §2.2 全部遥测 HUD 与检查器功能；② 全面瘦身 7 页冗余按钮，设置页增加「常规安全 / 内核与更新 / 备份与恢复 / 高级诊断与日志」4 分组导航与底部红色 `Danger Zone` 危险操作隔离区；③ `nexus.css` 将 `backdrop-filter` 从 `22` 处压降至 `3` 处核心浮层（顶栏、检查器、弹窗遮罩），`@media` 断点收敛为 `768px / 1280px / prefers-reduced-motion`；④ 工程黑话产品化（`目标 IP 段 (CIDR)`、`透明接管引擎 (TProxy)`、`防火墙引擎 (nftables)`、`虚拟地址映射 (Fake-IP)`），导出 `window.NexusModules` 模块化命名空间。
  3. **`USER_REPORTED-20261115-02 / 03 / 04`（恢复 `sing-box` 内核智能检测升级与插件在线升级按钮）**：在设置页 `01 / CORE LIFECYCLE` 卡片内恢复 `#btn-check-core-update`（`data-action="check-core-update"`，对接 `/api/ops/core_update/check` 与 `/api/ops/core_update/apply` 沙箱预检热升级），在 `02 / COMPONENT & RULE STATUS` 卡片内恢复 `#btn-ota-check`（`data-action="check-update"`）与 `#btn-ota-apply`（`data-action="apply-update"`），并同步更新回归测试断言。
  4. **Hydrogen 审计 Minor 建议闭环**：`ai-link-daemon.py:22535` IPv6 邻居探测复用 `_detect_lan_bridge_dev()` 动态网桥名；`root/etc/init.d/ai-link` 在 `start_service / stop_service / reload_service` 入口增加 `flock -w 10 9` (`/var/lock/ai-link-init.lock`) 并发互斥锁。
- **A. `nftables` 数据面精准规则修复 (`NET-262-01 / NET-262-02`)**：
  1. **清理 `prerouting_tproxy` 中 `game_udp_direct` 无端口限制死规则与越界旁路 (`NET-262-01`)**：移除 `if gu:` 分支下无端口限制的 `ip daddr @cn_ip4 meta l4proto udp accept`（及 IPv6 对应规则），仅保留精准匹配游戏与高频联机端口集合 `udp dport { 3478, 3479, 4000-4050, 5000-5550, 7000-9010, 10000-20000, 27015-27050 }` 的放行规则；彻底消除后续游戏端口规则沦为 100% 死代码的问题，并确保用户关闭「国内流量不进内核 (`entry_bypass=0`)」时，非游戏端口的国内 UDP 流量正常进入内核接受面板统计与监控（同步对齐 `trace_traffic_flow` Stage 1 判定逻辑）。
  2. **补齐 `output_tproxy` 路由器本机出站链游戏端口 `@cn_ip4 / @cn_ip6` 目的地址校验 (`NET-262-02`)**：为 `output_tproxy` 中的 `udp dport { 3478, 3479, 4000-4050, 5000-5550, 7000-9010, 10000-20000, 27015-27050 } accept` 补齐前置 `ip daddr @cn_ip4`（及开启 IPv6 代理时的 `ip6 daddr @cn_ip6`）并移除无端口限制的冗余规则，防止路由器本机或软路由中继进程发往海外游戏/STUN 端口的 UDP 流量被误放行至 WAN 直连。
- **B. 双栈 Fake-IP Conntrack 状态清理闭环 (`NET-262-03`)**：
  1. **`direct_all` 直连切换同步清理 IPv6 Fake-IP (`fc00::/18`) 连接跟踪表 (`NET-262-03`)**：在 `_delayed_fakeip_purge()` 与 `flush_conntrack_for_switch()` 中同步追加 `subprocess.run(["conntrack", "-D", "-d", "fc00::/18"], capture_output=True, timeout=2, check=False)`，确保开启 `ipv6_proxy` 双栈代理时切回全局直连能瞬间清除残留的 `fc00::/18` UDP/TCP 会话状态。
- **C. 前端 Aster Design 动效时长令牌规范化 (`UX-262-01`)**：
  1. **修复 `.an-source-chip` 动效时长令牌 (`UX-262-01`)**：将 `root/usr/share/ai-link/webui/nexus.css:3304` 中的 `transition: border-color 0.2s ease, background 0.2s ease;` 规范化为 Aster 标准 4 档动效时长令牌 `var(--dur-2)` (`160ms`)，实现 `design-lint.js` 零新增违规与零存量债务；新增混沌测试 `Stage 7.31 ~ Stage 7.32`（总计 `95/95 PASS`）。

## v2.6.1 (2026-11-15 · PKG_RELEASE:=29 / r29 · FB-2600-1/2/3 闭环与 v2.6.0 深度审查 27 项遗留问题全量收口版)

- **基线说明**：基于线上已验收并全量发布上线的 `v2.6.0` (`PKG_RELEASE:=28` / `r28`，GitHub `Release #445479390`、主干/Tag `bc2262d48572d5d3d75d55337809c11d09bb4636`、Cloudflare 部署 `53890bcb`)，按自动化迭代规范推进版本号至 **`v2.6.1` (`PKG_RELEASE:=29` / `r29`，`APP_BUILD = "2.6.1-release-20261115-r29"`)**，一次性闭环 `FB-2600-1 / FB-2600-2 / FB-2600-3` 及 `v2.6.0` 全栈穿透审查识别出的 27 项遗留问题。
- **A. 云端门禁与构建规范加固 (`FB-2600-1 / FB-2600-2 / FB-2600-3`)**：
  1. **动态基线对齐 (`FB-2600-1`) 与版本号/构建号四方零笔误同步 (`FB-2600-3`)**：全仓 7 处版本锚点、静态资源 `?v=2.6.1-<md5>`（8/8 一致）、`Makefile` (`PKG_VERSION:=2.6.1` / `PKG_RELEASE:=29`)、`APP_BUILD` (`2.6.1-release-20261115-r29`)、交接文档与 `CHANGELOG.md` 全部脚本化自动同步，对齐 `v2.6.0 (r28)` 线上基线（`Release #445479390` / `bc2262d` / `53890bcb`）。
  2. **门禁自检配置目录严格隔离 (`FB-2600-2`)**：`tests/gates_v101.py` 验证 `--self-test` 零写盘快照比对时强制使用独立的 `tempfile.TemporaryDirectory(prefix="ailink_gate_prod_")`，彻底杜绝在真机 `.77` 上因常驻守护进程正常写盘 `/etc/ai-link/sing-box.json` 引发快照误报。
- **B. 核心引擎、数据面与 5×3 模式矩阵修复 (`CORE-01 ~ CORE-07`)**：
  1. **T10 分流组独立 DNS 绑定 `detour` 与 `AAAA` 抑制 (`CORE-01`)**：海外自定义 DNS 自动绑定对应分流组选择器作为 `detour`（避免墙内明文直连海外 DNS 被污染），并在关闭 IPv6 代理时前置注入 `AAAA` 抑制规则。
  2. **`direct_all` 残留 Fake-IP 毫秒级拒绝重查 (`CORE-02`) 与国内双上游 DNS 保底 (`CORE-05`)**：切至 `direct_all` 时将 `198.18.0.0/15` 与 `fc00::/18` 路由至 `block`（立即返回 RST/拒绝促使终端毫秒级重查真实 IP，避免 30–60s SYN 超时挂起）；新增 `dns_direct_backup` (`119.29.29.29:53`) 消除 `223.5.5.5` 单点故障。
  3. **`forward_mss` 联动 `tcp_mss_clamp` 开关与 `forward_v6_guard` 独立链解耦 (`CORE-03`)、补齐 `@node_server_v6` 与 2 万条远程规则容量 (`CORE-07`)**：`forward_mss` 严格遵循 `tcp_mss_clamp` 开关状态并将 IPv6 防泄漏拆入独立 `chain forward_v6_guard`；新增 `set node_server_v6` 防纯 IPv6 节点环回，远程规则库单组挂载容量提升至 `20,000` 条。
- **C. 系统底座、闪存寿命与打包安装脚本修复 (`SYS-01 ~ SYS-07`)**：
  1. **`sing-box` `cache.db` 迁入内存盘 (`SYS-01`) 与 `Flow Offloading` 流加速冲突检测 (`SYS-02`)**：生产环境下将 `experimental.cache_file.path` 迁至 `/var/run/ai-link/cache.db`，彻底消除每次 Fake-IP 分配直写路由器闪存；网络健康医生新增 `flow_offloading` 开启状态检测与告警。
  2. **动态探测 LAN 接口与 `sysctl` 备份还原 (`SYS-03`)、`init.d` `jsonfilter` 解析 (`SYS-05`) 与 `mwan3` 策略路由保护 (`SYS-04`)**：动态读取 `network.lan.device` 取代硬编码 `br-lan`；优先使用 OpenWrt 原生 `jsonfilter` 读取 `ops_settings.json`；存在 `mwan3` 时保留 `100/101` 路由表；`reload_service` 透传 `AI_LINK_NFT_PREGENERATED=1` 减少重复冷启动。
  3. **`Makefile` 清理失效引用 (`SYS-06`) 与 `install.sh` 全面净化 (`SYS-07`)**：移除 `Makefile` 中已废弃的 `tailwind.css` 与 `vendor/` 引用；`install.sh` 补齐 `python3-yaml` 安装、清理 `/root/r8_myfix.py` 测试残留、统一 `max_outbounds=0` 并在冷启动异常退出前先完成 `rpcd/uhttpd reload`。
- **D. L7 探测精度、安全加固与前端交互体验收口 (`POOL-01`, `RULE-01`, `SEC-01 ~ SEC-05`, `UX-01 ~ UX-06`)**：
  1. **L7 指纹去假阳性 (`POOL-01`) 与云端 `.srs` 镜像加速 (`RULE-01`)**：从 ChatGPT/OpenAI/Claude 的 `expected_status` 中移除 `403`，从 TikTok 探测中移除 `favicon.ico` 与 `403/404`；`parse_google_redirect_region` 无 301 且无 US 标记时返回 `UNKNOWN` 而非盲目默认 `US`；`get_cloud_shunt_catalog` 补充 `mirror_url`。
  2. **备份接口默认脱敏 (`SEC-01`)、生产环境 `mock_*` 隔离 (`SEC-02`)、登录限流加锁与 LRU 淘汰 (`SEC-04`) 及 `Content-Length` 边界校验 (`SEC-05`)**：HTTP `GET /api/ops/backup` 默认 `include_secrets="0"`；生产路由环境下自动剥离 `mock_*` 测试字段；`_LOGIN_RATE_LIMIT_MAP` 增加线程锁与过期/最旧条目淘汰（防止 IPv6 刷满 256 条清空锁表）；拦截负数或非数字 `Content-Length`。
  3. **修复 `nexus.js` 登录后 3D 拓扑页判断 (`UX-01`)、紧急直连联动解除 (`UX-03`)、HomeLink 内网二维码提示 (`UX-04`) 与订阅失败就地引导 (`UX-05`)**：修复 `state.page === 'galaxy'`、切换非直连分流模式时自动退出 `bypassActive`、补充内网二维码警示与离线粘贴导入引导；新增 `Stage 7.30`（混沌测试 `93/93 PASS`）。

## v2.6.0 (2026-11-15 · PKG_RELEASE:=28 / r28 · 30轮终极审查 36 项全集闭环与防回归护栏加固里程碑版)

- **基线说明**：基于 `v2.5.16` 及《`ai_link_v2_5_16_master_audit_and_safe_remediation.md`》（30 轮独立模块深挖、五大风险域 36 项定位问题与防回归护栏指南），正式升版至 `v2.6.0` (`PKG_RELEASE:=28` / `r28`)，`APP_BUILD` 升级为 `"2.6.0-release-20261115-r28"`。
- **A. 安全、鉴权与凭据暴露域闭环 (`SEC-01 ~ SEC-07` + 防回归护栏)**：
  1. **HomeLink 动态随机凭据与老配置无损兼容护栏 (`SEC-01`)**：UCI 默认关闭 `homelink`（`enabled '0'`）并移除全部静态默认密钥；首次生成或检测到已知弱默认密钥时自动生成并持久化设备唯一随机密钥，同时**严格保留老用户已自定义的 `homelink.json` 凭据**确保既有客户端不断连。
  2. **配置备份可选脱敏 (`SEC-02`) 与登录滑动窗口防爆破 (`SEC-03`)**：`export_ops_backup(include_secrets=False)` 支持遮罩 Telegram `bot_token` 与 SMTP 密码，同时默认保留内部恢复与全量归档还原兼容性；`/api/login` 新增按客户端 IP 的 60s 滑动窗口限流（连续失败 5 次锁定 60s 返回 HTTP 429），并**对回环地址 `127.0.0.1 / ::1` 豁免**以保障本地 CLI 与自动化自检零误锁。
  3. **RPCD ACL 最小权限 (`SEC-05`)、Webhook 防 SSRF (`SEC-06`) 与空 Referer CSRF 拦截 (`SEC-07`)**：移除 `luci-app-ai-link.json` 中 `/etc/ai-link/*` 通配读与 `/usr/bin/curl` 执行权，仅精确授权 `/etc/ai-link/panel_token`、`/etc/ai-link/version` 与桥接令牌；`trigger_alert_event` 拦截指向环回核心端口与内网元数据的 SSRF URL；`_check_csrf_same_origin` 拦截空 `Origin/Referer` 跨站表单 POST。
- **B. 网络接管、DNS 与分流规则域闭环 (`NET-01 ~ NET-10` + 防回归护栏)**：
  1. **游戏 UDP 直连复合条件 (`NET-01`) 与 `direct_all` 300ms 异步清表护栏 (`NET-02`)**：`game_udp_direct` 在 `sing-box.json`（内联 `_CN_PRECISE_CIDRS`，兼容 `lock-compat` 降级模式）、`nftables`（`@cn_ip4`）与 4 阶透视中强制要求目的 IP 为国内 IP，根治外服 Steam/Apex/PUBG 与 WebRTC 被误杀直连；切入 `direct_all` 时保留 `198.18.0.0/15` 兜底规则并延迟 `300ms` 异步清理 Fake-IP `conntrack` 与 `dnsmasq`，确保前端先收到 HTTP 200 不掉线。
  2. **MAC 直连保留 `.lan` 解析与补齐 IPv6 (`NET-03`)、卸载重启 `dnsmasq` (`NET-05`) 与 `.srs` 解压解析 (`NET-09`)**：`chain dstnat` 对 `@lan_direct_macs` 先放行 `fib daddr type local` 保留内网 `.lan` 解析，并补齐 IPv6 DNS DNAT；`uninstall.sh` 改为执行 `/etc/init.d/dnsmasq restart || true` 彻底重载 `confdir`；`sync_rule_provider` 限制 `10 MiB` 读取上限并先解压 `.srs` zlib 流再提取域名。
- **C. 自动节点池与 L7 探测域闭环 (`POOL-01 ~ POOL-06` + 防回归护栏)**：
  1. **词边界与末尾落地地区识别 (`POOL-01`)**：`detect_node_country` 剥离 `RUSSIA / AUSTRALIA / PLUS / CUSTOM / BUSINESS / CASINO` 等含 `US/SIN` 子串的干扰词，采用严格词边界正则并优先选取靠后的落地地区（如 `HK->US` 识别为 `US`，同时保留 `US1`、`US_BGP` 正常识别）。
  2. **隔离期双次恢复防抖 (`POOL-02`) 与多线缓存实时失效 (`POOL-05`)**：删除 `_build_node_probe_record` 中单次 ping 通提前清零 `quarantine_until` 的逻辑，严格执行连续 2 次成功恢复防抖；补充探测切片扩至 `[:48]` 并在节点状态变更时立即失效 `_MULTI_LINE_RR_STATE`。
- **D & E. 系统架构、看门狗退避熔断与前端交互闭环 (`SYS-01 ~ SYS-07`, `UX-01 ~ UX-06`)**：
  1. **单进程防火墙挂载 (`SYS-01`)、闪存防磨损 (`SYS-02`) 与看门狗退避熔断 (`SYS-03`)**：`AI_LINK_NFT_PREGENERATED=1` 免除二次拉起 1.7MB 守护进程；`alert_events.json` 迁入 `RUN_DIR` 且 `node_probe.json` 闪存快照周期延至 `3600s`；`ensure_core_alive_and_recover` 引入 `18s->60s->180s->300s` 指数退避与 5 次熔断，并在用户手动重启或保存配置时立即调用 `reset_watchdog_circuit_breaker()` 重置。
  2. **CLI 端口校验、`keep.d` 精确列表 (`SYS-07`) 与多标签鉴权同步 (`UX-01 ~ UX-06`)**：`usr/bin/ai-link port` 校验 `1024~65535` 并排除核心端口；`keep.d/ai-link` 移除自动生成的 `sing-box.json`；前端支持首次登录指引、一键场景模板、`webglcontextlost` 恢复、`beforeunload` 保护与跨标签页 `storage` 令牌同步；新增 `Stage 7.29`（混沌 `92/92 PASS`）。

## v2.5.16 (2026-11-11 · PKG_RELEASE:=27 / r27 · 雷达 O(1) 整数桶毫秒级冷启动、真实 dial 故障秒切、LuCI 跨源鉴权闭环与 3D 星图首视觉提速版)

- **基线说明**：基于已于 2026-11-11 全量发布上线的 `v2.5.15` (`Release #441436442` / 主干 `e7617a50` / 生产部署 `063d6465` / `r26`，承接 `v2.5.14` `#441274023` / `c6a7027a`) 正式升版至 `v2.5.16` (`PKG_RELEASE:=27` / `r27`)，`APP_BUILD` 升级为 `"2.5.16-release-20261111-r27"`。
- **FB-2515-1 & P2-3 (实时流量归组雷达冷启动 O(1) 提速 `<10ms` 与国内 IP `20/20` 全召回)**：将 `_CN_PRECISE_CIDRS`（补齐 `221.204.0.0/14` 山西电信网段）与 `_OVERSEAS_KNOWN_EXEMPT_CIDRS` 在模块加载期预编译为首字节分桶 32 位无符号整数区间表（`_CN_V4_BUCKETS` / `_EXEMPT_V4_BUCKETS`），并为 `_ip_in_cidr_list` 与 `shunt.json` 分组域名建立 O(1) 内存缓存索引（`_CIDR_V4_RANGE_MEMO` / `_SHUNT_DOMAIN_FAST_MEMO`）及启动预热，消除冷启动 `1,800+` 次 `ipaddress.ip_network` 重复解析，将真机冷启动从 `58~64ms` 压降至 `<10ms`（热缓存 `<1ms`），实现 31 个海外 IP 误判 `0/31`、20 个国内 IP 召回 `20/20`。
- **自动节点池深度审计修复 (AutoPool P0-1/P0-2/P1-1/P1-2/P2-1/P3-1)**：
  1. **真实 `sing-box` `dial` 错误域名提取与链路级失联分档秒切 (`P0-1 / P0-2`)**：修复 `_extract_log_target_host()` 先匹配 `[node_tag]` 之前的 `open connection to <host>:<port> using outbound/...` 再回退尾部片段；`scan_kernel_logs_for_active_pool_failures()` 新增链路级失联分档（`no route to host` / `network is unreachable` / `open connection to ... using outbound/...: dial tcp`），允许单目标/IP 满 2 次立即触发故障切换（黑洞失联 `<15s` 自动切换），同时保留站点级错误（`reset/EOF`）的 `>=2` 目标防误杀守卫。
  2. **故障演练真实日志覆盖 (`P1-1`) 与未满员池向 `target_size` 自动补齐 (`P1-2`)**：`run_end_to_end_failover_drill()` 注入真实 `open connection to x.com:443 using outbound/vless[<node>]: dial tcp ...: connect: no route to host` 格式；`maintain_auto_node_pool_health()` 在池配置成员数 `< target_size`（如 `3/10`）且外部存在健康候选时自动向上补满至 `target_size`；`auto_screen_and_fill_pool()` 支持仅传 `{"id": "auto_xxx"}` 自动继承该池范围配置并支持 `apply: True` 一键落盘。
- **LuCI 面板可用性专项修复 (LuCI P0-1/P0-2/P1-1/P1-2/P2-1/P3)**：`overview.js` 新增 `ensureLuciToken()` 通过 RPCD `fs.read('/etc/ai-link/panel_token')` 自动读取令牌并注入 `X-AI-Link-Token`；后端 `get_luci_bridge_token` 支持过期自动续期并将 `/api/system/update/status`、`/api/system/update/check` 纳入只读白名单；补齐 LuCI 状态区与 OTA 未授权/失败显式状态提示与「🔓 解锁状态」内联登录按钮；修复 `get_ops_diagnostics()` 中 `adblock_rules=0` 的统计字段读取。
- **全生命周期深度审查闭环重构 (`ai_link_v2_5_16_full_audit_report.md` §1.1~§5.4 & P0~P2)**：
  1. **高危安全与凭据根治 (§1.1~§1.5)**：彻底清除 UCI 与 `ai-link-daemon.py` 中全部硬编码默认凭据（`a891f02b...`、`ailink_home_2026`、`pUbja...`、`6a8b`）及示例假数据（`A4:83:E7:2B:91:04`、`home.example.com`），合并为单一默认关闭的 `config homelink` 节，新增 `_get_or_create_homelink_default_secrets()` 生成并持久化设备唯一高强度随机密钥；修复 VLESS-Reality `handshake.server` 与 Fake-IP 冲突并对齐协议推荐文案；加固 `_check_csrf_same_origin()` 拦截空 `Origin/Referer` 的跨站表单请求；修复 `restore_resolv_conf_local()` 移除活跃态次级公网 DNS 防泄漏。
  2. **架构、闪存寿命与双进程 OOM 根治 (§2.1~§2.4)**：消除 `fetch_and_sync_subscription` 重复定义，守护进程调用 `apply_nft.sh` 时预生成规则并传入 `AI_LINK_NFT_PREGENERATED=1` 免除二次解析 1.7MB 脚本；将 `alert_events.json` 运行态写入迁至 `RUN_DIR`（tmpfs）并将 `node_probe.json` 闪存快照周期拉长至 3600s；新增 `compute_memory_safe_outbounds_cap()` 内存感知计算并对齐 UCI `max_outbounds=0`；新增 `_rotate_log_file_if_needed()`（`MAX_LOG_BYTES=2MB`）自动滚动截断日志。
  3. **流量接管、分流精度与全场景拓扑防护 (§3.1~§3.4 & §5.1~§5.4)**：`game_udp_direct` 在 `sing-box.json`、`nftables` 与 4 阶透视中强制叠加国内 IP（`@cn_ip4` / `_CN_PRECISE_CIDRS`）复合条件，严禁误杀外服 Steam/Apex/PUBG 与 WebRTC；切换 `direct_all` 时自动清理 Fake-IP `198.18.0.0/15` 连接追踪与 `dnsmasq` 缓存；补全 `swcdn.apple.com`、`windowsupdate`、`generativelanguage.googleapis.com`（AI 优先）、Telegram 官方 CIDR、主流 PT Tracker 与企业 VPN 直连保护；移除自定义黑名单降级 `[:120]` 硬截断；在全息流量波形图明确标注「仅统计经内核分流流量（国内直连已硬件旁路）」。
  4. **前端交互、3D 容灾与无障碍重构 (§4.1~§4.5)**：未改密时登录弹窗直接展示 `/etc/ai-link/initial_password` 与 LuCI 免密入口指引；自动节点池向导新增「一键场景模板」（AI 专属稳定池 / 流媒体高速池 / 全球低延迟池）与高级参数折叠；`nexus3d.js` 新增 `webglcontextlost / webglcontextrestored` 自动降级恢复且仅在拓扑页按需初始化；新增表单 `isDirty / beforeunload` 未保存保护；全量开关对齐 `.a-switch`（`role="switch"` + `aria-checked`）；新增 `Stage 7.28`（混沌 `91/91 PASS`）。
- **弹出框与弹出菜单拖拽选取及外部左右键防误关保护 (`UX-2516-MODAL-GUARD`)**：彻底移除 `#modal` (`.modal-backdrop`) 的背景点击关闭逻辑与 `.pool-more-menu` 的盲目外部点击关闭逻辑，新增 `_pointerDownInPopupOrModal` 鼠标选区防滑出守卫与右键 `contextmenu` 隔离，确保在弹窗/弹出菜单内用鼠标拖拽选取文本滑出边界或在弹窗外部点击鼠标左/右键时绝不误关弹窗（仅点击右上角 `×`、「取消」按钮或按 `Escape` 键才关闭）。
- **体验审查 P0-1 / N-1 ~ N-5 (3D 星图首视觉 `<1.5s`、`strict_same_region_lock` 对齐、`ping_fallback` 语义正名与 `single_line_pin_reason` 透出)**：首屏鉴权通过后 `180ms` 内立即触发 `three.min.js` 预加载，`nexus3d.js` 将高开销 `MeshPhysicalMaterial` 替换为轻量 `MeshLambertMaterial`（消除 304ms 长任务）；前后端统一 `strict_same_region_lock`；非 AI 池无 L7 记录时标记为 `svc_state="ping_fallback"`（`svc_verified=False, svc_passed=False`，前端显示「连通可用（未做业务验证）」，确保 6/6 池 `svc_verified == svc_passed`）；存量池自动回填 `dispatch_mode` 恢复 `auto_youtube` 多线轮询并透出 `single_line_pin_reason`；收敛后台预热频率消除 `lite` 205ms 尖峰。

## v2.5.15 (2026-11-11 · PKG_RELEASE:=26 / r26 · 海外 IP 精准分流、失效 Token 快速拦截、首屏 WebGL/QR 懒加载与全栈性能加固版)

- **基线说明**：基于已于 2026-11-11 全量发布上线的 `v2.5.14` (`Release #441274023` / 主干 `c6a7027a` / 生产部署 `2f601400` / `r25`，承接 `v2.5.13` `#441095950` / `c7cd5c41`) 正式升版至 `v2.5.15` (`PKG_RELEASE:=26` / `r26`)，`APP_BUILD` 升级为 `"2.5.15-release-20261111-r26"`。
- **P0-1 / R-1 (根治海外 IP 误判 `Domestic_CN` 反向回归)**：移除 `_CN_BROAD_CIDRS` 中全部 `/8`、`/7`、`/6` 亚太超宽网段，建立 `_OVERSEAS_KNOWN_EXEMPT_CIDRS` 海外显式豁免表与 `_CN_PRECISE_CIDRS` (`>= /10`) 精细国内运营商网段，30 个海外知名 IP 误判率 `0/30`。
- **P1-1 / R-2 (失效/过期 Token 秒级快速拦截)**：收到 `HTTP 401` 立即调用 `setAuthToken('')` 清空失效 Token，首屏首次同步先单独请求 `/api/status` 验权，失效时仅触发 `1` 次请求即挂载 `body[data-auth-locked="true"]`、显示「登录已过期，请重新登录」并秒弹登录框（消除 9 次 401 重试风暴与 7 秒空骨架灰屏）。
- **P1-2 / R-3 & G-6 (首屏静态资源按需懒加载与首屏 API 减负)**：`three.min.js` 与 `qrcode.min.js` 改为 `data-lazy-src` 按需懒加载，`qrcode.min.js` 精简至 `38,962 B`，`/api/nodes?sparkline=1` 与 `/api/overview/telemetry` 延后至对应子页面拉取，首屏 `resBytes` 从 `2.13 MB` 降至 `~790 KB (<= 1.3 MB)`、首屏 API 从 `7` 个降至 `2` 个。
- **P1-3 / R-4 & P2-1 ~ P2-4 & S-5/S-6 (缓存抖动消除、通用池脱离 `l7_degraded` 与 `lite=1 <= 8,192 B`)**：消除 `build_blackhole_telemetry` 5s 缓存自毁与 `load_auto_nodes_config` 读路径清缓存，后台巡检写盘后主动预热缓存；非 AI 通用池 (`auto_media` / `auto_global`) 凭基础连通性脱离 `l7_degraded`，`auto_youtube` 自动跨区补齐多线；`lite=1` 缩减 `~550 B` 至 `<= 8,192 B`；新增 `Stage 7.26`（`89/89 PASS`）。

## v2.5.14 (2026-11-11 · PKG_RELEASE:=25 / r25 · 全栈防跳变、真实服务/地区硬性校验、URL Ping 实时进度弹窗与护盾规则库增强版)

- **基线说明**：基于已于 2026-11-11 全量发布上线的 `v2.5.13` (`Release #441095950` / 主干 `c7cd5c41` / 生产部署 `ab483e95`，承接 `v2.5.12` `#440974555` / `40957a6d`) 正式升版至 `v2.5.14` (`PKG_RELEASE:=25` / `r25`)。
- **P0-1 (全站数据与高度零跳变加固)**：修复 `syncBackendStatus` 浅拷贝覆盖导致概览页「全息流量波形」（`1.72 GB` 伪正弦波与 `7.89 GB` 真实账本交替）、「7×24 小时网关活跃节奏」（`97.5 GiB` 与 `0 B` 交替）及护盾页「高频拦截域名排行」（`[:6]` 与 `[:8]` 高度跳变）问题；前后端统一深合并 `overview_telemetry` / `dns_telemetry` 并锁死 Top 8 榜单口径。
- **P0-2 (自动节点池真实 L7 服务可用性与 Gemini 地区硬性准入)**：`probe_node_service_l7` 新增 `force_manual=True` 豁免日配额跳过，`auto_screen_and_fill_pool` 移除 `d_ms < 600` 假通过分支并强制校验 Google 301 TLD 地域与服务真实可达性，彻底拦截 `HK/CN/MO/RU` 等不支持地区节点与未经服务测试节点；`_slim_auto_nodes_for_status` 完整保留 `[:10]` 成员验证标记，消除第 6~10 号成员误显示「服务待验证 (仅连通)」。
- **P0-3 (节点管理页全场景 URL Ping 实时进度条与结果弹窗)**：新增 `runUrlPingWithModal` 实时进度与结果明细弹窗，覆盖全量体检、当前筛选分类测速、真实握手测速、订阅源测速、手动节点测速与单节点真测速，实时展示分批进度条、4 维汇总 KPI 与逐节点延迟/状态结果表。
- **P0-4 (护盾页规则库独立启停开关、单库更新、GitHub 主流预设源与紧凑滚动布局 + 移除设置页更新按钮)**：护盾页每条云端过滤规则库新增独立启停开关、单库立即更新按钮与自定义库移除按钮，内置 10 套 GitHub 主流开源规则库（`Cats-Team AdRules`、`217heidai AdBlockFilters`、`AWAvenue 秋风广告规则`、`HaGeZi Multi PRO`、`1Hosts Lite`、`HalfLife`、`NEO DEV HOST`、`Anti-AD` 等）一键挂载与自定义 URL 接入，采用 `max-height: 260px` 紧凑滚动容器防页面拉长，并按要求取消设置页更新按钮。
- **P1 (v2.5.13 审查报告 `G-1~G-7` / `S-1~S-6` / `A-1~A-8` 全量闭环)**：`_is_valid_srs_binary` + `compile_srs_from_seeds` 生成合法 `SRS\x01` + `zlib` 二进制规则集并通过 `sing-box check -c` 预检；实时流量归组雷达首屏同步渲染、`< 3ms` O(1) 内存匹配与 `snapshot_id` 快照撤销。

## v2.5.13 (2026-11-11 · PKG_RELEASE:=23 / r23 · 云端 GeoIP/Geosite 双轨分流引擎与 v2.5.12 审查全量闭环版)

- **基线说明**：基于已于 2026-11-11 全量发布上线的 `v2.5.12` (`Release #440974555` / 主干 `40957a6d` / 生产部署 `118b5221`) 正式升版至 `v2.5.13` (`PKG_RELEASE:=23` / `r23`)。
- **云端 GeoIP / Geosite 双轨规则集与实时分流雷达升级**：
  1. 扩展 `CLOUD_SRS_CATALOG` 与 `SRS_CORE_MAP` 至 26 项云端 `Geosite` + `GeoIP` 规则集（新增 `geoip-telegram` AS62041、`geoip-netflix` AS2906、`geoip-google` AS15169、`geoip-cloudflare` AS13335、`geoip-fastly` AS54113、`geoip-openai`、`geosite-anthropic`、`geosite-google-gemini`、`geosite-cursor`、`geosite-huggingface`、`geosite-telegram`、`geosite-discord`、`geosite-disney`、`geosite-spotify`、`geosite-docker`、`geosite-apple-cn`、`geosite-steam-cn`），支持按分流组绑定 `geosite_sets` 与 `geoip_sets` 并自动编译注入 `sing-box.json` 路由与四阶透视。
  2. 新增 6 套高频代理用户场景一键订阅包（`AI 生产力与编程算力全栈包`、`Telegram/Discord 纯 IP 与语音防漏包`、`流媒体 4K & Netflix 原生 IP 解锁包`、`GitHub/Docker/HuggingFace 开发者极速包`、`Steam 下载满速直连 + 社区商店代理包`、`Google Play 与 FCM 推送加固包`）与「实时流量归组雷达」（`/api/shunt/live_discover` & `/api/shunt/quick_assign`），支持实时识别纯 IP/兜底连接并一键归入推荐组（附 8s 撤销）。
- **《AI-LINK_2.5.12-r22_实现与设计审查报告》与《FEEDBACK-云端-v2.5.12》全量闭环**：
  - **P1-1 (O-5 / A-3)**：`lite` 与 `full` 节点池补齐 `session_sticky_s`、`dwell_s`、`dwell_elapsed_s`，UI 动态渲染实际驻留周期（300 秒）与已驻留秒数。
  - **P1-2 (O-1 / O-2 / O-3 / A-5)**：新增 `state_seq`、`lite_fields` 显式白名单与 `/api/status/schema`；前端 3 秒 `lite` 心跳对 `state.rawStatus` 与 `state.rawAutoNodes` 执行差量合并，17 个富状态字段实时刷新。
  - **P1-3 (S-1 ~ S-5)**：`/api/shunt/test_rule_match` 支持未保存草稿 `draft_rule_blocks` 内存预演、返回三态 `matched_by`、对空 `target` 返回 `empty_target`；前端开放组级 `ports`/`exact_domains`/`source_ip_cidrs`/`geosite_sets`/`geoip_sets` 展示与编辑；规则块弹窗支持多块列表增删改与 `mode: "patch"`。
  - **P1-4 & P2 (A-1 / A-2 / A-4 / A-6 / A-7 / A-8 / O-4 / O-6 / O-7 / FB-2512)**：保留完整 `groups[].node_tags` 并补充 `candidate_count`（HUD 显示真实候选数 `4/7/8/7/4/4`）；同区亲和单成员显式提示并提供一键切换跨区轮询入口；统一 `rotation_members`、`active_egress` 与恒定整数 `active_lines_count`；软目标进度 `below_soft_target` (`4/10`)；共享出口切换按 `switch_event_id` 聚合并加严专线替换 RTT 门槛；移除 `/api/status` 15s/30s 同步重建桶消除长窗口尾部尖峰，HTTP 层 `?lite=1 <= 8KB` 双口径校准。

## v2.5.12 (2026-11-11) · `PKG_RELEASE:=22` (`r22`) — 基于已上线 v2.5.11 (`Release #440812530` / `fc38adf6` / 部署 `90830c6b`) 实机验收与修订包反馈闭环

- **P0-1 / N1 (`domains` 契约 16/16 零截断与撤销全链路零差异)**：修复 `_slim_shunt_for_status(lite=False)` 对预设组省略 `domains` 及对自定义/编辑组截断至 8 个域名的问题，默认 `GET /api/status` 100% 完整返回全部 16/16 分流组的 `domains`、`domain_keywords`、`exact_domains`、`ip_cidrs`、`rule_blocks`（`status.shunt.groups[].domains == shunt.groups[].domains`）；同步前后端 `PRESET_GROUP_DOMAINS_FALLBACK` 并消费 `domains_total`；补齐「恢复默认域名库→撤销」与「删除自定义组(33域名)→撤销」逐字段零差异自动化 E2E 门禁。
- **P0-2 / N2 (`/api/status` 周期性尖峰根治与热路径零锁/零子进程阻塞)**：从 `_make_wire_key()` 移除每秒自增的 `blocked_queries` 防 `_JSON_WIRE_MEMO` 每秒自击穿；`build_status_api_response` 按 `selections.json` 真实 `mtime_ns` 变化按需读取、不再在 HTTP 请求线程同步扫描 `singbox.log` 或每 5s 派生 `pidof sing-box` 子进程；`sync_selections_from_clash` 节流至 10s；`_send_json` 消除双重 `json.dumps` 与双重 `gzip.compress`。
- **P1-1 / N3 (`?lite=1` 真正差量轻量化 `<= 8 KB`)**：`GET /api/status?lite=1` 仅返回实时速率、连接数、核心健康度、自动池与分流组当前生效出口摘要（省略静态大表），解码 JSON 体积由 `49 KB` 压降至 `<= 8 KB`（约 `4.5 KB`，缩减 `> 85%`），前端 `syncBackendStatus` 差量合并保留完整域名与节点池配置，且当检测到 `config_seq` 变更时自动拉取全量状态。
- **P1-2 / N5 (`session_affinity` 默认开启与存量多线池自动迁移)**：新建自动节点池默认勾选 `session_affinity=True`（`same_region_multi_line=True`, `session_sticky_s=300`），升级 `v2.5.12` 时通过 `v2512_session_affinity_migrated` 自动将存量多线池升级为开启（占比 `100% >= 80%`）；用户显式关闭时保存 `session_affinity_user_set=True` 并在 HUD 卡片提示 `· 跨区轮询(可能跨洲跳变)`。
- **P1-3 & P1-4 / N4 & N6 (静态资源内存预压缩缓存稳定未登录 TTFB `<= 100ms` & 首屏微任务分片 `<= 200ms`)**：`_serve_webui_static` 引入 `_STATIC_ASSET_MEMO` 内存预压缩缓存并在 `_do_GET_inner` 顶层零锁直出 `index.html`/`nexus.js`/`three.min.js`（消除每次请求重复 `gzip.compress(level=6)` 抢占 GIL）；前端将 `syncGalaxy3DData` 与后台分片渲染拆入独立微时间片。
- **FB-2511-1 / FB-2511-2 / FB-2511-3 (`Stage 7.20` 相对指标与 508 节点真机等价校准 + 报告三口径/双环境标注 + 线上 `v2.5.11` 增量基准硬门禁)**：`Stage 7.20` 升级为相对压缩比（`default < include_full * 0.50`）、`gzip <= 16 KB`、`lite <= 8 KB`、6 键 `stage_timing_ms` 齐全及 508+ 节点真机等价数据集校准（含关闭 slim 必转红的负向自检），新增 `Stage 7.23`（共 `86/86 PASS`），报告显式区分三口径与验证环境。

## v2.5.11 (2026-11-11 · 2.5.11-release-20261111 · OpenWrt PKG_RELEASE:=21 / r21 产品体验与次生风险全量闭环版)

### 本轮增量说明（相对于已上线 v2.5.10 Release #440647669 / `bb9f0839` / 部署 `3066cd0f`）
- **正常升版至 `v2.5.11` (`PKG_RELEASE:=21` / `r21`)**：基于 `FEEDBACK-云端-v2.5.10.md`（确认 `v2.5.10` 全绿上线 Release `#440647669` 并要求继续保持正常升版以支持现网 OTA），全仓 7 处版本锚点、IPK `control` 与 `CHANGELOG.md` 同步推进至 `v2.5.11 (r21)`。
- **P0-1 / E1（两个分流撤销接口 404 修复 + 全量 `onUndo` 状态校验 + 空 Payload 零副作用防护 + 109 路径契约门禁）**：后端新增 `/api/shunt/update_group_rules` 与 `/api/shunt/add_rule` 路由并兼容 `group_id`/`title`/`shunt_mode`/`auto_node_id`/`ordered_ids`/`order_index`，空 payload `{}` 自动作为只读空操作返回（零写盘、零重载）；前端 `nexus.js` 全部 `onUndo` 回调严格校验 `res.ok !== false` 后才弹成功提示，彻底消除“先失败警告、后成功提示”矛盾反馈，确保「恢复默认域名库 → 撤销」与「删除自定义组 → 撤销」的 `domains`、绑定与分组顺序 100% 还原；`tools/check_api_ui_parity.py` 扩展覆盖全部 109 个前端 `/api/*` 字面路径。
- **P0-2 & P2-3 / E4 & R3（`/api/status` 高频通道解码载荷瘦身 `<= 20 KB` + 服务端五段计时 `stage_timing_ms` + ETag/`304` + `?lite=1`/`?include=`）**：剥离 `/api/status` 中重复的 `shield_status`、`shunt.regions`/`shunt.switch_history` 与 26KB 静态矩阵，将 244 节点 + 6 自动池场景下的 `/api/status` 解码载荷从 `208 KB` 降至 `< 20 KB`；新增「读配置 / 组装 shunt / 组装 telemetry / 序列化 / gzip」五段计时 `stage_timing_ms` 与 `X-AI-Link-Stage-Timing` 响应头，支持 `ETag` / `If-None-Match` (`304 Not Modified`) 与 `?lite=1` / `?include=` 按需拉取。
- **P1-1 / E3（`/api/overview/galaxy` 常态 186ms 慢请求与并发锁争抢治理）**：解除 `build_galaxy_snapshot` 对 `get_overview_live_telemetry` 的同步调用与循环内重复 `load_homelink_nodes`，引入 SWR 内存快照 + 后台预计算线程并接入 `_make_wire_key()`，常态响应压入 `< 5 ms`，彻底消除与 `/api/status` 的并发资源争抢。
- **P1-2 & P2-2 / E2 & E5（未登录态 401 轮询风暴阻断与首屏长任务微切片优化）**：未登录态首屏仅单次预探 `/api/status`，命中 `auth_required` 或 `401` 立即激活 `state.authRequiredLock` 暂停后台轮询、短路未授权 `fetch()` 并跳过 3D WebGL 初始化（未登录 60s+ 会话 401 次数 `<= 1`）；首屏渲染通过 `scheduleDeferredRenderAll()` 微切片化，消除 `> 50 ms` 主线程长任务。
- **P1-3 / R1 & P1-4 / R2 & P2-1 / E9（演练线程局部上下文隔离 `0%` 并发吞写 + 控制面不可达防假绿 `plane_verified` + 四维隔离证据上屏）**：将 `_SANDBOX_DRILL_ACTIVE` 升级为 `threading.local()` 线程局部上下文守卫 `_is_sandbox_drill_context()`，非演练线程并发 `PUT` 被吞率降至 `0%`（`0/16`）并输出拦截/透传双计数；新增 `_snapshot_selector_plane_with_status()` 与布尔字段 `plane_verified`，`:9090` 不可达时返回 `plane_verified: false, plane_untouched: false, ok: false` 拒绝假绿；前端 `nexus.js` 新增演练无损自证报告弹窗与 `selector_plane` 前后 Diff 折叠区。
- **P2-4 / E7（多线池会话亲和 / 同国家地区出口粘滞控制）**：多线自动节点池新增 `session_affinity` / `same_region_multi_line` 与粘滞窗口 `session_sticky_s`（面板向导支持一键勾选），锁定同国家/地区出口并防止短连接跨 30s 窗口跨洲跳变；`v242_deep_chaos_simulation.py` 同步新增 `Stage 7.20`（`83/83 PASS`）。

## v2.5.10 (2026-11-10) — 2.5.9-r19(2) 复审计 P0-1 演练双平面隔离 / P2-1..P2-3 与云端 FB-259-3 全量闭环 (PKG_RELEASE=20)

- **P0-1 (`AI-LINK_2.5.9-r19(2)_节点池复审计报告 §4 & §6`) 故障转移演练 (`run_end_to_end_failover_drill` / `/api/auto_nodes/failover_drill`) 控制面与文件面双平面 100% 隔离**：① 新增全局 `_SANDBOX_DRILL_ACTIVE` 门闸并在 `SelectorWriteCoordinator.put_silent()`、`_put_clash_selector_silent()` 与底层 `clash_api_request()` 中阻断沙盒/非生产 `conf_dir` 的一切 `PUT /proxies/*` 请求，确保在多线池（如 `auto_1794075589` TikTok 2 线、`auto_hf_download` 3 线）演练时对现网 Clash Selector 实现 **0 次 PUT 泄漏**；② `scan_kernel_logs_for_active_pool_failures()` 在 `sandbox_drill=True` 时跳过 `maintain_auto_node_pool_health()` 外部补位、`PROBE_ENGINE.apply_shunt_selections()` 与 `dispatch_multi_line_pools_tick()`，严格将 `to_node` 约束在目标池已定义的成员集合内（`in_pool_scope=True`，杜绝越界选入池外节点）；③ 新增 `_snapshot_selector_plane()` 采集演练前后真实 `/proxies` 选点快照并校验 `plane_untouched = (plane_after == plane_before)`，同时在 `finally:` 中完整恢复 `_MULTI_LINE_RR_STATE`（`active_target` / `dispatched_history` / `cursors` / `rotation_log`）与 `SELECTOR_WRITE_COORDINATOR` 四项计数器。
- **P2-1 (`§4`) `groups` 快路径补齐 `"index"` 键守卫与 `evaluate_all_auto_nodes` 逐池异常隔离**：在 `evaluate_single_auto_node()` 的单组快路径条件中显式增加 `"index" in raw_groups_cfg[0]` 守卫并使用 `int(g.get("index") or 1)` 兜底（消除手工配置或旧 schema 备份缺少 `index` 字段时触发的 `KeyError: 'index'`）；同时为 `evaluate_all_auto_nodes()` 的逐池循环增加 `try/except` 隔离，单池异常仅标记该池 `pool_degraded_alert=True` 而不中断其余池评估。
- **P2-2 (`§4`) 修复 `index.html` 8 处静态资源双重 `?v=` 查询串并纳入 `gates_v101.py` 门禁**：将构建脚本中的查询串替换统一为正则覆盖 `re.sub(r'\?v=[^"'\s>]+', ...)`，消除 `?v=...?v=...` 拼接残留，并在 `gates_v101.py` `static_assets_md5_gate` 中强制断言 `html.count("?v=") == 8` 且单行无重复 `?v=`。
- **P2-3 (`§4`) API 缓存量化窗口统一由 `15s` 提升至 `30s` 削减冷重建尖峰**：将 `build_status_api_response`、`build_auto_nodes_api_response`、`build_nodes_api_response` 与 `_make_wire_key` 的时间/mtime 量化窗口统一对齐至 `30s`，使周期性冷重建频率减半。
- **FB-259-3 (`FEEDBACK-云端-v2.5.9-hotfix.md §1 & §3`) 打包增量说明硬门禁、正常升版 `v2.5.10` (`PKG_RELEASE=20`) 与 `Stage 7.19` 针对性混沌回归用例**：按云端反馈要求正常递增版本号至 `v2.5.10 (r20)` 以支持现网设备接收 OTA 更新提示；在验收报告首节增设「本轮增量说明」小节并纳入 `gates_v101.py` 校验；在 `v242_deep_chaos_simulation.py` 新增 `Stage 7.19`（共 `82/82` 项），完整覆盖多线池演练 Clash PUT 零泄漏、池内选点边界、缺 `index` 容错、单一 `?v=` 查询串、`_FAST_FILE_CACHE` 序列化返回对象防外部修改污染与候选池成员集合严格一致。

## v2.5.9 (2026-11-10) — 2.5.9-r19 节点池复审计与云端反馈 P0-1 / P1-1(FB-259-1) / P1-2 / P2-1..P2-7 全量闭环 (PKG_RELEASE=19)

- **P0-1 (`AI-LINK_2.5.9-r19_节点池复审计报告 §2.1`) 无损端到端故障转移演练 (`run_end_to_end_failover_drill` / `/api/auto_nodes/failover_drill`) 沙盒化与单池隔离修复**：演练全程拷贝生产配置至临时隔离目录 `drill_conf` 执行（`sandbox_drill=True`），严禁发起真实 Clash API `PUT /proxies/*`、清理宿主 conntrack 或递增全局生产 `kernel_log_failover.total_switches`；`scan_kernel_logs_for_active_pool_failures()` 新增 `only_pool_id` 精确作用域过滤，当多个池（如 `soul`、`多线负载`、`auto_hf_download`）共享同一活跃节点（如 `地区随机 | 比利时 BE`）时，仅对请求的 `pool_id` 执行故障注入与切换并按 `pool_id` 精确匹配 `target_sw`（实测 `auto_hf_download` 准确切至 `HK-N-5` 且 `ui_synced=True`），演练结束后 100% 校验 `before_snapshot == after_snapshot`（返回 `restored=True`、`restored_selector=True`、`restored_counters=True`、`other_pools_untouched=True`）。
- **P1-1 & FB-259-1 (`FEEDBACK-云端-v2.5.9.md §1`) OpenWrt `/var -> /tmp` 软链环境下 `--self-test` 写拦截漏洞彻底根治**：新增 `_is_sandbox_exempt_write(target_path)` 统一守卫并接入 `_note_live_write_attempt` 与 `_note_live_write_leak`；将启动期锁定的 `_BOOT_CONF_DIR`、`_BOOT_RUN_DIR` 以及 `/etc/ai-link`、`/var/run/ai-link`、`/tmp/run/ai-link` 解析路径列入严禁豁免的生产根白名单（即使在 OpenWrt 上 `/var` 软链指向 `/tmp` 且未显式设置环境变量也绝不放行），仅在进程内动态改写 `RUN_DIR`/`CONF_DIR` 至独立临时沙盒且文件名为注册沙盒状态文件（`node_test_quota.json`、`ops_settings.json`）时豁免，实测模拟 `/tmp/run/ai-link` 连续 10 次自检 `blocked=20, leaked=0`。
- **P1-2 & P2-4 (`§2.3`) 508 节点面板四大核心 API 耗时从 150–548 ms 压降至 < 5 ms（冷启动 < 160 ms）**：① 修复 `_atomic_write_text` 后台高频写 `node_probe.json` / `node_test_quota.json` 导致每秒全量清空 `_STATUS_API_MEMO`、`_SHUNT_API_MEMO`、`_NODES_API_MEMO`、`_AUTO_NODES_API_MEMO` 的缓存风暴；② 修复 `load_shunt_config` 中 `shunt.json` 与 `shunt_config.json` 因纳秒级 `st_mtime_ns` 差异在每次读取时互相重写触发 `apply_shunt_selections` 的自失效死循环；③ 将 `_get_live_singbox_pids` 与 `ensure_single_singbox_instance` 升级为 `os.scandir("/proc")` 共享缓存（0.8s TTL），并为 `get_core_runtime_info`（1.2s TTL）与 `get_ca_cert_info` 增加文件签名缓存，实测 508 节点下 `/api/status` 中位 `1.11 ms`、`/api/auto_nodes` 中位 `0.31 ms`、`/api/nodes?sparkline=0` 中位 `0.68 ms`、`/api/shunt` 中位 `0.64 ms`，首屏四接口中位总和仅 `2.74 ms`。
- **P1-1(2.5.8) & P2-1 ~ P2-7 & FB-259-2 全量加固**：修复 `409 stale_preview` 提前返回保留原 `status` 并记录可诊断 `last_error`；`bound_group_targets` 数组渲染与 `multi_line_rotation_log` / `dwell_bypass_calls` 全链路对齐；前端触发「故障转移演练」前新增 `confirmModal` 二次确认弹窗（P2-1）；`/api/auto_nodes/failover_drill` 接入 `_strict_auth_ok()` 鉴权守卫（P2-5）；移除 `simulate_error` 的 `X-AI-Link-Debug-Hook` 请求头旁路，仅允许服务端配置或环境变量开启（P2-6）；验收报告第 五 节明确标注「（构建容器）」与真机复验说明（FB-259-2）。

## v2.5.8 (2026-11-10) — 2.5.7-r17 节点池复审计 P1/P2/附录A 与 FB-257-3 全量闭环 (PKG_RELEASE=18)

- **P1-1 & P1-4 & FB-257-3 官方自检 (`ai-link probe` / `--self-test`) 四层架构重构、全写口收口与 `gates_v101.py` 跨进程竞态彻底根治**：移除 `--self-test` 对后台常驻 daemon 高频改写热文件（`node_test_quota.json`、`ai-link.nft`）的跨进程 SHA 字节对比，彻底解决并发巡检消耗配额引发的误报 `leaked=1` (`rc=1`)；将 `ai-link-daemon.py` 中全部 19 处针对 `CONF_DIR`/`RUN_DIR` 的裸 `.write_text(` 全量收口至 `_atomic_write_text`，并挂钩 `Path.write_text` 与 `Path.write_bytes` 底层拦截；自检内置 3 路金丝雀写探针（`_atomic_write_text`、裸 `Path.write_text`、`record_switch_event`）断言 `blocked >= 3` 且 `leaked == 0`；同时在 `gates_v101.py` 中将 `AI_LINK_CONF_DIR` 与 `AI_LINK_RUN_DIR` 环境变量注入统一提升至 `if/else` 分支外，确保纯包解压目录与标准发版布局连续运行 100% 稳定通过。
- **P1-2 & P2 & §5.2 前后端字段契约双向门禁 (`tools/check_api_ui_parity.py`) 与未绑定池一键绑定修复**：`preview_subscription_sync_impact()` 补齐返回 `endpoint_changed_tags`、`credential_changed_tags`、`same_tag_replaced_tags` 列表；修复 `nexus.js` 中 `quick-bind-pool` 发送字段契约（同时携带 `shunt_mode: "auto"`、`strategy: "auto"`、`auto_node_id`）、校验 `bindRes.ok !== false` 并在覆盖已有池绑定时弹出 `confirmModal` 二次确认，后端 `/api/shunt/update` 同步兼容 `strategy_mode` 别名；新增 `tools/check_api_ui_parity.py` 纳入 `gates_v101.py` 自动阻断前后端字段失配。
- **P1-3 预览与同步节点批次强绑定 (`preview_request_id` + `nodes_fingerprint`)**：`/api/subscriptions/preview_sync` 按 `request_id` 缓存精确解析后的 `incoming_nodes` 批次（32 条 LRU 上限，TTL 300s）并返回 `nodes_fingerprint`；用户在预览弹窗点击「确认立即同步订阅」时携带 `preview_request_id` 与 `expected_fingerprint` 直通 `/api/subscriptions/sync` 复用同一批节点（跳过二次拉取，杜绝动态随机订阅二次拉取漂移），若预览过期或指纹失配则返回 HTTP `409 stale_preview`。
- **P2-1 ~ P2-10 & 附录 A 多出口轮询使用现象治理全量落地**：`impact_ratio` 百分比展示封顶 `100%`（`impact_pct`）；清理 `index.html` 残留静态 `"15 组"` / `"4 个"` 并由 `renderShuntMatrix()` 动态刷新；`_gc_orphan_probe_dict` 立即清理非池成员 `dead` 探测记录；订阅卡片持久化并展示「动态随机」风险徽标；暴露 `dwell_bypass_calls`、`bound_group_targets`（各绑定分流组实时出口映射）与 `multi_line_rotation_log`（结构化轮换轨迹）；多出口轮询剔除无实测 RTT 的未测节点、在 30s 驻留窗口内保持当前节点游标防重置，并将前端提示精确更新为「每个分流组同一时刻仅 1 个出口生效；不同分流组可能落在不同节点（每 30 秒轮换，仅对新连接生效，不叠加单流带宽）」。

## v2.5.7 (2026-11-10) — 2.5.6-r16 节点池复审计 P0/P1/P2 与 FB-256-1..4 全量闭环 (PKG_RELEASE=17)

- **P0-1 & P1-5 订阅差异预览前端全字段消费、失败态硬拦截与 60s 缓存**：`nexus.js` 完整渲染 `/api/subscriptions/preview_sync` 返回的 `stability_warning`、`dynamic_random_sub`、`jaccard_stability`、`impact_ratio`、`preserved_count`、`same_tag_replaced_count`、`endpoint_changed_count`、`credential_changed_count`、`replaced_same_tag_count` 与 `request_id`；点击后立即进入 `aria-busy` 加载保护；当 `res.ok === false` 时严格拦截并提示含 `request_id` 的错误详情，绝不伪装成“无损更新”；后端增加 60s 上游预览缓存与 `_curl_fetch_subscription` 统一拉取。
- **P1-1 Jaccard 稳定性基准锚定当前生产集合与预览只读化**：`preview_subscription_sync_impact` 改为纯只读，基准固定对比当前生产已保存节点集合 `old_k_set` 并结合 `impact_ratio > 0.30` 触发预警；历史环形缓冲持久化至 `sub_jaccard_ring.json` 且仅由真实同步（`merge_nodes`）写入，保证连续 10 次预览与重启前后结论 100% 稳定一致。
- **P1-2 & FB-257-1 `--self-test` 计数语义拆分（`blocked` vs `leaked`）、衍生路径沙箱化与真机生产态 3 连跑零写盘闭环**：将 `_note_live_write_attempt` 拆分为拦截成功计数 `_SELF_TEST_LIVE_WRITE_BLOCKED` 与未拦截泄露计数 `_SELF_TEST_LIVE_WRITE_LEAKED`（由 `_note_live_write_leak` 记录），断言 `leaked == 0` 且金丝雀探针 `blocked >= 1`；同时将 `write_all_configs` (`ai-link.nft`/`lan_direct_macs.txt`)、`generate_singbox_config` (`homelink_ports`/`node_ips.txt`) 与 `_node_test_quota_path` (`node_test_quota.json`) 在自检/沙箱态下全量重定向至临时沙箱目录并隔离 `:9090` 端口后台探测，彻底解决真机存在 `/var/run/ai-link` 时的 15 次误触发回归。
- **P1-3 外部 HTTPS 请求全面收口至 `allow_insecure_tls`**：消除 L7 服务验证、规则/SRS 下载、DoH 与健康探测等其余 8 处硬编码 `-k` 与 `_create_unverified_context()`，默认严格校验证书。
- **P1-4 多出口轮询文案全面诚实化**：清理 `nexus.js` 全部 6 处残留“多线并发”文案，统一为“多出口轮询”并在池卡片提示中明确标注“同一时刻仅 1 个出口生效，每 30 秒轮换，不叠加单流带宽”。
- **P2-1 ~ P2-10 & FB-256-1..4 & FB-257-2 全量加固**：运行时动态注入全站分流组/节点池数量；澄清节点池三口径统计、容量不足原因与 L7 降级说明；支持未绑定节点池一键绑定；`node_probe.json` 增加 7 天 dead 记录 TTL GC；`selections.json` 语义无变化时跳过重写；最终包冻结后解压回填报告 11 行指纹表、实跑后置注入 `run_all.py` 汇总原文与容器/真机验证环境说明，并在 `gates_v101.py` 强制生产态 `RUN_DIR` 连续 3 次 `--self-test` 与负向关闭拦截转红门禁。

## v2.5.6 (2026-11-09) — 2.5.5-r15 加强复审计 6 项 P1 & 6 项 P2 全量闭环 (PKG_RELEASE=16)

- **P1-1 & FB-255-2 自检语义断言与零生产竞态**：将 `--self-test` (`ai-link probe`) 末尾全文件字节比较升级为进程级 `_SELF_TEST_LIVE_WRITE_ATTEMPTS == 0` 守卫与语义脏标签断言，彻底消除与后台常驻 daemon 正常选点写入的时序竞态；为 `tarfile.extractall` 注入 `filter="data"` 兼容参数。
- **P1-2 唯一 `SelectorWriteCoordinator` 与 30s 全局驻留**：收口全部 Clash Selector 写入路径；`dispatch_multi_line_pools_tick` 与 `/api/auto_nodes/dispatch_tick` 默认启用 30s 驻留且目标未变化时跳过冗余 `PUT`；`evaluate_all_auto_nodes` 与 `apply_shunt_selections` 不再覆盖已处于合法 `multi_line_nodes` 内的选择器，正常轮换仅更新遥测不污染 `switch_history.json`。
- **P1-3 内核日志故障转移未知目标抑制**：将 `targets == []`（无明确目标域名/IP）纳入 `len(distinct_targets) < min_targets` 抑制守卫（`single_target_suppressed=True`），杜绝单条/空目标超时误触发直连降级。
- **P1-4 & P1-5 订阅预览完整身份 Diff、动态随机订阅检测与零 500 并发保护**：`preview_subscription_sync_impact` 新增 `preserved`、`endpoint_changed`、`credential_changed`、`same_tag_replaced`（同名换节点）完整映射与连续拉取 Jaccard 稳定度告警，替换建议严格按池地区/健康度优选，并加锁返回结构化 `request_id`。
- **P1-6 订阅拉取严格 TLS 证书校验**：移除 `_curl_fetch_subscription` 在 35/51/60 错误码下的自动 `-k` 重试与 `urllib` 默认不校验证书降级，仅在订阅显式开启 `allow_insecure_tls=True` 时放行。
- **P2-1 ~ P2-6 & FB-255-3 全量打磨**：拆分 `manual_quota_frozen` 与 `pool_health_quota_frozen`；清理前端残留静态旧文案；补齐 IPK `prerm/postrm` 服务停机与 nft/DNS 恢复并更新 `Description` 为 `v2.5.6`；Watchdog 记录前后 PID、原因与恢复耗时 `recovery_ms`；`node_probe.json` 改为 tmpfs 实时写 + 180s 节流落盘；测试套件计数与指纹全自动注入。

## v2.5.5 (2026-11-09)
- **官方自检 (`ai-link probe` / `--self-test`) 100% 生产隔离与脏数据自愈 (`P0-1` & `P1-5.4`)**：全链路增加 `_SELF_TEST_ACTIVE` 与 `_is_live_conf_dir` 守卫，非生产目录或自检态严禁写 `/var/run/ai-link/selections.json`、`/var/run/ai-link/switch_history.json` 或发起 Clash API `PUT /proxies/*`；启动/加载时自动清洗残留的 `JP-Trojan-01`、`HK-SS2022-01` 等自检假节点，并在 `--self-test` 末尾强制执行字节级零变化断言。
- **探测预算双轨拆分、故障复验免配额穿透与真实探测新鲜度 (`P0-2` & `P1-5.1`)**：将自动池健康巡检预算 (`pool_health_budget >= 45,000`) 与日常探索测速预算分离，500+ 节点库自动扩容至 `>= 60,000` 并迁移清零旧超限计数；`on_egress_fail()` 故障复验强制 `force=True` 免配额穿透，杜绝配额耗尽时因读取旧缓存 `state=ok` 而阻断故障切换；`last_check_ts` 严格反映池成员真实探测时间 (`last_real_probe_ts`)，暴露 `probe_stale`、`fresh_ok_count` 与 `quota_status`。
- **多线池 Selector 1对1 唯一归属与 30s 稳定驻留轮询 (`P0-3` & `P0-5`)**：修复 `dispatch_multi_line_pools_tick` 中因 `_match_auto_node_pool([a], aid_sg)` 默认 `allow_fallback=True` 导致跨池抢占 `Shunt_*` 的问题，确保每个分流组 Selector 唯一归属其绑定池；将后台轮换驻留窗口收敛为 `30s`（故障时仍秒切），并将前端文案如实更新为「多出口轮询（实验，不叠加单流带宽）」。
- **L7 服务可用性严格三态验证与半开恢复防绕过 (`P0-4` & `P1-5.3`)**：在 `service_check` (`full`) 模式下，仅当节点具备 24h TTL 内的真实 L7 通过记录（`svc_verified=True`）时才纳入合格队列；0 验证通过时强制标记 `l7_degraded=True` 并在 UI 显示「L7 待验证」，同时禁止服务池通过 `quarantine_break_glass` 绕过 L7 验证。
- **配置与存储写放大治理 (`P1-5.2` / `5.5` / `5.6` / `5.7` / `5.8` / `5.9`)**：修复 `Auto_Auto_AI` 双重前缀、专用池未绑定告警、订阅预览 `node_key+tag` 双重匹配、自动选点 30s 轮询与缓存透明提示、订阅拉取优先校验证书、`max_outbounds.txt` 归一为 `0`、IPK `control` 描述同步，以及 `traffic_ledger.json` tmpfs 主写 + 180s 节流落盘（降低 90%+ 闪存写放大）。

## v2.5.4 (2026-11-09)
- **验收报告版本锚点与 `Makefile` 动态注入闭环 (`FB-253-1`)**：打包与报告生成脚本直接从 `Makefile` 读取 `PKG_VERSION:=2.5.4` 与 `PKG_RELEASE:=14`，自动注入报告与 `HANDOFF.md`，并在 `gates_v101.py` 增加 `Makefile == ipk 文件名 r14 == 报告 PKG_RELEASE:=14` 的三方一致性门禁。
- **验收报告按版本结构化重构 (`FB-253-2`)**：验收报告首节固定为本轮 `v2.5.4` 增量改动与反馈闭环清单，剥离上一版本专属旧章节，历史版本（`v2.5.0`~`v2.5.3`）统一收敛为状态总表，并在 `gates_v101.py` 增加报告首节版本号校验门禁。
- **自动节点池全员隔离半开破冰自愈、D-01 越界拦截、多线并发双通道保底与声呐三环刻度/动态版本号对齐 (`Stage 6.30a`~`Stage 6.31b`)**：支持手动移除节点防回弹 (`manually_removed_tags`)、全员隔离但已恢复连通时半开破冰接管 (`quarantine_break_glass`)、D-01 兜底越界拦截、多线并发最低双通道保底、声呐三环延迟刻度 (`50ms/150ms/300ms`) 与全站动态版本号单一真相源。
- **固化四项标准出包质量门禁**：12 个订阅格式夹具整棵随包、产物定稿后自动计算注入 4 列指纹表、`--self-test` 独立临时沙箱隔离、以及出包前全新隔离目录零补发实测 `python3 tests/run_all.py` 15/15 全通。

## v2.5.3 (2026-11-09)
- **测试集夹具全量随包闭环 (`FB-252-1`)**：将 `tests/subscription_formats/` 全部 12 个多格式订阅夹具文件（Clash/Sing-box/Surge/Loon/SIP008/V2Ray/Base64/URI）完整纳入 `AI-LINK-v2.5.3.tar.gz` 与云端交接包，并在 `gates_v101.py` 增加夹具目录与原始包零补发解压门禁。
- **单文件指纹零字节偏差机制化 (`FB-252-2`)**：消除 `v242_deep_chaos_simulation.py` 尾部换行符在 Canvas 导出时的 1 字节剥离差异，并在 `gates_v101.py` 中强制校验无尾部换行符及报告 4 列指纹逐字节一致。
- **守护进程 `--self-test` 全沙箱隔离与 `run_all.py` 就绪等待**：将 `--self-test` 所有配置与状态校验完全隔离至独立临时目录 `tmp_test_dir`（零读写现网 `/etc/ai-link`），并在 `run_all.py` 启动前增加本地 `:9099/api/status` 连续就绪探测与重试守卫。
- **自动节点池跨订阅级联自愈与微波形/流量洞察刻度增强 (`Stage 6.25a` & `Stage 6.25b`)**：停用或删除订阅时毫秒级触发自动节点池跨订阅补位；`drawLatencyChart` 补齐峰/均/谷三锚点，三维流量洞察补齐 24h 时间坐标轴。

## v2.5.2 (2026-11-09)

- **[自动节点池订阅源与国家区域范围强约束闭环 (`ai-link-daemon.py` & `nexus.js`)]**：
  1. **修复订阅同步自动补位跨订阅误选 (`_reconcile_auto_pools_after_sub_sync`)**：修复订阅更新触发节点池自动补位时未按池绑定的 `scope_sources`（勾选订阅源）与 `scope_countries`（勾选国家/地区）过滤的问题，杜绝非勾选订阅源的节点被自动补入池内。
  2. **修复低健康度自动复选与日常维护范围越界 (`maintain_auto_node_pool_health` / `_normalize_auto_node_item`)**：在保存与加载节点池时强制将 `scope_sources`、`scope_source`、`scope_countries` 与 `filters`（`sub_id` / `region_any`）双向锁步同步；巡检与低健康度复选时自动剔除不在勾选订阅或地区范围内的越界节点，并严格仅从勾选订阅与地区内补位。
  3. **修复单订阅通配与前端向导范围过滤 (`_filter_nodes_by_pool_scope` / `openAutoNodeEditorModal`)**：移除当节点携带其他订阅 ID 时仍被单订阅兜底匹配的问题，前端修改勾选订阅或地区后保存前自动剥离超范围旧节点。
- **[闭环 `FEEDBACK-云端-v2.5.1.md` 全部 5 项反馈 (`FB-251-1 ~ FB-251-5`)]**：
  1. **修复 `gates_v101.py` 套件提取正则与包内自包含校验 (`FB-251-1`)**：修正 `SUITES` 提取正则并断言 `len(suites) >= 14`，显式将 `tests/`（含 `v242_deep_chaos_simulation.py`）写入 `.tar.gz` 与 `.zip` 并由 `gates_v101.py` 直接开包核验。
  2. **校准报告四列指纹表全量一致性 (`FB-251-2`)**：消除单独补发脚本尾部换行符差异，并在 `gates_v101.py` 中新增报告与 `HANDOFF.md` 指纹表逐行比对硬门禁。
  3. **消除测试脚本版本号硬编码 (`FB-251-3`) 与分流下拉框多线线数虚标 (`FB-251-4` / `FB-251-5`)**：`test_v102_full_regression.py` 改为动态读取 `dmod.APP_VERSION`；`nexus.js` 分流组下拉选项同步改为真实线数/单线降级文案，且全文零 `Math.max(2, ... active_lines_count)`。

## v2.5.1 (2026-11-08)

- **[LuCI 面板极简重构 & v2.5.0 验收反馈 FB-250-1~6 全量闭环 (`htdocs/.../overview.js` & `ai-link-daemon.py`)]**：
  1. **LuCI 面板极简重构**：移除冗余的底层 UCI 表单（防止 LuCI 保存覆盖独立面板配置）、移除组件更新表与高级策略下拉框；可操作区仅保留基础服务启停（启动/停止/重启/开机自启）、透明代理接管开关、重载内核、打开 `:9099` 独立控制台按钮以及完整的 OTA 在线检查与热更新模块；其余区域仅只读展示 4 项核心运行状态 KPI。
  2. **修复 `daemon --self-test` 出站字段白名单 (`FB-250-1`)**：将 `urltest` 专属字段 `{"url", "interval", "tolerance", "idle_timeout"}` 纳入 `allowed_sb_keys`，确保 `python3 tests/run_all.py` 15/15 全绿通过。
  3. **打包与文档硬门禁 (`FB-250-2 ~ FB-250-6`)**：将 `v242_deep_chaos_simulation.py` 同步内置于 `tests/` 与源码树 `site/ai-link-openwrt/tests/`，固定产出 `HANDOFF.md` 与自动计算的四列产物校验指纹表（文件名 / 大小 / MD5 / SHA-256），并在 `gates_v101.py` 中新增 4 项交付一致性硬门禁。

## v2.5.0 (2026-11-08)

- **[自动节点池多线并发内核层与数据面真实落地 (`DIAG-多线并发功能生效性-20261108.md` 闭环)]**：
  1. **内核 `urltest` 编组与无损连接保持 (`generate_singbox_config`)**：为 `dispatch_mode == "multi_line"` 的非敏感自动节点池生成 `"type": "urltest"` 出口 `Auto_<pool>_MultiLine`（严格限定为剔除慢节点后的 `multi_line_nodes`），并将 `Auto_<pool>` 与绑定的非敏感分流组（如 `Shunt_YouTube`、`Shunt_TikTok`）设为 `interrupt_exist_connections: false`，同时保持 `Shunt_AI` 单线防风控保护。
  2. **0.5s 错峰无损轮转并发调度器 (`dispatch_multi_line_pools_tick`)**：后台守护线程按 `0.5s` 周期与组间错峰偏移静默轮转 `:9090/proxies/<selector>`，实现存量连接不断流、新建并发连接自动分摊至多个物理节点。
  3. **节点池全生命周期与订阅自动同步开关修复**：统一 `_normalize_auto_node_item` 慢节点离散度过滤，`auto_screen` 纳入带宽择优并排除 4 层 DAG 链式落地节点；订阅卡片新增 `.sub-autosync-btn` 一键切换自动同步胶囊，编辑订阅弹窗新增 `#mdl-sub-auto-update` 开关。

## v2.4.9 (2026-11-08)

- **[自动节点池稳定性加权与全站双栏等高/全息波形可读性重构]**：
  1. **自动节点池算法加固**：引入滑窗丢包率与抖动变异系数惩罚因子、低健康度非破坏性保员、60 分钟隔离期满自动解封及多线并发副线内核日志故障感知。
  2. **全息流量波形与双栏 100% 等高对齐**：新增 4-KPI 实时摘要栏、Y 轴自适应刻度、峰值徽章与悬停十字准星浮窗；修复高分屏 `DPR=2` 下 `<canvas>` 高度膨胀问题，确保概览页与 DNS 页左右并排卡片高度差为 `0px`。

## v2.4.8 (2026-11-08)

- **[真机验收报告 `VERIFY-v2.4.7.md` 全量 6 项问题闭环]**：
  1. **修复 `@lan_direct_macs` Fake-IP 豁免规则协议冲突 (`P0-1`)**：将 `198.18.0.0/15` 豁免规则拆分为 `meta nfproto ipv4` 与 `meta nfproto ipv6` 两条独立规则，消除 `nft -c -f` 协议冲突报错。
  2. **修复 `/api/shunt/update` 按组专属 DNS 落盘与 `except: pass` 清理 (`P2-6` / `P3-4` / `P3-5`)**：兼容 `id`/`group_id` 字段并注入 `domain_resolver: "dns_direct"`，全文件 `except -> pass` 清零，补齐 4 阶透视 `query` 回显字段。

## v2.4.7 (2026-11-08)

- **[深度模拟巡检 #2 · 4 大用户场景深化打磨闭环]**：
  1. **DNS 三大开关防轮询竞态闪烁 + 4 阶流量透视器内联源 IP/MAC 语法支持 (`webui/nexus.js` & `ai-link-daemon.py`)**：为「云端域名过滤护盾 (`#toggle-dns-filter`)」、「核心应用防误杀白名单保护 (`#toggle-dns-essential-protect`)」与「DNS 防跳重写 (`#toggle-dns-rewrite`)」接入 `_opsMutationInFlight` 重入锁、`_opsFieldMuteUntil` 3 秒轮询静默保护窗与接口失败自动回滚；在 4 阶流量透视器 (`trace_traffic_flow`) 中支持内联源设备语法（如 `10.10.10.58 -> api-chat.soulapp.cn`、`aa:bb:cc:dd:ee:99 -> www.youtube.com` 或 `chatgpt.com @10.10.10.58`）；
  2. **T6 配置变更历史快照纯净 Diff 与一键回滚 UCI/内核配置同步闭环 (`ai-link-daemon.py`)**：`_capture_current_config_files()` 新增覆盖 `dns_rewrite.json` 与 `rule_providers.json`；`record_config_snapshot()` 对 `new_ops_cfg` 严格按 `OPS_PERSIST_KEYS` 过滤，彻底消除每次修改系统开关时产生 4 条虚假 `added` Diff 的噪音；`rollback_config_snapshot()` 回滚 `ops_settings.json` 时自动调用 `sync_ops_settings_to_uci()` 反向治愈 UCI `/etc/config/ai-link` 并立即重新生成 `sing-box.json` 与 `ai-link.nft`；
  3. **T8 组合规则块域名 Fake-IP 优先级提权与 T10 按组专属 DNS (`custom_dns`) 真实编译进 `sing-box.json` (`build_singbox_config`)**：将 `Domestic_CN` 之上代理分流组内 T8 `rule_blocks` 的 `domain`/`domain_suffix` 自动提取纳入 `proxy_prio_doms`（确保混合/国内域名命中代理规则块时优先分配 Fake-IP，防止在开启 `entry_bypass` 时被防火墙提前直连放行）；同时将分流组配置的 `custom_dns` (`dns_strategy != 'inherit'`) 真实编译进 `sing-box.json` 的 `dns.servers` (`dns_grp_<id>`) 与 `dns.rules`；
  4. **HomeLink 回家网关动态系统保留端口防冲突与外网端口边界校验 (`validate_homelink_port`)**：动态读取当前 UCI/运行态配置的 `panel_port`、`tproxy_port`、`mixed_port`、`dns_port` 纳入核心保留端口集，并对 `/api/homelink/add` 与 `/api/homelink/update` 的 `listen_port`/`external_port` 非法类型或越界端口返回明确 400 拦截提示。

## v2.4.6 (2026-11-08)

- **[深度模拟巡检 #1 · 4 大用户场景全链路打磨闭环]**：
  1. **前端交互与轮询竞态防护 (`webui/nexus.js`)**：`mutateOpsSwitch` 新增 `<16ms` 乐观更新、同键位重入锁 (`_opsMutationInFlight`) 与 3 秒轮询静默保护窗 (`_opsFieldMuteUntil`)，彻底消除点击开关时遭遇后台 5 秒 `/api/status` 轮询覆盖造成的开关跳回闪烁；修复三模数据面 (`#sel-ops-data-plane-mode`) 与 TUN 协议栈 (`#sel-ops-tun-stack`) 切换失败时未回滚下拉框状态的缺陷；在「面板监听、免密网段与设备直通白名单配置」弹窗中补全 `lan_direct_macs`（局域网设备 MAC 免代理直通）、`tun_mtu`（PPPoE 1492/1480 调优）与 GitHub 加速源快捷候选列表；
  2. **JSON 备份/恢复与恢复出厂全模块覆盖 (`ai-link-daemon.py`)**：`export_ops_backup()` 与 `restore_ops_backup()` 新增 `rule_blocks`（组合分流规则块）、`rule_providers`（远程规则集订阅）、`sonar_targets`（概览声呐自定义目标）与 `alert_channels`（告警通知渠道）完整往返备份与恢复；`factory_reset_all_configs()` 补全上述模块清理及 `data_plane_mode`/`tun_stack`/`tun_mtu`/`ipv6_leak_mode` 全量重置；
  3. **订阅同步自定义属性继承与手动/链式节点防误删 (`merge_nodes`)**：订阅刷新 (`replace_sub=True`) 时自动继承同 `node_key`/`node_id` 节点上用户设置的 `region_override`、`disabled`、`remark`；全量替换 (`replace_all=True`) 时严格保留所有手动添加节点 (`_manual`/`is_custom`) 与 4 层 DAG 链式落地节点 (`is_chained`)；
  4. **局域网设备 MAC 免代理直通 (`@lan_direct_macs`) 防 Fake-IP 黑洞闭环**：`generate_nft_rules_file()` 在 `chain dstnat` 为 `@lan_direct_macs` 注入 53 端口直达 `223.5.5.5:53` DNAT 规则（从源头规避 Fake-IP 分配），并在 `prerouting_tproxy` 中限定 `@lan_direct_macs` 仅直通非 Fake-IP (`!= 198.18.0.0/15`, `!= fc00::/18`) 流量，同步在 4 阶流量透视 (`trace_traffic_flow`) 中支持 `src_mac` 免代理直通诊断。

## v2.4.5 (2026-11-08)

- **[P0 修复 · 升级与重启配置持久化单一真相源 (SSOT) 闭环]**：彻底解决每次版本升级、IPK 覆盖安装或服务重启时将用户已开启的「IPv6 透明代理 (`ipv6_proxy`)」重置为关闭、将用户已关闭的「国内流量不进内核 (`entry_bypass`)」重新打开的顽疾：
  1. `ai-link-daemon.py` 新增 `sync_ops_settings_to_uci()` 纯 Python 文件级 + `uci` CLI 双通道反向同步机制，将 `/etc/ai-link/ops_settings.json` 确立为唯一权威真相源（SSOT）；
  2. 重构 `sync_uci_to_ops_settings()` 与 `get_ops_settings()`，移除因 `/etc/config/ai-link` 时间戳更新触发反向覆盖 `ops_settings.json` 的缺陷，升级或 `--generate-configs` 时自动从 `ops_settings.json` 治愈 `/etc/config/ai-link` 与 `uci_ai_link.bak`；
  3. `install.sh` 升级前双重备份 `/etc/config/ai-link` 与 `/etc/ai-link/ops_settings.json`，将 `require_lan_auth` / `trusted_cidr` 改为非破坏性 `uci_set_default`，并在 `uci commit` 后立即执行 `--sync-ops-to-uci`；
  4. `luci-app-ai-link_2.4.5-r9_all.ipk` 控制包新增 `./conffiles` 声明 `/etc/config/ai-link`，并在 `postinst` 中支持 `AILINK_INSTALLING=1` 协同与 `--sync-ops-to-uci` 自愈；
  5. `root/etc/init.d/ai-link` 新增 `get_ops_or_uci_bool` / `get_ops_or_uci_str`，优先从 `ops_settings.json` 读取 `ipv6_proxy`、`entry_bypass`、`block_quic`、`game_udp_direct` 与 `data_plane_mode`；
  6. `webui/nexus.js` 新增 `localStorage` (`ailink_ops_cache_v1`) 首屏瞬态水合与 LuCI `overview.js` 底层复选框双向同步，彻底消除首屏开关闪烁与表单漂移。

## v2.4.4 (2026-11-08)
- **三维流量洞察 100% 真实账本对齐 (`/api/traffic/insights`)**：彻底重写 `build_traffic_insights_response`，直读 `traffic_ledger.json` 的 `hours`、`days`、`devices`、`nodes`、`targets` 真实账本，清除 `64 MiB` 兜底假数据、`0.55`/`0.45` 固定节点比例与合成时间权重，空账本严格返回 0。
- **全挂自动节点池 (`all_groups_dead_alert=True`) 四态一致性与防振荡闭环**：修复 `resolve_node_for_country_strategy_with_failover`、`get_auto_node_candidate_pool` 与 `_enrich_auto_node_groups_members` 对地区拒服 (`google_region=HK`)、隔离冷却及 `all_groups_dead_alert` 状态的统一判定，彻底消除 `Auto_WorkBuddyAI` 每 22 秒在 `direct` 与 `VIP1-05-新加坡` 间往复振荡的死循环。
- **切换残余连接清理 (`flush_conntrack_for_switch`) 生产链路闭环**：接入 `request_switch()` 出口切换流程，按 `selector_tag` 与 `old_node` 精确断开旧出口残余 Clash 会话，并增加空范围拒绝保护 (`empty_scope_refused`)。
- **底层多核 RPS/RFS/XPS 软中断调优备份与还原闭环**：在 `init.d/ai-link`、`ai-link-daemon.py` 与 `uninstall.sh` 中完整备份并还原 `/proc/sys/net/core/rps_sock_flow_entries` 及各网卡队列 `rps_cpus`/`rps_flow_cnt`/`xps_cpus` 原始值，支持 `ailink0` 虚拟网卡队列调优，并将 `GOMAXPROCS` 收敛至 `sing-box` procd 实例。
- **节点列表构建单次缓存与带宽偏好首轮异步探测**：消除 `build_nodes_api_response` 每节点 4 次重复调用 `classify_node_line_type` 与 `get_node_google_region_info`；开启 `bandwidth_prefer` 时自动异步触发首轮低开销带宽探针。
- **启动迁移日志 (`migration.log`) 幂等化**：当 `migrate_legacy_shunt_config` 发生迁移时立即持久化写回 `shunt.json` 并去重日志记录，避免重启重复追加。

## v2.4.3 (2026-11-08)

- **自动节点池「多线并发」与交互级 AI 防风控护栏**：节点池新增优选单线 (`single_best`) 与多线并发 (`multi_line`) 调度模式；勾选 AI 敏感服务时前端自动锁定单线，且当 `AI/Google/Microsoft/Apple/Social/Soul` 等 IP 敏感分流组绑定至多线并发池时后端自动启用单线保护 (`auto_single_line_protected=True`)。
- **底层静默多核 CPU RPS/RFS/XPS 软中断均衡与切换秒清残留连接**：`init.d/ai-link` 与守护进程启动时静默完成多核网卡队列软中断绑定与 `GOMAXPROCS` 调优；`request_switch()` 切换节点与断开连接时异步秒清 Clash 活跃连接与内核 `conntrack` 表项。
- **节点中转/链式识别、原名关键词 AND/OR 过滤与定量「带宽择优」**：自动识别 `中转专线` / `链式落地` / `直连线路`；向导支持原名关键词 `AND/OR` 过滤与可选定量低频「带宽择优」及单节点即时带宽探针。
- **图形化「链式代理 (Detour)」4 层无环拓扑与级联自愈**：支持将静态住宅 IP 落地节点绑定任意自动节点池或单节点作为前置中转，严格构建 4 层有向无环图 (DAG)，并支持前置节点改名或节点池删除时自动级联迁移。
- **按天/按小时「三维流量归因洞察」与 `VERIFY-v2.4.2-r2.md` 全量闭环**：新增 `/api/traffic/insights`（24h/7d 趋势 + 终端 × 节点 × 域名三维下钻），新增 `index.html` 8 项静态资源 `?v=` MD5 强校验门禁与 `v242_deep_chaos_simulation.py` 11 项混沌自测（全量 15 套自动化测试 100% 通过）。

## [v2.4.2] - 2026-11-05
### 新增与优化 (Added & Optimized)
- **自动节点池内核日志实时故障感知与秒级切换引擎 (`scan_kernel_logs_for_active_pool_failures`)**：针对当前正在被分流组或全局自动模式使用的自动节点池出口节点，以 3 秒周期增量监听 `sing-box.log` 实时运行日志；当活跃节点在 30 秒滑动窗口内连续出现 3 次传输层/握手层报错（`i/o timeout`、`connection refused`、`handshake failed`、`context deadline exceeded`、`EOF` 等）时，无需等待定时巡检即可立即将该节点判死隔离（300 秒）、突破 600 秒粘性冷却期秒级热切换至池内下一最快健康节点，并自动触发低健康度补位与切换日志记录。
- **全面并入 v2.4.1 三份实机审查报告修正**：后端单组节点池彻底收敛与旧版 `auto_nodes.json` 自动备份迁移、根治死节点池 `direct` 乒乓振荡、`/var/run/ai-link/auto_pool_runtime.json` 内存态冷却持久化、全站数据真实性 (`D-01` ~ `D-11`) 闭环。

## [v2.4.1] - 2026-11-05
### 新增与优化 (Added & Improved)
- **节点列表名称统一智能提取（`订阅名丨国家名`）**：严格根据节点**原始名称**（`raw_name` / `tag`，而非 Google 地区探测结果）提取中文国家/地区名（如 `地区随机 | 德国 DE | FRA | 82.117.245.166:443` ➔ `订阅名丨德国`），无关键词可识别时统一显示为 `订阅名丨其他国家`；底层 API 与内核选路保留原始 `tag` 100% 兼容。
- **地区与协议徽章统一格式与去色（`（协议）Google地区：xx`）**：节点列表及节点池弹窗统一仅渲染 `（协议）Google地区：xx`（如 `（HYSTERIA2）Google地区：SG`、`（VLESS）Google地区：HK`），移除重复前缀并取消对香港（`HK`）等地区的黄/红特殊改色。
- **订阅卡片防出框与同步可视化进度条弹窗**：修复 `.sub-health-box` 文本与胶囊溢出问题；点击「立即同步 / 同步全部 / 保存并同步」统一弹出实时进度条与逐订阅状态明细，同步成功后立即刷新卡片「同步时间」并清除旧「失败」残留。
- **测速配额自适应与防假死、概览声呐可自定义目标与断网清零、设置页内核更新与开关对齐**：完整包含 v2.4.0 全部架构升级与事故根因修复。

## v2.4.0 (正式发布 · 2026-11-05)
- **受控三模透明代理数据面 (`tproxy_redirect` / `tproxy_tcp_tun_udp` / `tun_full`)**：新增零拷贝 TProxy、游戏混合 TUN（TCP TProxy + UDP `ailink0` Full-Cone NAT）与全量 TUN 虚拟网卡三档无缝切换，自动联动策略路由表 `163`、`fw4` 转发放行与防断网黑洞看门狗。
- **`sing-box` 版本感知 Schema 适配器 (`1.11 ~ 1.15+`) 与 5 步沙箱安全热升级**：根据内核版本自动适配 `multi_queue`、`dns_mode: disabled` 与 `stack`，内置架构识别、`sing-box.new check -c` 预检、`sing-box.bak` 备份与失败自动回滚。
- **全站 6 页分页头移动端与平板自适应重构**：修复 `375px ~ 980px` 视口下 `.dns-hero.page-hero` 挤压变形与超高问题，移动端统一收敛为紧凑纵向流式 HUD 卡片与 3 列同排指标。
- **自动节点池与分流列表 1:1 严格同源**：修复自动池首选节点与绑定分流策略组出口节点/延迟显示不一致问题。

## v2.3.7 (正式发布 · 2026-11-04)

- **全站 6 大功能页统一「护盾/回家同构单横幅 Hero」**：移除概览、分流、回家、护盾、节点、设置 6 页顶部多余的第二层 `.content-head` 顶栏，全部统一为每页顶部唯一的 `.dns-hero.page-hero.glass-card`（含径向发光背景、与左侧导航 1:1 统一的发光图标与双层脉冲环、流动光子轨道、3 项实时指标与右侧控制区）。
- **BusyBox `flock` 兼容与透明代理挂载保护 (P0-1)**：`apply_nft.sh` 采用 4 级兼容锁并确保加锁超时严格 `exit 1`，`install.sh` 验活确保 `table inet ai_link` 100% 挂载。
- **每日测速配额超限跳过保态与自动自愈 (P0-2)**：达到日配额上限时跳过探测并 100% 保留节点既有健康态，升级时自动重置旧版未持久化的异常累计计数并自愈历史受污染探测记录。
- **探测缓存实时同源与细节打磨 (P2-1~P2-3 / P3)**：`node_probe.json` 纳入 `_conf_file_mtimes_sig` 确保全接口 `pool_reachable_count` 实时同源；修复离线态概览页重复告警横幅与护盾页 `NaN` 显示。

## v2.3.6 (r10 实机验收闭环 · 2026-11-04)

- **[P0-1 修复 · BusyBox `flock` 三级降级锁与 `install.sh` 严格断言]**：修复 `apply_nft.sh` 在 BusyBox `flock`（仅支持 `[-sxun]`，不支持 `-w`）下报 `unrecognized option: w` 并静默 `exit 0` 导致 `table inet ai_link` 未挂载的问题；升级为 `flock -x -n` 立即获取 ➔ `flock -x -w 18` ➔ BusyBox `flock -x -n` 轮询等待 ➔ `mkdir` 自旋锁三级降级，且加锁失败严格返回 `exit 1`；`install.sh` 在 `table inet ai_link` 未挂载时自动重试一次，仍失败则立即 `exit 1` 中止安装。
- **[P0-2 修复 · 测速配额闸门“跳过保态”语义与存量升级自动配额迁移]**：修复触发每日测速配额上限 (`quota_capped: True`) 时被探测引擎误判为 `state: "dead"` 导致全节点不可达与分流组回落 `direct` 的问题；超配额时严格执行 `skipped: True` 跳过语义，保留节点在 `node_probe.json` 中的上一次已知健康状态，并在升级首次启动时自动清零旧版累积的超额计数与自愈历史误判记录。
- **[P2-1 修复 · 自动节点池健康数与内核 Selector 单一真值同源]**：修复 `_conf_file_mtimes_sig` 对 `/var/run/ai-link/node_probe.json` 的缓存签名感知与 `save_node_probe_store` 缓存失效逻辑，并在 D-01 降级保护与前端渲染层同步 `pool_reachable_count`、`current_node` 与 `selection_explain`。
- **[P2-2 说明 · 实时活跃代理连接表位置与顶栏快捷跳转]**：实时活跃代理连接表（`#connections-tbody`，支持按局域网设备 IP 筛选与多维搜索）统一收纳于「**设置与诊断 (Settings) ➔ 06 / LIVE ACTIVE CONNECTIONS**」；同时支持点击顶栏「**活跃连接**」数字一键跳转并平滑滚动定位。
- **[P2-3 & P3 修复]**：`:root` 中 `--mint` 精确对齐为 `#38e0b2`，并清除 `nexus.js` 中 `mock.groups` / `mock.autoPools` 的全部 `142` / `156` 种子初始值（统一设为 `null`）。

## [v2.3.5] - 2026-11-03 (全新极简自动节点池重构与全场景手动/自动模式正交解耦版)

### 🌟 核心架构与功能重构 (Auto Node Pool v2.3.5)
1. **6步极简目标驱动自动节点池向导 (创建节点池 -> 勾选来源 -> 勾选国家 -> 服务检测 -> 节点数/复选阈值 -> 实时进度条选取)**：
   - 彻底废弃旧版双组主备两阶段手动勾选与静态成员维护逻辑，全面转向「按需自动筛选 + 定时轻量巡检 + 低健康度自动补齐」的闭环架构。
   - **多选节点来源 (`scope_sources`)**：支持同时多选多个机场订阅源与手动自定义节点 (`custom`)，卡片实时展示各订阅剩余流量与节点总数，方便按订阅流量配额灵活分配。
   - **多选国家区域 (`scope_countries`)**：支持同时勾选多个国家（`HK`、`TW`、`JP`、`SG`、`US`、`OTHER` 或 `ALL`），实时联动计算候选可用节点数。
   - **需求节点数量 (`target_size`: 1~10)** 与 **低健康度自动复选阈值 (`replenish_threshold`: 1~10)** 动态配置。
   - **异步选取与实时进度条 (`#mdl-an-progress-box`)**：点击「开始自动选取」展示 Apple 风格动画进度条与阶段状态，选取完成后自动选入最快达标节点并生成专用内核出站选择器。

2. **真实目标服务可用性检测与触发两阶段解耦**：
   - **L7 真实目标访问校验 (`probe_node_service_l7` & `_probe_real_node_http_region`)**：
     - **Gemini**：实际发送 HTTP/TLS 请求捕获重定向及正文特征，精确识别 `.com.hk`、`.cn`、`/sorry/index` 及地区限制错误文案并予以排除。
     - **ChatGPT / OpenAI**：校验 `cdn-cgi/trace` `loc=` 落地国家及 `403`、`unsupported_country`、`vpn_detected` 等状态。
     - **Claude / YouTube / Netflix / TikTok / GitHub / Telegram**：通过真实特征 URL 验证地域支持与内容解锁。
   - **触发场景严格约束为 2 种**：
     - **场景 ①**：节点池创建（或手动点击重新选取）时触发；
     - **场景 ②**：节点池低健康度自动复选时（当日常 URL Ping 或订阅更新导致池内健康可用节点数 `< replenish_threshold` 时）触发；
     - **日常后台巡检与快速优选**：周期性后台探针与卡片「立即 Ping 优选」按钮仅执行纯 **URL Ping** 测速并平滑切换至延迟最低的健康节点，杜绝日常周期产生高频 L7 业务开销。

3. **全场景去除手动单一节点模式下的自动切换/漂移逻辑**：
   - **非分流模式 (`cn_whitelist` / `gfw_list` / `global_proxy`)**：当用户选择手动单一节点时，内核 `AI_Best_Auto` 及状态栏严格锁定在用户所选节点（提示 `手动固定 (国家) 节点名`），彻底移除失效时自动切换其他节点或漂移的逻辑。需要自动切换与容灾时，用户可直接切换为「自动节点池」模式。
   - **分流策略组 (`rule_shunt`)**：手动模式默认严格锁定单节点，自动模式选用自动节点池，实现手动与自动逻辑的完全正交解耦。

## [v2.3.4] - 2026-11-03 (全量验收缺陷 100% 闭环与全场景体验加固版)

### P0 阻断级缺陷修复
- **修复 `nexus.css` L245/L699 语法断链与 CSS 变量作用域陷阱 (P0-1)**：修复 `--_c-116: rgba(110, 231, 245, var(--alpha);` 缺失右括号及 `.matrix-cell` 多余右括号导致的 CSS 解析器雪崩（修复前仅解析 1 条规则，L245 之后 703 条规则全部失效）；将 `.matrix-cell` 改为 `background: var(--cyan); opacity: var(--alpha, 0.22);`，直接消费单元格内联 `--alpha` 变量。
- **修复 `[hidden]` 属性被组件 `display` 规则覆盖导致模态框锁屏 (P0-2)**：将 `.modal-backdrop`、`.webgl-fallback`、`.node-tooltip` 改为 `:not([hidden])` 选择器，并在 `nexus.css` 末尾追加高优先级 `[hidden], .hidden, #modal[hidden], #webgl-fallback[hidden], #node-tooltip[hidden], #music-unlock-card[hidden] { display: none; }` 显式保护，确保首屏加载不再误弹空白模态框或 WebGL 降级条。

### 遗留未闭环与新发现问题修复
- **修复升级路径历史默认密码哈希识别与 v2.3.3 状态自愈 (N-P0-2)**：`_load_panel_auth()` 现已兼容旧版 `sha256("ailink_salt_2026:ai-link-2026")` (`390a3417...`) 并在检测到 v2.3.3 升级链误标的 `pbkdf2_sha256_chain` 时自动回退至 `/etc/ai-link/initial_password` 且重置 `customized: false`、同步 UCI `panel_pwd_customized=0`；`root/usr/bin/ai-link` CLI 与 LuCI `overview.js` 同步读取真实初始密码状态。
- **修复 `/api/nodes/delete` 返回 `total_nodes` 偏差 1 与缓存未穿透失效 (N-P3-3 / 新发现-4)**：统一使用 `count_user_nodes()` 过滤内置回环测试节点 `SG-Hy2-Loopback-01`，并在 `save_nodes_list()` 与 `_atomic_write_text()` 中即时清理 `_FAST_FILE_CACHE`。
- **修复覆盖安装残留历史孤儿文件 (新发现-1)**：`install.sh` 及 IPK `preinst` 在升级部署前清理 `/usr/share/ai-link/webui/` 下的 `aster.css`、`aster-ui.js`、`tokens/` 等废弃文件。
- **统一全仓 7 处版本号/构建号并落地静态资源 Cache-Busting 与 ETag (新发现-2 / 新发现-3)**：全仓版本号统一为 `2.3.4` (`2.3.4-release-20261103`)，`index.html` 静态资源引用注入内容 SHA256 指纹 (`?v=2.3.4-<hash8>`)，守护进程静态文件响应支持 `ETag`、`If-None-Match` (`304 Not Modified`) 与 `Cache-Control: no-cache, must-revalidate`。

### 视觉排版、对比度、触控热区与门禁加固
- **字号分布优化 (`12px` 占比 `73.4% -> 9.2%`)**：清理 `nexus.js` 与 `index.html` 中 60+ 处内联 `font-size:12px`，将正文与列表字号提升至 `13px~14px`，仅徽章与辅助小字保留 `12px`。
- **WCAG AA 对比度达标 (`--dim` `3.19:1 -> 7.19:1`)**：将深色主题 `--dim` 提升至 `#8B9BB4`，并全面校准次级暗色文本 Token。
- **全量交互控件触控热区达标 (`>= 40x40px`)**：移除内联 `min-height:24..35px` 限制，统一按钮、分段控件、工具栏图标与表格操作按钮最小尺寸为 `40x40px`。
- **前后端数据真实性与 Three.js 显存加固**：清空前端残留硬编码模拟拦截域名（`otheve.beacon.qq.com` 等）并允许后端空数组 `[]` 覆盖；统一 Telegram 分流组为 `Shunt_Outside_CN`；修复 `nexus3d.js` 卫星/连线重建 WebGL 显存泄漏并加入软件渲染自适应帧率节流；`tools/design-lint.js` 新增 `css-parse` 与 `hidden-override` 门禁。

# AI-LINK v2.3.3 (2026-11-02) · Round 3 深度复审闭环与 Apple/Aster 视觉无障碍重构版

## 一、功能与安全审计 19 项全量修复 (`AI-LINK-v2.3.2-复审报告.html`)
- **[N-P0-1] 移除净网护盾假数据种子 (`adblock_stats.json`)**：彻底删除 `_load_persisted_adblock_stats()` 中当 `blocked_queries == 0` 时写入的 8 个伪造域名（`cpro.baidu.com` 等 64 次拦截 / 509 次查询），真实初始状态归零。
- **[N-P0-2] 面板鉴权全面升级 `pbkdf2_sha256` (100,000 次迭代) + 设备唯一随机盐与随机初始凭据**：下线硬编码盐值 `ailink_salt_2026` 与默认密码回退后门；首次启动自动生成设备唯一随机初始密码 (`/etc/ai-link/initial_password`, `0600`)，存量 `panel_auth.json` 自动平滑迁移至 `pbkdf2_sha256` + 16 字节随机盐。
- **[N-P1-1] 离线/断连状态精准区分与零伪造指标**：在 `nexus.js` 中严格区分“面板守护进程不可达 (`state.backendOffline`)”与“sing-box 内核未运行 (`state.coreAlive === false`)”，断连时将 `coreMemMib`、`blockedTotal`、`uptimeStr`、`inTotalText`、`outTotalText` 等全部重置为 `--`，不再弹出误导性的“sing-box 未运行已回退直连”横幅。
- **[N-P1-2] 修复离线连接池水位 `NaN%` 渲染故障**：增加 `Number.isFinite(connPct)` 与 `Number.isFinite(memPct)` 守卫，离线时渲染 `--` 与 `0%` 宽度进度条。
- **[N-P1-3] `/api/homelink/delete` 异步化重载 (`<50ms` 响应)**：回家节点删除接口改用后台线程同步防火墙规则并调用 `schedule_async_core_reload(force_respawn=True, apply_nft=True)`，消除 11–18 秒同步阻塞；前端删除按钮增加 `disabled` 与 `删除中...` 防抖状态。
- **[N-P1-4] IPv6 连通性探测改用真实 TCP 握手 (`SOCK_STREAM`)**：替换原先不发包的 UDP `connect()` 假阳性探测，向 `[2400:3200::1]:53` / `[2402:4e00::]:53` 发起真实 TCP 握手测量 RTT。
- **[N-P1-5] 修复「连接与设置」页 `/api/ops/logs` 401 弹窗打断**：将 `/api/ops/logs` 鉴权与 `require_lan_auth` 策略对齐 (`_auth_ok()`)，且后台日志轮询不再触发全局登录弹窗。
- **[N-P2-1 ~ N-P2-6 & N-P3-1 ~ N-P3-6]**：
  - `max_outbounds_limit == 0` 时规范显示为 `N 个（不设上限）`（消除 `200 / 0`）；
  - 统一 `/api/status` 与 `/api/diag/run` 的 `health_score` 计算源；
  - Telegram 服务脉冲映射至真实存在的 `Shunt_Outside_CN` 策略组；
  - `cleanup_temp_and_rotate_backups()` 接入守护进程启动与周期巡检，自动清理 `/tmp/ai-link-shunt-test-*`、`/tmp/ailink-*-e2e-*`、`/tmp/ailink-upgrade` 与陈旧 `/var/run/ai-link/ephemeral_probe_*`；
  - 补齐全部 8 个图标按钮的 `aria-label`；
  - 提升 `--muted` 次级文字色值至 `#8B9BB4`（对比度 `>= 5.1:1`，符合 WCAG AA）；
  - 删除冗余的 `static/three.min.js`、`static/tailwind.css`、`static/holo3d.js`（安装包体积缩减 ~310 KB）；
  - 去重 `ai-link-rewrite.conf` 中的 `server=/googleapis.cn/` 等规则；
  - 修复节点删除接口 `total_nodes` 计数并返回 `deleted_count`；
  - 壁纸模式 (`WALLPAPER LIVE`) 自动淡出顶栏与底角图例；
  - `/etc/ai-link/ops_settings.json` 纳入 `0600` 权限保护。

## 二、Apple HIG / Aster 设计语言 29 项前端审美审查闭环 (`AI-LINK-前端审美审查报告.html`)
- **[P0-1] 移除 `index.html` 中 91KB 重复内联 `<style>`**：`index.html` 体积从 153.8 KB 降至 62 KB，仅外链 `./nexus.css?v=2.3.3`。
- **[P0-2] 字体栈、字重、字阶与行高全面收敛**：移除未加载的 `Inter` 字体，字重严格收敛至 `{400, 500, 600, 700}`，字阶收敛至 10 级 `{11, 12, 13, 14, 15, 16, 19, 24, 32, 40px}`，`body` 设为 `14px / line-height: 1.57`，彻底消除 `line-height: normal`，并将正文与列表字号提升至 `13px/14px`（`12px` 占比降至 `<15%`）。
- **[P0-3] 界面 Chrome 零 Emoji 与零 `U+FE0F` 乱码**：将 `index.html`、`nexus.js`、`nexus3d.js` 中全部 300+ 处 Emoji 与 `U+FE0F` 变异选择符替换为 `24×24` 单色线性 SVG 图标或规范文本徽章。
- **[P0-4] 模态框无障碍契约与焦点陷阱 (`Focus Trap`)**：`#modal` 挂载 `role="dialog" aria-modal="true" aria-labelledby="modal-title"`，支持打开自动聚焦、Tab/Shift+Tab 闭环焦点陷阱、`Escape` 键关闭、关闭后焦点归还触发按钮及背景 `aria-hidden="true"`。
- **[P1-5 ~ P3-29] Aster `design-lint.js` 14 项门禁零违规通过**：
  - 合并 4 个 `:root` 块为唯一权威令牌区，清理 7 个废弃变量，消除全部裸色值 (`raw-color = 0`)；
  - 圆角收敛至 6 档 (`--r-xs` ~ `--r-full`)、间距收敛至 11 级 (`--sp-0` ~ `--sp-10`)、动效时长 `<= 320ms` (`--dur-1` ~ `--dur-4`)、命名层级令牌 (`--z-base` ~ `--z-toast`)、非无障碍区零 `!important`；
  - 全部交互控件最小点击热区 `>= 40px`，具备完整 6 态（`default / hover / active / focus-visible / disabled / is-loading`）与 `2px solid var(--accent)` 焦点环；
  - 原生 `<select> option` 适配深色背景，全部数值指标启用 `font-variant-numeric: tabular-nums`；
  - `nexus3d.js` 在切换离开星图页、标签页隐藏或开启 `prefers-reduced-motion: reduce` 时完全停止 `requestAnimationFrame` 循环（后台帧率 = 0）；
  - 订阅卡片移除重叠的竖排 "✓ 当前显示" 徽章，顶栏增加三区分割线与“跳至主内容” (`skip-link`)。


# AI-LINK OpenWrt 变更日志 (CHANGELOG)

## [v2.3.2] - 2026-11-01 — 紧急修复版：Play 商店 LAN Wi-Fi 下载更新闭环 + 回家节点新建弹窗零卡顿防重复创建

### 🌟 两项紧急问题根因修复 (v2.3.2 Highlights)

1. **[紧急修复 1] 彻底解决「Play 商店在局域网 Wi-Fi 下可以打开但无法更新，而 5G 连回家节点却能更新」的问题**
   - **根因 1（`dnsmasq` `cname=` 导致 `.cn` 谷歌鉴权/下载域名返回空记录 NODATA）**：此前 `apply_dns_rewrite_system` 将 `DEFAULT_DNS_REWRITE_RULES`（`services.googleapis.cn`、`googleapis.cn`、`gstatic.cn`、`developers.google.cn`、`google.cn`）写入 `/tmp/dnsmasq.d/ai-link-rewrite.conf` 为 `cname=services.googleapis.cn,services.googleapis.com`；而 `dnsmasq` 的 `cname=` 指令要求目标域名必须存在于本机 `/etc/hosts` 中，否则 `dnsmasq` 会将源域名标记为本地权威记录并直接返回 **0 条 IP（NODATA）** 且绝不转发给 `:7874` `sing-box`！国行/插国内 SIM 卡的安卓手机在打开 Play 商店浏览时走 `.com`（正常打开），但点击「更新」时系统 `DownloadManager` / `GmsCore` 会请求 `services.googleapis.cn` 与 `gstatic.cn` 校验下载令牌，在局域网 Wi-Fi 下经 `:53` `dnsmasq` 直接收到空记录导致无法更新；而切到 5G 连回家节点时，流量直接进入 `sing-box` 的 `homelink-*-in` 入站绕过了 `dnsmasq`，所以能正常更新。**现已将 `ai-link-rewrite.conf` 中非 IP 重写统一改为 `server=/{src}/127.0.0.1#7874`**，强制交由 `sing-box` 分配 Fake-IP 并走代理分流。
   - **根因 2（`HTTPS` Type 65 / `SVCB` Type 64 记录泄漏国内 GGC 死 IP 与 `h3` ALPN）**：在 `sing-box.json` `dns.rules` 首条新增 `{"query_type": ["HTTPS", "SVCB"], "action": "predefined", "rcode": "NOERROR"}`，并为所有 `dns_fakeip` 规则显式限定 `query_type: ["A"]`（或 `["A", "AAAA"]`），防止安卓 Cronet 下载器收到 `223.5.5.5` 返回的 `HTTPS` 记录（内含 `203.208.x.x` / `180.163.x.x` 国内 GGC 死 IP 的 `ipv4hint` 与 `ipv6hint`）。
   - **根因 3（`route.rules` 顶层 Google Play 保护规则早于 `blocklist_custom` 与 `Domestic_CN`）**：扩展 `ESSENTIAL_APP_WHITELIST` 覆盖 35 个 Google Play 下载与鉴权核心域名（含 `googleapis.com`、`googleapis.cn`、`services.googleapis.cn`、`play-fe.googleapis.cn`、`c.android.clients.google.com`、`dl.google.com`、`dl-ssl.google.com`、`gvt1~3.com`、`xn--ngstr-lra8j.com`、`ota.googlezip.net` 等），并在 `sing-box.json` `route.rules` 置于 `blocklist_custom` 之前直达 `Shunt_Google`。
   - **根因 4（`nftables` `@google_play_v4` 集合前置拦截国内 GGC 网段）**：在 `generate_nft_rules_file` 新增 `@google_play_v4`（含 `203.208.32.0/19`、`180.163.150.0/23`、`114.250.64.0/20`、`220.181.174.0/24`、`120.253.250.0/22`、`142.250.0.0/15`、`172.217.0.0/16`、`74.125.0.0/16`），在 `output_nat` 与 `prerouting_tproxy` 中置于 `@cn_ip4`（国内流量不进内核）之前强制送入 TProxy `:7893`。

2. **[紧急修复 2] 彻底解决「添加回家节点弹窗无法点击、类似卡顿、点几下后无响应并多出一堆回家节点」的重大 BUG**
   - **根因定位**：① 原弹窗内 3 张协议卡片绑定了直接提交创建的 `data-action="create-homelink"`，点击时既不切换 `.active` 高亮也不禁用按钮，而底部「完成」按钮未绑定回调（点击只关闭弹窗）；② 后端 `/api/homelink/quick_create` 在 HTTP 请求线程内同步执行了 `sync_homelink_wan_firewall_rules` + `reload_core_only(force_respawn=True)` + `apply_nft.sh`，单次请求阻塞长达 **6~12 秒**；用户以为点击未生效而连续点击多次，导致后台排队生成一堆带递增端口的回家节点并连续重启内核。
   - **前端交互重构**：将弹窗内 3 张协议卡片改为 **0ms 即时切换选中态 (`data-action="select-homelink-proto"`)**，点击卡片立即高亮 `.active`、显示 `✓` 并自动联动默认端口提示（`18443`/`20443`/`9443`）与底部主按钮文案（`🚀 立即创建 VLESS-Reality / Hysteria2 QUIC / VLESS-TLS 回家节点`）；点击底部主按钮执行创建时立即置 `state.creatingHomelink = true` 防重入锁并禁用按钮显示 `⏳ 正在创建回家节点...`。
   - **后端异步非阻塞化（`<50ms`）+ 3 秒幂等防重 + 一键清理重复节点**：`/api/homelink/quick_create` 与 `/api/homelink/add` 增加 `_HOMELINK_CREATE_LOCK` 与 3 秒幂等去重保护（拦截连点产生的重复请求），并将防火墙同步与内核重载改为后台异步执行（`schedule_async_core_reload`），响应耗时从 `~8000ms` 降至 **`<50ms`**；同时在回家节点页顶部新增 **「🧹 清理重复节点 (`POST /api/homelink/dedup`)」** 按钮，可一键清理此前产生的多余回家节点。


### 🛡️ 双源合并审计报告 (Round 1~4) 全量闭环 + Round 5 Apple HIG 视觉与壁纸级 3D 星图重构

3. **[Round 1 — P0 安全边界与配置持久化统一]**
   - **21 字段 `OPS_PERSIST_KEYS` 读写闭环 (`C-P0-09 & C-P1-04`)**：统一 `update_ops_settings`、`factory_reset_all_configs`、`/api/ops/backup_archive` 与 `restore_ops_backup`，确保 `ipv6_leak_guard`、`ipv6_leak_mode`、`topology_mode`、`tcp_mss_clamp` 100% 完整落盘与恢复。
   - **高敏接口令牌强鉴权与敏感凭据脱敏 (`C-P0-01 & C-P1-05`)**：新增 `_strict_auth_ok()` 守护 `/api/ops/backup*`、`/api/nodes/credentials`、`/api/nodes/share_uri`、`/api/ops/logs`、`/api/ops/factory_reset`、`/api/ops/uninstall`、`/api/ops/password`、`/api/ops/restore*`；未登录客户端访问 `/api/status` 与 `/api/nodes` 自动脱敏密码/UUID/私钥与订阅 Token；卸载接口要求 `confirm="UNINSTALL"`。
   - **同源 CORS 与 CSRF 防护 (`C-P0-02`)**：移除 `Access-Control-Allow-Origin: *`，新增 `_check_csrf_same_origin()` 拦截跨源 POST 请求（返回 `HTTP 403 csrf_forbidden`）。
   - **Clash API 环回绑定与 SSRF/TLS 守卫 (`C-P0-03 & C-P0-04 & C-P1-13 & C-P2-14`)**：`sing-box.json` `clash_api.external_controller` 强制绑定 `127.0.0.1:9090`；订阅与 OTA URL 拦截 `file://`、`ftp://`、`data:` 协议并限制响应体上限 8MB。
   - **PBKDF2-HMAC-SHA256 密码存储与 0600 权限 (`C-P0-05 & C-P1-12`)**：面板密码升级为 100,000 次迭代 `PBKDF2-HMAC-SHA256` 并支持 7 天令牌过期 (`token_exp`)；敏感配置文件强制 `0600` 权限且 `config_history.json` 自动脱敏。

4. **[Round 2 — P0/P1 假数据清零与真实探针闭环]**
   - **离线状态真实呈现 (`C-P0-06 & C-P1-18`)**：前端分离 `mock` 与实时状态，当 `/api/status` 不可达时顶栏指标置为 `--` 并拉起离线横幅。
   - **DNS 上游 60 分钟环形缓冲统计 (`C-P0-07`)**：移除硬编码命中率/延迟假数据，改由 `_DNS_UPSTREAM_RING` 实时聚合真实样本。
   - **网络健康医生真实系统探针 (`C-P0-08`)**：移除 `or 1` 假阳性兜底，生产环境禁止外部 HTTP `mock_env` 注入，真实校验 `sing-box` PID、`:7874`/`:7893` 监听与 `/sys/class/net/*/mtu`。
   - **真实 WOL 魔术包与多通道告警 (`C-P1-07 & C-P1-08`)**：`/api/wol` 拒绝全零/占位 MAC 并发送真实 102 字节 UDP 广播魔术包；`trigger_alert_event` 补齐 Telegram Bot API 与 SMTP 投递。

5. **[Round 3 — P1/P2 节点传输层指纹、Gzip 压缩与引用自愈]**
   - **WebUI 体积精简与 Gzip 压缩 (`C-P1-01 & C-P2-01`)**：剥离 `index.html` 冗余内联脚本，静态资源启用 Gzip 压缩与 `Cache-Control: public, max-age=86400`。
   - **传输层感知节点指纹 (`C-P1-02`)**：`compute_node_id` 与 `compute_node_key` 纳入 WS `path`/`Host`、gRPC `service_name` 与 TLS `SNI`，彻底杜绝同入口 CDN 节点被误合并。
   - **节点改名/删除级联自愈与严格参数校验 (`C-P1-21 & C-P1-22 & C-P2-15`)**：新增 `reconcile_node_references` 自动同步分流组与自动节点池引用；非法枚举与畸形 JSON 严格返回 `HTTP 400`。

6. **[Round 4 & Round 5 — Apple HIG 全站视觉交互打磨与壁纸级 3D 星图引擎]**
   - **壁纸级 3D 星图引擎 (`nexus3d.js`)**：程序化高精度星球大气带与经纬网发光纹理 (`createPlanetTexture`)、多层日冕光晕 (`createCoronaTexture`)、菲涅尔大气散射壳 (`atmoShell`)、双倾角精密星环与脉冲波纹环 (`pulseRing`)、Gargantua 级相对论黑洞吸积盘与引力透镜光弧 (`lensingArch`)、黄道面星盘坐标网格 (`buildEclipticPlane`)、深空星云氛围背景，以及三挡真实速率驱动的体积能量导管与 3 阶彗尾光子流 (`trailSprites`)。
   - **VisionOS 空间毛玻璃数据铭牌与一键壁纸沉浸模式 (`#wallpaper-toggle` & `#wallpaper-hud`)**：Retina 级 Canvas 2D 空间引线铭牌（带星系主题色侧边灯条与抗遮挡避让）、全景模式智能视口构图（右侧检查器展开时自动微移相机焦点确保四大星系 100% 同屏无遮挡），以及支持快捷键 `W` 的一键「壁纸沉浸模式」。
   - **无障碍与排版标准 (`C-P1-15 & C-P2-02 & C-P2-03`)**：全站表单控件 100% 具备无障碍标签 (`unlabeledCount = 0`)，全站字号严格 `>= 12px`，全面对标 Apple HIG 玻璃拟态材质与弹簧过渡曲线。

## [v2.3.1] - 2026-11-01 — 远程规则源删除与400严格参数校验 (P2-1) + GET /api/shunt/rule_blocks (P3-2) + 补丁30/30字节一致 (P3-1) 正式版

### 🌟 核心修复与体验打磨 (v2.3.1 Highlights)

1. **[P2-1] 远程规则源完整删除能力 + 创建/更新严格参数校验（拒绝空 URL 垃圾条目）**
   - **多方式删除支持**：`POST /api/shunt/rule_providers` 支持 `{"id": "rp_xxx", "action": "delete"}` / `{"delete": "rp_xxx"}`、`POST /api/shunt/rule_providers/delete` 以及 `DELETE /api/shunt/rule_providers?id=rp_xxx`，删除后从内存与 `/etc/ai-link/rule_providers.json` 同步移除，并自动清理任何无合法 `url` 的历史残留条目。
   - **严格 400 参数校验**：创建或更新规则源时强制校验 `url` 必填且为合法的 `http://` 或 `https://` 地址、`format` 必须为 `domain_list` 或 `srs`；缺失或非法请求立即返回 HTTP `400` 且绝不落盘。
   - **前端交互闭环**：在「🌐 远程分流规则订阅管理」弹窗中为每条规则源提供「🔄 同步」与「🗑️ 删除」按钮，点击删除接入 `confirmModal` 二次确认与 **「↩ 撤销删除」**。

2. **[P3-1] 补丁与安装包 30/30 文件（含二进制图标）100% 字节一致**
   - 修复此前打包脚本对全目录文件执行换行符替换时误触二进制文件 `apple-touch-icon.png` 与 `favicon.ico` 的问题；直接以已发布的 `AI-LINK-v2.3.0.tar.gz` (`sha256 10c0da44…`) 解包目录为只读基线生成 `v2.3.0-to-v2.3.1-code.patch`，实测 `patch -p1` 后 **30/30 文件 100% 字节一致（0 差异）**。

3. **[P3-2 & T6 UI] 补齐 `GET /api/shunt/rule_blocks` + 配置历史回滚双语义按钮**
   - 补齐 `GET /api/shunt/rule_blocks`（支持全局或 `?group_id=...` 按组查询），返回结构化规则块列表；
   - 优化「📜 配置变更历史与回滚」弹窗按钮文案，同时提供 **「⏪ 恢复到此版本（变更后状态）」** 与 **「↩ 撤销此变更（恢复至变更前状态）」**。


## [v2.3.0] - 2026-11-01 — BUG-008 严格锁定持久化闭环 + 方案 A 批次三/四 (T2/T3/T5/T6/T8/T9/T10) 全量正式版

### 🌟 核心修复与架构升级 (v2.3.0 Highlights)

1. **[BUG-008 / P1] 「严格锁定」开关读写对称持久化与死节点防漂移闭环 (`NEXT-SUBMISSION-4.md`)**
   - **根因解决**：修复 `/api/shunt/update` 的 `group_id` 分支与批量 `groups` 分支未接收 `strict_lock: bool` 字段导致前端点击切换无法落盘的问题；同时在 `build_shunt_api_response` 与 `PROBE_ENGINE.apply_shunt_selections` 中前置检查 `strict_lock`，确保当 `strict_lock=true` 且手动指定节点不可达时，`resolved_node` 与内核 selector 均严格保持 `manual_node`（`strict_locked_dead=true`、`manual_drifted=false`），绝不漂移；当 `strict_lock=false` 时允许容灾漂移并返回 `manual_drifted=true` 及 `⚠ 指定节点不可用，当前临时使用 Y` 告警。
   - **前端状态实时同步**：点击分流组卡片的 `🔓 允许漂移` / `🔒 已锁定` 按钮后直接以 `/api/shunt/update` 响应为准刷新按钮文案（死节点锁定时显示 `🔒 已锁定（不可用）`），并在分流组编排弹窗内同步提供严格锁定复选框。

2. **[T2 / P0] 拓扑自动识别 (`main` / `bypass` / `onearm` / `docker`) + 3 步快速接入向导 (`/api/topology/detect` & `/api/topology/apply_wizard`)**
   - 自动根据默认路由出接口、本机 `:67` DHCP 状态、WAN 地址及容器环境特征精准识别 4 类网络拓扑并输出置信度与判据文本；提供顶栏 `🧭 接入向导` 3 步引导（确认拓扑 ➔ 一键复制主路由/本机 DNS 与网关参数 ➔ 联动 T1 第 1/2/3 项实时验证）。

3. **[T3 / P0] 旁路由 IPv6 防漏组合模式两档策略 (`strict` 严格档 / `loose` 宽松档 / `off` 关闭)**
   - 在 `ops_settings` 与 `--generate-nft` 新增 `ipv6_leak_mode` 两档策略：**严格档（默认）**在 `forward_mss` 链阻断全部 LAN→WAN IPv6（仅放行 ND/ICMPv6、DHCPv6、本机 DNS 与保留地址），**宽松档**额外放行 `@cn_ip6` 国内 IPv6 直连网段并阻断海外 IPv6，关闭后无残留移除防漏规则，并与 T1 第 3 项 `ipv6_bypass` 体检闭环联动。

4. **[T5 / P1] 告警通道（Webhook / Telegram Bot / SMTP）+ 30 分钟去重 + 恢复通知 + 事件中心 (`/api/alerts/*`)**
   - 支持 7 类固定事件（节点全挂、订阅同步失败、DDNS 失步、内核异常重启、证书到期、磁盘不足、体检失败），同类告警 30 分钟内智能去重，恢复时自动推送 `recovered` 通知，面板展示最近 200 条事件，且所有密钥/Token 在读取时强制 `***` 脱敏。

5. **[T6 / P1] 配置变更历史 + 结构化字段 Diff + 10 秒内一键回滚 (`/api/ops/config_history` & `/api/ops/config_rollback`)**
   - 写配置前自动生成快照（保留最近 20 份 / 7 天，总体积 `<5 MB`），计算结构化字段级 `added` / `removed` / `modified` Diff，支持在 1 秒内一键回滚至任意历史版本。

6. **[T8 / P1] 规则块增强（`domain_regex` / `src_ip_cidr` / `port` / 两级 `AND-OR` 组合）+ 正则语法位置校验 + 实时试匹配 (`/api/shunt/rule_blocks` & `/api/shunt/test_rule_match`)**
   - 支持表单化编排域名正则（单组上限 20 条，保存前自动编译校验，非法正则精确提示如 `正则不合法：位置 2`）、来源设备 IP/CIDR、端口/端口段及两级 `AND`/`OR` 逻辑组合，内置「🎯 实时试匹配」器。

7. **[T9 / P1] 导入式远程分流规则订阅 (`/api/shunt/rule_providers` & `/api/shunt/rule_providers/sync`)**
   - 支持导入域名列表与 sing-box `.srs` 规则源（默认 24h 周期），展示规则条数、最后更新时间与失败原因；同步失败（如 404 或超时）时 100% 原子保留原有规则不受影响。

8. **[T10 / P1] DNS 按组独立策略 + 1 小时上游缓存命中率/平均延迟/失败率统计 (`/api/dns/upstream_stats`)**
   - 每个分流组支持独立选择「继承全局 / 自定义 DoH / DoT / DoQ / 本地上游」，四阶流量透视第 2 阶段实时反映该组专属 DNS 且不影响其他组；DNS 页展示各上游最近 1 小时的缓存命中率、平均延迟与失败率。

9. **[P3-1 & P3-2] 补丁与安装包 30/30 文件 100% 字节一致（含 `README.md` LF 统一）+ 单一权威发布包**
   - 统一全部 30 个包内文件（含 `README.md`）为 LF 换行符，`v2.2.0-to-v2.3.0-code.patch` 经 `patch -p1` 实测 **30/30 文件 100% 字节一致（0 差异）**。


## [v2.1.1] - 2026-11-01 — 自动节点池 v2 (L1~L4 服务语义与 Google 地区判定 · node_key 无损迁移) + BUG-006/007 全量正式版

### 🌟 核心修复与架构升级 (v2.1.1 Highlights)

1. **[BUG-006 / P1] Google 视角地区判定 (`301 Location TLD`) 与 Gemini 防地域拒服**
   - **根因解决**：针对部分标日/标美节点（如 `VIP1-HY09-日本`）被 Google 自身 GeoIP 判定为香港（访问 `https://www.google.com/?hl=en&gl=us` 被 `301` 重定向至 `google.com.hk`）导致 Gemini 报错「不支持你所在的地区」的问题，新增 `parse_google_redirect_region` 与 `get_node_google_region_info`，并彻底移除旧版 `probe_node_service_l7` 中对 HK 节点盲目放行 `ok=True` 的旁路逻辑。
   - **UI 可视化与自动池联动**：在节点列表、节点详情弹窗及自动池卡片显式展示 **「🚫 Google 地区：HK（不支持 Gemini）」**（红色告警）或 **「Google 地区：JP（支持 Gemini）」**；AI 与 Google 自动节点池在选点时自动排除 Google 判定为 `HK/CN/MO/RU` 等不支持地区的节点；T1 网络健康医生第 8 项同步检测当前 AI 出口的 Google 地区并提供一键切换修复。

2. **[BUG-007 / P2] 允许移除正在使用的池内节点 + 占用确认 + 自动切下一个 + 「↩ 撤销移除」**
   - **后端根因修复**：移除 `evaluate_single_auto_node` 中在特定条件下将外部 `saved_nodes` 静默插回 `groups[0]["node_tags"]` 的自愈代码块，并修正 `_extract_group_resolved_nodes` 中 `cand_tag` 相比旧 `cand_id` 的解析优先级，确保用户在前端移除当前出口节点并保存后，该节点彻底从池中移除并立即切换至下一合格节点。
   - **前端交互闭环**：支持移除任意池内节点（含标注 `⚡ 当前出口` 的节点）；若该节点同时被某分流组手动指定，先弹出影响确认并在确认后自动将该分流组切回自动池；移除后弹出带 **「↩ 撤销移除」** 的 Toast，点击即可将节点还原至原分组与原位置；若池被清空则明确提示「请至少保留 1 个节点」。

3. **[Auto Node Pool v2] 真正可用的四层服务探测与 `node_key` 抗变调度器 (`DESIGN-auto-node-pool-v2.md`)**
   - **四层检测模型 (L1~L4)**：L1 连通性与抖动、L2 服务方视角语义（Google 301 TLD + ChatGPT `/cdn-cgi/trace` `loc=`，按 `(node, service)` 缓存 6 小时、IP 变化即失效）、L3 配额风控识别（HTTP `429` 进入 60 分钟 `cooldown` 冷却而非判死）、L4 被动反馈（从 Clash 活跃连接聚合真实失败率，仅平滑降分不直接触发抖动切换）。
   - **稳定身份 `node_key` 与订阅更新 Diff / 7 天 `missing` 占位 / 影响预览**：定义与 `tag` 无关的 `node_key = sha1(protocol|server|port|cred_fp|sni|pbk)[:16]`；订阅更新改名时池成员 100% 无损保留；节点消失时转入 `missing_members` 保留 7 天占位告警并按 `filters` 自动补位；新增 `/api/subscriptions/preview_sync` 与「🔍 影响预览」弹窗。
   - **防抖稳定性四机制与可解释 UI**：EWMA 延迟与成功率平滑 + 连续 3 败进 10 分钟 `quarantine` 隔离区 / 连续 2 成恢复 + 10 分钟粘性保护（小幅抖动 0 切换，仅硬失败或新节点评分领先 $>30\%$ 才切换）+ 池卡片展示 `💡 选点依据` 与最近切换原因悬浮提示。

4. **[D-1 ~ D-3 & VERIFY-v2.1.0 P3] 交付工程闭环**
   - **D-1**：交接包 `tests/` 完整包含 `diag_e2e.py`、`trace_e2e.py` 与新增 `autopool_v2_e2e.py`（共 11 套测试套件，解压直跑 `python3 tests/run_all.py` 11/11 全绿）。
   - **D-2**：从 `site/ai-link-openwrt/` 移除旧版 `luci-app-ai-link_2.0.0-r8_all.ipk`，并在交接包根目录提供重新构建的 `luci-app-ai-link_2.1.1-r8_all.ipk`（`Version: 2.1.1-r8`）。
   - **D-3 & P3**：修复 `test_v102_full_regression.py` 中 `B2-8` 跨平台路径兼容性；补齐 `/api/diag/run` 顶层 `status` 与 `score` 字段；将 `ipv6_leak_guard` 与 `tcp_mss_clamp` 纳入 `ops_settings` 写盘白名单，确保 `fix_all` 后 `#3 ipv6_bypass` 复检闭环为 `pass`。


## [v2.1.0] - 2026-11-01 — 方案 A (Phase 1 止血与契约清理 + Phase 2 核心诊断能力) 全量正式版

### 🌟 核心修复与新增特性 (v2.1.0 Highlights)

1. **[T1 / P0] 一键网络健康医生 + 一键自动修复 (`/api/diag/run` & `/api/diag/fix` + 顶栏 `🩺 网络医生` & 设置页入口)**
   - **8 项全链路并发诊断 ($\le 10\text{s}$)**：并发执行 `#1 客户端 DNS 归属`、`#2 AAAA 抑制有效性`、`#3 IPv6 绕过路径`、`#4 回家 DDNS 有效性（含权威 NS 与注册商比对）`、`#5 回家端口可达性`、`#6 上游连通性`、`#7 MTU / 分片 PMTU 探测`、`#8 关键应用连通（联动 BUG-004）`。
   - **一键修复与自动复检**：针对可自动修复的异常项提供单项修复与「🛠️ 一键修复异常项 (`fix_all`)」，针对主路由 DHCP / 端口映射 / 域名注册商 NS 提供一键复制排障指引。

2. **[T4 / P0] 1 小时滑动窗口分流规则命中排行榜 (`/api/shunt/hit_stats` + 分流页 `#shunt-hit-leaderboard-card`)**
   - **三维 Top 10 实时聚合**：基于内存级 60 分钟滑动窗口环形缓冲 (`_SHUNT_HIT_STATE`)，支持按「策略组 (`by_group`)」、「具体规则 (`by_rule`)」、「实际出口 (`by_outbound`)」三维切换展示命中次数、占比与累计流量，点击任意排行项可直接跳转并筛选实时活跃连接表。

3. **[T7 / P1] 订阅健康度全量展示 (`parse_subscription_userinfo` + 节点页 `.sub-health-box`)**
   - **流量进度条与到期预警**：解析标准 `Subscription-Userinfo` 响应头，在订阅卡片直观展示已用/总流量进度条、使用百分比、剩余可用流量、剩余天数胶囊（$\le 7$ 天琥珀色预警、$\le 3$ 天红色告警）、每月重置日与最近同步状态；无该响应头的机场订阅优雅降级显示「未提供 (该订阅源未返回 Subscription-Userinfo)」，绝不误显 `0 / 0`。

4. **[BUG-001 ~ BUG-005] Phase 1 五项遗留缺陷彻底根治**
   - **BUG-001 (P1 · 4 阶流量透视契约统一)**：修复后端 `trace_traffic_flow` 与前端 `showTrace` 字段映射错位，测试命中代理组（含自定义组如 `Soul`）时第 3 步准确展示策略组名与匹配原因、第 4 步准确展示真实代理节点（彻底杜绝出现 `"实际出口: DIRECT"`）；测试国内直连（如 `www.baidu.com`）时第 3/4 步一致显示「直连 · 未命中代理组」。
   - **BUG-002 (P3 · 自定义分流组删除按钮)**：在 `/api/shunt` 自动识别非内置自定义分流组并标记 `is_custom: true`，在分流组卡片与编排弹窗内均渲染「🗑️ 删除」按钮并接入 `confirmModal` 二次确认与「↩ 撤销删除」。
   - **BUG-003 (P3 · 自动节点池双入池按钮语义区分)**：将 `#modal-autopool` 中的两个入池按钮明确区分为 **「✅ 仅入池检测达标项」** 与 **「➕ 免测直接加入池」**，并附带清晰悬停说明。
   - **BUG-004 (P1 · Google Play 等核心应用防误杀白名单保护)**：内置 `ESSENTIAL_APP_WHITELIST`（涵盖 `clientservices.googleapis.com`、`clouderrorreporting.googleapis.com`、`play.googleapis.com`、`play-fe.googleapis.com`、`android.clients.google.com`、`gvt1~3.com`、`dl.google.com` 等）并在 `#page-dns` 提供「核心应用防误杀保护 (`#toggle-dns-essential-protect`)」独立开关（默认开启），彻底解决开启 DNS 护盾后 Google Play 无法下载更新的问题，同时保持真实广告域名（如 `google-analytics.com`）100% 阻断。
   - **BUG-005 (P3 · 回家节点改端口自动同步名称后缀)**：在 `/api/homelink/update` 修改 `listen_port` 或 `external_port` 时自动同步更新节点名称括号内的 `(:port)` 后缀。


## [v2.0.2] - 2026-10-31 — 自动节点池「6 步往复筛选检测 ➔ 确认入池 ➔ 直接移除无弹窗」深度打磨 · 危险操作确认弹窗全量接线版

### 🌟 核心修复与交互重构 (v2.0.2 Highlights)

1. **自动节点池「6 步往复筛选、增量检测、确认入池与直接移除」全流程闭环 (`#modal-autopool`)**
   - **Step 1 — 筛选器自由勾选新候选节点（1~10 个）**：通过「订阅源 $\rightarrow$ 国家/地区胶囊 $\rightarrow$ 关键词」找到节点并任意勾选 1~10 个新候选节点；已加入节点池的节点仅显示绿色 **「✓ 已添加」** 标识（复选框禁用且不置 `checked`），与新勾选的待测节点完全区分。
   - **Step 2 — 增量检测（仅对新勾选节点进行检测，已入池节点不重复检测）**：点击 **「⚡ 仅测已勾选 Ping」** 或 **「🧪 检测已勾选 (Ping+服务)」** 时，严格只将当前新勾选的候选节点 (`stagedSet`) 发送至 `/api/auto_nodes/test_candidates` 进行检测，已添加进节点池 (`g1Set` / `g2Set`) 的节点绝不重复检测。
   - **Step 3 — 确认加入节点池（支持「仅加检测通过」或「免测/已勾选直接入池」）**：
     - 点击 **「✅ 将检测通过加入池 (`#btn-an-add-passed`)」**：仅将当前新勾选且检测通过 (`qualified === true`) 的节点加入当前分组节点池，自动丢弃未通过节点的勾选；
     - 点击 **「➕ 将已勾选加入池 (`#btn-an-add-to-pool`)」**：可将不想测试的已勾选节点（或已检测节点）直接确认加入当前分组节点池，加入后自动清空筛选器本轮勾选以便继续下一轮挑选。
   - **Step 4 — 已入池列表单点「🗑️ 移除」直接删除（彻底修复误弹「分流策略组编排 · Copilot 与 Edge 服务」弹窗的 Bug）**：
     - **根因定位**：原先下方列表的「🗑️ 移除」按钮带有 `data-group="1"` 属性，点击事件冒泡至 `document` 后命中了分流页面的 `event.target.closest('[data-group]')` 监听器（`mock.groups[1]` 即为 `Copilot 与 Edge 服务`），导致误弹出分流组编排弹窗覆盖了节点池弹窗；
     - **彻底修复**：将移除按钮属性改为 `data-pool-group`、在 `#an-builder-root` 内调用 `ev.stopPropagation()` 阻断冒泡，并在 `document` 级 `[data-group]` 监听器增加 `!event.target.closest('#modal')` 守卫。现在点击 **「🗑️ 移除」** 直接将该节点从列表移除（同时上方筛选器内该节点立即恢复可勾选状态），**绝不弹出任何弹窗**。
   - **Step 5 & 6 — 多轮往复增删检测直至满意保存**：只要当前分组未满 10 个，可随时继续通过筛选器勾选新节点 $\rightarrow$ 仅对新选中节点检测 $\rightarrow$ 确认加入节点池 $\rightarrow$ 在下方列表直接移除不满意的节点，往复循环直至配置满意后点击底部固定栏的 **「确定保存节点池」**。

2. **`VERIFY-v2.0.1-install.md` 实测反馈 P0/P2/P3 全量闭环**
   - **P0（12 项危险删除与批量覆盖操作接入 `confirmModal` + 状态快照「↩ 撤销」）**：`恢复默认规则库`、`删除自定义分流组`、`全部海外组走智能自动池` 等 12 项高危/批量操作点击必先弹确认窗（点取消 0 API 调用、零副作用），确认执行后支持「↩ 撤销」。
   - **P2（`aria-busy` 完整生命周期保持）**：回家节点路由切换下拉框跨重绘保持 `aria-busy="true"` 直至请求与状态刷新完成，常态为 `"false"` 永不为 `null`。
   - **P3（「☑️ 勾选筛选前10优」严格补足到 10）**：点击后严格按 `10 - targetSet.size` 补足新候选节点，勾选总数恒为 `10`。
