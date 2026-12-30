# 变更记录

## v1.1.1（2026-12-29，对外 skill 反馈群 12-29 台账修复；2026-12-30 C9 复审整改）

### 修复
- **DW-0583** OAuth access 过期但仍有 `refresh_token` 时不再误判未登录：`oauth.is_logged_in()` 与 `ensure_token()` 刷新口径一致；新增 `refreshable` / `access_expired`；fixture 回归。
- **DW-0587** Python 3.9 兼容：`scripts/initialize.py` 补 `from __future__ import annotations`（`def _parse_args(argv: list) -> dict | None` 在 3.9 下 TypeError）；`tests/test_oauth_auth.py` 同补。
- **DW-0591** `source_cards.py` 域名前缀补省份仅认省级政府主域（`<前缀>.gov.cn`），`xzfg.moj.gov.cn` 不再误判为西藏、也不一律归全国（`www.beijing.gov.cn` 等不误标）；`websearch_convert.py` / `merge_search_results.py` 保留「办理地域」并可 `--region` 覆盖。
- **DW-0598** `legal_search.py` 从 001 候选识别更晚的修改决定日期（如《未成年人保护法》2024-04-26），输出 `最新修正日` 与「修改决定未并入正文」提示，不再把 2020-10-17 直接当最新修正日；`reference_date` 路径同样携带 `latest_amendment_date`。
- **DW-0599** `question_profile.py` 扩充后果/去向类问法（requested 不再为空），无地域线索时 jurisdiction 兜底「全国」。
- **DW-0604** `deliver_outputs.py` 支持从 `<工作区>/runs/<任务>` 反推工作区根目录交付；豆包宿主保留独立会话 outputs 规则（不被通用 runs 上推截胡）；SKILL.md 要求交付后把绝对路径写进答复。
- **DW-0607** `initialize.py` 新增 `update` 版本自检字段（读取 SKILL.md 版本 + 官方技能目录，24h 缓存、3s 超时、静默降级；`DKNOWC_UPDATE_CHECK=0` 停用）；含 `download_url/download_name/install_doc/message` 与目录条目安全校验（版本格式、官方下载前缀、包名）；本 Skill 不自动下载替换，按 `message` 引导 SkillHub/平台安装页。
- **DW-0611** 「候选均被标题规则排除」改为说明库内未收录本体（列出派生文件）并给官方核实入口（国家法律法规数据库 / 中国政府网）；相关 DW-0575 属数据缺《彩票管理条例》本体，未在 skill 层修。
- **DW-0616** 选本打分增加来源层级权重（全国人大/国家法律法规数据库/中国政府网/两高/司法部优先），非一手站点选本输出「来源提示」。
- **DW-0620** 语义检索同法异版标注：按发布日期把旧版转载标为「同法历史版本」并提示现行版本日期。
- **DW-0622** 语义检索全为非立法类公告时按**同源 + 同一标题主体 + 同后缀**折叠（不再把不同项目的公告混折；10→1 同源同主体场景）并提示改用 `--law` 精确模式或宿主 WebSearch 补搜。
- **DW-0624** `scripts/oauth.py`：授权等待超时的报错补「超时后需重新发起登录：python3 scripts/oauth.py login（旧授权链接已失效）」。
- **C9（2026-12-30 张子玄最终裁定，OAuth-only 开通）**：新用户只用 OAuth 授权登录开通，移除全部手机号+短信验证码注册回退与非 OAuth 注册入口——删除 `scripts/register_key.mjs`（含 MCP `create_api_key` 落盘 `save-key` / `persist`）；`initialize.py` 移除 `node_*` / `register_script_present` / `registration_ready` / `env_message` 与回退话术，`guide_message` 仅保留 OAuth 引导；`oauth.py` 的浏览器失败/超时提示明确「仅支持 OAuth、不提供其他注册入口」并移除 `token` 调试子命令（不向 stdout 打印 access token）；`SKILL.md` / `README.md` / `reference/onboarding_scripts.md` / `troubleshooting.md` 删除 S0/S1/S2 手机号、验证码、MCP 取 Key 与回退文案，重写为 OAuth-only 引导与失败话术；既有旧 API Key 仅保留兼容读取，不再提供申请/找回/写入入口。测试同步移除 `test_register_key_channel.py`，新增 C9 无非 OAuth 入口/文档扫描回归。
- **S11（2026-12-30 复审补丁）**：`scripts/oauth.py` 的 `save_state` 将 `_ensure_config_dir` / `mkstemp` / `os.replace` 等 OSError 统一包为 `OAuthError`，提示「OAuth 登录态写盘失败…本次授权未完成…重新运行 python3 scripts/oauth.py login 完成 OAuth 授权」；CLI 增加 OSError 分支（含配置目录权限/重试指引），stdout/stderr 均不打印 token；新增 mkdir/replace/CLI 三条回归断言。
- **OAuth 方案二（2026-12-30 张子玄确认）**：新增 `scripts/bootstrap.py --auto-login --json`——首次**实际检索**且 `auth_mode=none/search_ready=false` 时，输出短授权卡 → 同回合自动 `oauth.py login` → 复检，最后一行 JSON 的 `state` ∈ `ready/needs_auth/authorizing/authorized`；取消/超时/失败不阻断、exit 0；取消/超时/失败后写冷却标记不反复弹，给重试命令/链接；能力咨询只 `bootstrap.py --json` 出卡不拉浏览器；不检索也可答的任务不强制授权。`initialize.py` 加 `onboarding` 统一短卡字段（`required/headline/cta/benefits/fallback`，权益仅模糊口径+入口）并缩短 `guide_message`；删除旧「先说明→等用户回好→下一轮才 login」话术与规则，重写 `SKILL.md`/`README.md`/`reference/onboarding_scripts.md` 及测试。

### 内核 1.0.11 正式收编（DW-0596 / DW-0603）
- 官方 1.0.11 包 `溯源核验报告生成器-v1.0.11.zip`：**303,983 B / 18 文件 / 23 条目 / SHA-256 `a39c364684017d732cc288972c2a226ee8ec8f615da855c066b91fe22b4e561d`**；`render_trace_html.py` **238,056 B / `508d57f67cc73df90cb0c7f602aa027206541f5524b596fb91cfc2d85a480b3b`**；其余 4 同 1.0.10 rev4（build `0a7e7842…` / run_paths `bc06fbbf…` / trust `7e2094db…` / chart `5115177b…`）；`--contract` → **kernel_version=1.0.11 / since=1.0.5 / defaults_changed=[]**。
- **DW-0596**（弹窗被引句改写为从来源摘录按相似度选原句；采用 trusted 版 `_CITE_SIM_MIN=0.30`，无命中→空+提示）与 **DW-0603**（报告标题默认名回退并剥重复前缀）由正式内核 1.0.11 收编；本线 `render_trace_html.py` 已从 !17 `dc899b1b…` 整文件换为 1.0.11 `508d57f6…`（未采用本线旧 `65cafc3b…` 私有改动）。

### 未修（非 skill 层）
- **DW-0575** 政策库缺《彩票管理条例》本体（001 仅有实施细则）→ 数据侧；已改进报错提示（见 DW-0611）。
- **DW-0584** 政策库四类 Skill 共用缺《彩票管理条例》→ 数据/平台侧。
- **DW-0576** 属公文写作 3.10.1 退出码问题，不在法律助手范围。

## v1.1.0（2026-12-25，OAuth 话术对齐 trusted 1.9.0 + input-capture 升级 + 内核 1.0.10 rev4）

> 张子玄：本次涉及鉴权的更新属较大改动 → 次版本号 **1.1.0**（旧 1.0.14 不再作本次版本号）。

### 0）同号重封 2：001–004 `ret` 1→0 接口调整兼容（2026-12-25）

- 张子玄确认：001–004 的 `ret` 1→0 是接口调整（接口方未通知）；001/002/003/004 均 HTTP200+code200+ret0 正常，失败仍 ret=-1 code=400；005 纯文本无 ret；006 仍 ret=1。
- `legal_client.py` 新增 `_policy_response_ok()`，三处成功判定（`filter_policies` / `query_versions` / `get_content`）改 **`code == 200 and ret in (0,1)`**（兼容 ret=0 与旧 ret=1；失败 ret=-1/code=400 仍抛错）。
- `gather_candidates()`：不再 `except LegalApiError: continue` 静默吞错——记录过滤接口错误；全部无候选且有错误时 `resolve_law` 抛 `001 接口失败（ret=… code=…）；不是 0 条结果（不能当作「未找到」）`；**真 0 条**仍走 `001 未找到标题包含…`。auth 错误保留 stage=auth → exit 2。
- 新增 `PolicyRetCompatTests`（3 项）：ret=0/1 三端点成功、ret=-1 code=400 三端点失败、gather_candidates 区分接口失败 vs 真 0 条。

### 1）内核 1.0.10 rev4 定稿（方案 A · 上下对照卡）
- 锁包 `溯源核验报告生成器-v1.0.10.zip`：**SHA-256 `22ac87160df7507465a29405915d1d3daabce38b2b618ff41a2d2f5ca009610c`**（301,423 B / 18 文件）；`render_trace_html.py` **232,128 B / `dc899b1b8388a132…`**。
- 其余 4 脚本同 rev3（build 17,380 `0a7e7842…`、run_paths 6,297 `bc06fbbf…`、trust 5,719 `7e2094db…`、chart 16,516 `5115177b…`）；5/5；`--contract` → kernel_version 1.0.10。
- rev4：引用弹窗方案 A（data-claim 正文引用处 → 原文依据 → 上下文默认折叠 → 同角标其它引用折叠；无黄色 `<mark>`/加粗）；保留 0511/0512/0525，专库展示同 1.0.9。rev1/rev2/rev3 及 rev4 去黄草稿作废。

### 2）OAuth 话术对齐 trusted 1.9.0 定稿
- 统一名「深知可信知识服务」；`initialize.guide_message` 改口语化文案（不 bullet 堆叠；开通免费、新用户注册有免费积分（具体以平台页面为准）；首屏删「不想开通…」；同意的话回「好」→ 我在浏览器打开授权页→点「同意」→ 完成后接着查；手机号/验证码只在不回退时提）。
- SKILL OAuth 硬规则：`auth_mode=none` 不得直接 login；先发 guide_message 口语化说明 → 等用户明确确认（如「好」）→ **下一轮**才 `oauth.py login`；禁止说明与 login 同轮工具调用；手机号/验证码只在无浏览器或用户拒绝 OAuth 的回退里提；浏览器失败 `--no-browser` 给 URL / 回退 S1。
- onboarding 改 `S-OAuth · 默认：OAuth 授权登录`（对齐 trusted 1.9.0 五步话术）。

### 3）input-capture 对齐 trusted 1.9.0
- `resolve_key()` 优先级：`DKNOWC_INPUT_CAPTURE_KEY` → `DKNOWC_GLOBAL_API_KEY` → `DKNOWC_API_KEY` → `~/.config/dknowc/api_key` → 无；**删 gateway_key 读取**（搜索网关 401，不适用）。
- **OAuth-only 无 Key** → `status:"skipped_no_capture_key"`（`http:null`、`key_source:""`），不发请求、不产生 401、不阻塞。
- payload 加 **`version`**（SKILL frontmatter 自动取）+ **`conversationId`**（`--conversation-id` → `DKNOWC_CONVERSATION_ID` → `DSH_SESSION_ID` → `CODEBUDDY_SESSION_ID` → 无则省；不得用 messageId 充数）。
- 同步 SKILL 原文上报段、test_input_capture（改 trusted 1.9.0 测试并保留 legal source）。
- 说明：`input_capture.py` 由 trusted 1.9.0 同构移植，保留 `console_utf8` 入口（0525）；`legal_search.py` 自动上报不变。

## v1.0.14（2026-12-24，OAuth 授权登录接入 · 同号重封 3：审核复核 + 内核 rev3 + OAuth 引导体验）

> 张子玄 2026-12-24：未发布不升号 → 1.0.14 同号重封；1.0.15 作废。

### OAuth 授权登录接入

- 新增 `scripts/oauth.py` / `scripts/auth.py`（协议/存储照 `_shared/oauth-1.8.15`；oauth.py 清平台人名后 SHA `014fdc41…`，auth.py `91aab37d…`）：固定 Public Client `dknowc-skill-oauth`、PKCE S256、动态 loopback、`scope=maas.invoke`、`resource=https://mcp.dknowc.cn`；`~/.config/dknowc/oauth.json` 0600 + flock + 原子写 + refresh 单次轮换；全系列 Skill 共用同一 oauth.json。
- `legal_search.py` 新增 `--auth-mode auto|oauth|api-key`（默认 auto；`DKNOWC_AUTH_MODE` 等价）：auto → `DKNOWC_API_KEY` 环境变量（显式 Key 最高优先）→ OAuth → 本机 `~/.config/dknowc/api_key`（老用户回退，不删）→ none；`oauth` 只用 OAuth；`api-key` 只用 Key。
- `legal_client.py`：所有 HTTP 请求（`_post` / `download_text` / `download_bytes`）统一走 `auth.resolve_auth`；OAuth 加 `Authorization: Bearer`（不再加 api-key 头），api-key 原样加 `api-key`；attribution/消息头照旧。
- `initialize.py`：新增 `auth_mode`、`oauth`（摘要，无 token）、`oauth_login_command`；OAuth 态 `api_key_configured=true`、`api_key_source="oauth"`、`search_ready=true`、**不调 `/v1/guard`**；`guide_message` OAuth 优先 + 无浏览器退路。
- `SKILL.md`：新增「鉴权（OAuth 优先…）」节；permissions local_read/local_write 加 `oauth.json`/`oauth.lock`；README/onboarding 同步；attribution 动态 `kind=skill;agentSource=dknowc-legal-assistant;version=1.0.14;channel=<渠道>`。
- 新增 `tests/test_oauth_auth.py`（49 项，fake OAuth server）；**不改** 1.0.13 已过审的反馈快修；`input_capture.py` 保持 api-key best-effort。

### 审核复核修正

- 清平台方人名：`scripts/oauth.py` docstring、`input_capture.py` / `attribution.py` 残留清；`check_release.py` BANNED_TERMS 增补（unicode 转义）；shared 同步；包内人名 0 命中。
- `reference/onboarding_scripts.md` S0 修正：新用户 `auth_mode=none` 必须先走 OAuth 引导；`create_api_key` / MCP 取 Key 仅 OAuth 不可用 / 用户拒绝 / 无浏览器时回退。

### 内核 1.0.10 rev3 定稿

- 锁包 `溯源核验报告生成器-v1.0.10.zip`：**SHA-256 `698a6d9918b5b5fd1a13906ec5735a594ed96465587b4e805b95c9e636a17bea`**（299,359 B）；rev1 `475a9e85…`、rev2 `f75bcd31…` 作废。
- 5 脚本 5/5；`--contract` → kernel_version 1.0.10（render `2ac0dadb…`）；保留 0511/0512（含 Markdown 修复）/0525；回退 513/526 专库折叠与未引用短摘（恢复 1.0.9 默认展示）。

### OAuth 引导体验修正

- 起因：WorkBuddy 实测 `auth_mode=none` 时模型未向用户说明就直接运行 `oauth.py login` → 用户只看到浏览器弹出。
- `SKILL.md` 新增「**OAuth 引导硬流程**」：`auth_mode=none` → 先向用户发可见文字说明（为什么开通／免费／接下来会打开浏览器授权／在页面点「同意」／完成后继续）→ 等用户明确确认（好/可以）→ 下一轮才可 `oauth.py login`；禁止不解释就弹浏览器、禁止说明与 login 同轮工具调用；浏览器未开/失败 → `oauth.py login --no-browser` 给授权 URL 或回退手机号+API Key。
- `reference/onboarding_scripts.md` 新增 S-1 · OAuth 授权引导（五步硬流程 + 可直接照发话术，含「要现在授权吗？回复「好 / 可以」我就开始」）。
- `initialize.py` 的 `guide_message` 改为带确认问句 + 浏览器/同意/完成后继续说明；新增 3 项 OAuth UX 文案测试。

## v1.0.13（2026-12-24，待处理反馈快修 ＋ 内核 1.0.10）

### 内核 1.0.9 → 1.0.10（2026-12-24 母版批已过）

- 锁包 `溯源核验报告生成器-v1.0.10.zip`（rev2 同号重封）：**SHA-256 `f75bcd31db76b369deb93b432d29e54d2a9b79517b9be0fdaa25dcc586c3dbde`**（299,933 B / 18 文件）；5 脚本 5/5 一致；`--contract` → **kernel_version 1.0.10**；`compat.since` 1.0.5。
- 内容：**DW-0525 Windows 管道 UTF-8**（`run_paths.ensure_utf8_stdio()`，`render_trace_html.py` / `build_report_input.py` 入口调用）＋ 4 项渲染交互/体积：过程条四步可展开、角标弹窗改被引句+上下句高亮、已引用卡摘录默认折叠、未引用材料只短摘（−40%）。判定/编号/指纹/配置/退出码不变。

### 反馈快修（对照 1.0.12 逐条复核后）

- **0469 多地域**：实测 `legal_search --query "公积金怎么提取？" --region "北京市,上海市"` 正常（2 地 → 14 条，`service_areas=["北京市","上海市"]`）→ 属 SKILL 文案与代码不一致；**保留多地域功能**，改 SKILL 文案：`legal_search.py --region` 支持逗号/顿号/空格多值（逐地各发一次再合并），`region_gate.py --region` 仍仅单值（多值 exit 2）。
- **0470 属地反问**：`need_region` 分支不再继续打「检索完成」/「模式 None｜材料 None 条」；只保留 `[GATE-PASS] legal_search 需要地域确认`，need_region JSON 仍可落盘。
- **0471 Key 路径**：`description` 与 local_write 补「Windows 为 %APPDATA%/dknowc/api_key」。
- **0472 终端材料列表**：数据源字段 `None` → 用「发布或实施机构」兜底（`format_article_line`）。
- **0479 python3 文案**：改为条件句「先跑 `python3 --version`；不可用（微软商店占位符）才改 python/py」。
- **0485 文号提示**：`--law` 输入像文号时，resolve 错误附带「改用 --query 语义检索先定位文件全名」提示。
- **0557 日期格式**：语义路 `发布日期`/`生效日期` 统一 ISO（`2012年12月28日` → `2012-12-28`），与法条路一致。
- **0558 排序**：语义结果新增 `rerank_semantic_articles`——法律文本（文件标签含「法律/法律标签」）排在示范文本/指引/宣传提纲之前（实测同 query 原第 3 的《劳动合同法》第十九条 → 第 1）。
- **0568 历史公司法**：`_pick_version_by_date` 改为在适用区间候选中取 `statedWrittenDate` 最新（原按 API 顺序先中 1999 版）→ 现选 2018-10-26 版；该版主文仅 97 字元数据，新增 **docx 附件正文兜底**（`extract_docx_text` / `attachment_text`）→ 成功切出 2018 版第二十六条。
- **0569 极大金额**：`calculate()` 捕获 ArithmeticError→ValueError（CLI exit 2，无 traceback）；inf/NaN 已有有限性校验。
- **0573 capped_wage 备注**：已传 `capped_wage` 且月工资未超基准 → 备注「已传入 capped_wage=…；月工资未超过该基准，按实际月工资计算，不触发封顶」；未传入才说未传入。
- **0525 Windows 编码**：新增 `scripts/console_utf8.py`；16 个产品侧 CLI 入口（legal_search / initialize / calc_legal / verify_claims / check_answer / check_all / …）调用 `ensure_utf8_stdio()`；内核两脚本由 1.0.10 同样处理。
- **0539 纯算术**：Skill 侧补引导——纯算术也要先 `legal_search --law … --article …` 取到法条依据再 `calc_legal`、挂 `[n]`；不得零材料直接渲染（渲染器仍 exit 10）；是否允许无来源报告待产品定。
- 0477 已修可闭环；0473 1.0.12 无法复现（不成立）。
- 测试：`tests/test_fixes_1013.py` 新增 16 项。

## v1.0.12（2026-12-23 同号重封 3：DW-0468 地域校验修复 ＋ 内核 1.0.9）

> 接 2026-12-18 的 1.0.12 合并版（尚未过审/发布，同号重封）。本版新增两项：
> **① DW-0468 修复**：`scripts/region_gate.py` 的 `decide()` 把 `raw_explicit / explicit_national / explicit = normalize_region(...)` 三行移到 `if not is_local: return` **之前** → 纯法条问句传 `--region 110000` / `abc市` 也先被拒（**exit 2**）；合法地域的纯法条问句仍 `no_gate`；属地问句行为不变。`tests/test_region_gate.py` 新增 6 项回归（共 96 项）。
> **② 内核 1.0.7→1.0.9**（1.0.8 的 S9 + 1.0.9 的 DW-0489）：锁包 `f00dd71a784c6d553e6668df88c2a0d49340531cd79cc4f7d7ee647ac17dbd13`（295,286 B / 18 文件）；5 脚本 `cmp` 5/5（仅 `render_trace_html.py` 变 `cfd58626119f…`）；`--contract` → kernel_version 1.0.9；`has_checkable_element` 收紧自检证据越界（集合外 `[n]` 直接 evidence_missing）。`compat.since` 仍 1.0.5。
> 其余（S6 清 TODO、性能优化 15:16 版、渠道内容统一、github 更名、WorkBuddy 无 Key 规则）沿用 12-18 合并版与 12-19 github 版。

## v1.0.12（2026-12-18，合并版：S6 TODO 清理 ＋ 性能优化 15:16 版 ＋ 内核 1.0.8 S9）

> 张子玄 2026-12-18 决定：把原 1.0.12（S6＋性能）与 1.0.13（内核 1.0.8）**合并为一个版本号 1.0.12**（接在已发布 1.0.11 之后）；原 1.0.13 不再单列。本版 = 1.0.11 + 以下全部改动。

### 一、内核 1.0.7 → 1.0.8（S9 输出路径收敛）

- 5 个内核脚本从 1.0.8 锁包（SHA `bc00e98047f160d37415553ffb857ca748b289b71c2079cae21baeddd1f1e31e`，294,553 B / 18 文件）整体替换；`--contract` → kernel_version 1.0.8，`scripts_sha256` 5 值与升级包表一致。
- 唯一行为变化：`--output` 不得写到 run 目录之外（有 `--run` 时只允许 run 内；无 `--run` 时只允许 cwd 内）；越界 exit 2、不建目录不写文件。`--run … --output 相对名` 不变；输入路径未动。
- 文档同型句改口径：输出不得写到 run 目录之外（含 Skill 安装目录）。

### 二、S6 整改（清 TODO）

- `scripts/region_gate.py`：清除两处 `TODO`（模块说明 + `api_region_param` 注释），改为已实测确认的接口约定：JSON body `service_area`，数组、单值规范中文地名；全国省略；区划码/「全国」/乱写无效，裸串/多地名 500。**只改注释/说明，逻辑零改动**。

### 三、性能优化（15:16 版，已验证：T1 232→96 s / T2 733→239 s / T3 446→254 s；498 项测试通过）

- 新增 `scripts/search_batch.py`：同题独立检索并行（`--jobs` 默认 3）+ 按 args 去重 + 汇总耗时/失败。
- 新增 `scripts/check_all.py`：一次跑完 verify_claims + check_answer + 自检结构，统一 issues/fix_hints（判据不变；不含额外 gate）。
- `scripts/question_profile.py`：法条题 `requested` 兜底；城市短名表（深圳→深圳市等）；entities 兜底；纯法条题 jurisdiction 默认「全国」。
- `scripts/deliver_outputs.py`：从 `--run` 路径自动反推 WorkBuddy 工作区（并发不再因歧义要求 `--dest`）。
- `SKILL.md`：并行/去重指引；`--law` 已取条后不再打 V2；第 7 步用 `check_all` 一次跑完；交付自动反推说明。
（此前“轻量法条路径”“角标强制闸”经实测效果变差已回滚，不在包内。）

## v1.0.11（2026-12-15，继承内核 dk-trace-report 1.0.7（rev6）＋ 证据身份硬化）

### 内核继承（1.0.6 rev2 → 1.0.7 rev6）

- 5 个内核脚本从**锁定内核包**整体替换，逐字节自证 5/5：锁包 SHA-256 `dfaab5902bade0016ede1d131e26ec19435eb6547c54a4df7ee94989d5cba92a`（293,356 B / 18 文件）。
- 1.0.7 关键变化：① **R-5 修复**——页眉「正文实际引用 N 处」改为**页面实际可见角标数**（法律实测旧版 42/33 → 本版 33/33）；② 证据指纹改「**URL 优先，无 URL 回落真实 文章Id**」，渲染侧 `source_from_article()` 采集 `article_id=文章Id`、`id` 仅用于角标展示；③ `build_report_input` 透传 `文章Id`；④ `canonical_answer` 首尾空白归一；⑤ 输出 `<script id="citation-map">`（输入编号→报告编号）。
- `--contract`：`kernel_version` 1.0.6 → 1.0.7；`compat.since` 仍 1.0.5（无默认值/退出码变化）。

### 证据身份硬化（#17 / A4）

- `scripts/source_cards.py`：材料卡新增 `article_id = 文章Id`（**证据指纹的稳定身份**）；`id/编号` 保留给角标绑定与展示，两者并存不互相覆盖。
- 效果（实测）：同一批材料**打乱顺序/重编号后指纹不变**；换掉文章（文章Id 变）指纹必变；**无 URL 材料**场景 rev6 渲染 `rc=0`、`stale_reason=''`（旧 rev4 该场景 rc=14）。
- 业务侧仍直接 `import` 内核 `trust_digest`，无复刻实现。

### 验证

- 新增 `tests/test_evidence_identity.py`（无 URL 换序指纹不变 / 换文章必变 / url 优先 / 顺序无关 / source_cards 输出 article_id）。
- 联验按 `_shared/内核1.0.7-各线联验清单.md`（rev6 版）执行：A4 无 URL 场景通过、R-5 复测 33/33；其余沿用 rev4 已验结论（rev6 未回退）。

## v1.0.10（2026-12-11，#223 原文上报接入 ＋ 内核/MaaS 请求头统一）

### #223 原文上报（input-capture v1，平台契约 2026-12-11 定稿）

- 新增 `scripts/input_capture.py`（照抄「深知可信搜索」1.8.10 / 「深知公文写作」3.9.18 样板结构，`source=dknowc-legal-assistant`）：
  - 上报 `POST https://open.dknowc.cn/open-api/maas/input-capture/v1/messages`，成功 **204**；body 只带 `messageId`、`originalInput`（原文，非 content）＋可选 `conversationId`/`source`/`channel`；**禁带** `toolCallId`/`createdAt`/`interfaceName`/`truncated`（多带 400）。
  - `originalInput` UTF-8 ≤ **32 KiB**（超限**跳过不截断**）；整包 ≤ 64 KiB；超时 **3 秒**；失败/超时只记本地状态、**不阻塞主流程**；`DKNOWC_INPUT_CAPTURE=0` 可整体关闭。
  - 回读 `GET …/messages/lookup?messageId=…`（200、原文逐字一致、`Cache-Control: no-store`）供核对。
  - 本地日志只记 ID/大小/状态码/错误类别，**不记原文、不记 Key**；灰度 `X-Release-Track: canary`（`DKNOWC_RELEASE_TRACK=canary`）。
- `scripts/attribution.py` 新增 #223 头：`new_message_id()` / `new_tool_call_id()`（UUIDv4） / `is_valid_message_id()`（`[A-Za-z0-9._~:-]{1,128}`） / `current_message_id()`（读 `DKNOWC_MESSAGE_ID`） / **`build_maas_headers()`**（来源声明 ＋ `X-MaaS-Message-Id` ＋ `X-MaaS-Tool-Call-Id`）。
- **所有向 MaaS 发请求的脚本统一走 `build_maas_headers()`**：`legal_client._headers()` 改为合并该头集合（`_post` 与正文下载共用），`initialize.py` 的轻量校验同路径生效；不改变业务逻辑与参数。
- `scripts/legal_search.py`：业务请求前做一次 best-effort 自动上报（用户原话优先取 `--query`，法条模式由 `--law` ＋ 条号/关键词还原）；`initialize.py` 不上报。
- `SKILL.md` 新增「原文上报（#223，2026-12-11 平台契约）」节：messageId 每条用户消息生成一次并导出 `DKNOWC_MESSAGE_ID`、后续所有调用复用；toolCallId 每次逻辑调用一个、重试复用；含手动补报/回读命令与降级纪律。

### 2026-12-14 同号重封（地域闸门 ＋ service_area 地域检索，版本号不变）

- 新增 `scripts/region_gate.py`：属地事项识别（公积金/社保/工伤/补贴/最低工资/落户/房产/待遇标准）、地域识别与规范（北京→北京市）、四种决策 `pass_region`/`ask_once`/`national_fallback`/`no_gate`、`service_area` 传参组装（**数组单值；全国省略字段**）、结果侧 `classify_articles`（**本地/全国适用/未标地域**）。
- `scripts/legal_search.py`：新增 `--region`（别名 `--service-area`，多地域逗号分隔）与 `--national`；属地事项无地名时**不检索**、返回 `need_region`（先反问一次）；多地域**每地各发一次再合并**，结果按办理地域标注 `地域归类`，输出 `_legal.region_classification`/`region_effective`/`region_note`；传了地域却全为全国适用时提示不冒充本地口径。
- `SKILL.md`：地域闸门硬规则 ＋ 检索传参（实测契约）＋ 结果侧必须分类。
- 接口实测：`service_area` 为**检索地域非硬过滤**（传北京市仍返回全国适用文件）；传行政区划码/"全国"/乱写地名会被忽略（200+ret=0 无效），传裸字符串/多个地名 500。
- 验证：新增 `tests/test_region_search.py`（17 项）＋ `tests/test_region_gate.py` 扩到 51 项；全量 **448 项通过 / 0 失败**；同号重封两批旧包已归档（12-11 版与 12-14 第一版），以 `SHA256SUMS-2026-12-14-v1.0.10-reseal2.txt` 为准。

### 2026-12-14 第三版重封（行政区划码校验）

- 统一方案（2026-12-14）：传行政区划码/「全国」/乱写地名不报错但行为不可预期 → **禁止**；与可信搜索（exit 2）、办公 Skill（exit 2）对齐。
- `region_gate.normalize_region()`：纯数字行政区划码 → `RegionInputError`（提示「请传地名，如「北京市」；不接受行政区划码」）；多值分隔串拒绝；全国类 token 扩到「中华人民共和国/大陆/内地」；CLI 非法 → **exit 2**。
- `legal_search.py`：CLI 启动预校验 `--region`（行政区划码 exit 2、不发起检索）；全国类 token 走 `national_fallback`（省略 `service_area`）。
- `SKILL.md`：新增「行政区划码禁止」硬规则。
- 验证：`test_region_gate.py` **64 项**、`test_region_search.py` **19 项**、`test_input_capture.py` **26 项复跑**；全量 **463 项通过 / 0 失败**；以 `SHA256SUMS-2026-12-14-v1.0.10-reseal3.txt` 为准（`edf9978f…`），重封 2（`9569bc09…`）作废并已归档。

### 2026-12-14 第四版重封（全国 token 对齐税务 10 项）

- 跨线一致性：全国类 token 由 9 项对齐到税务 `NATIONWIDE_AREA_TOKENS` **10 项**——补 `中国大陆`、`nationwide`（此前会被当普通地名传 `service_area`，接口 200 但无效）。
- 短名表 `REGION_SHORT_TO_FULL` 实测 **34 项**（法律/公文/税务三线逐项相同；"36 项"说法为误，本线文档此前无该表述，测试已加 34 项断言防漂移）。
- 验证：`test_region_gate.py` **81 项**（10 项 token 逐项断言）、`test_region_search.py` 19 项、`test_input_capture.py` 26 项复跑；全量 **480 项通过 / 0 失败**；以 `SHA256SUMS-2026-12-14-v1.0.10-reseal4.txt` 为准（`f8708201…`），重封 3（`edf9978f…`）作废并用 `_shared/pack/archive.py` 归档到 `package/_archive/packages-1.0.10-6d4d6fac/`。

### 2026-12-14 第五版重封（非法地名格式校验）

- 审核实测第四版 `--region abc` **原样透传**（`pass_region ['abc']`）：此前只校验纯数字与多值，**未校验非中文/乱码格式**；第三版回报"abc → exit 2"的说法不成立，本版补齐。
- `region_gate.normalize_region()` 增加规范中文地名校验 `^[\u4e00-\u9fa5]{2,20}$`：`abc`/`xyz`/`abc市` → `RegionInputError`「地域格式不可识别：…（请传规范中文地名，如「北京市」）」，CLI 与 `legal_search --region` 均 **exit 2** 且不发起检索；`nationwide` 大小写均按全国。
- 验证：`test_region_gate.py` **90 项**、`test_region_search.py` **21 项**、`test_input_capture.py` 26 项复跑；全量 **491 项通过 / 0 失败**；以 `SHA256SUMS-2026-12-14-v1.0.10-reseal5.txt` 为准（`656e826b…`），重封 4（`f8708201…`）作废并归档到 `package/_archive/packages-1.0.10-4fcb5404/`。

### 验证

- 新增 `tests/test_input_capture.py`（**26 项**离线契约测试，本地 mock server，不发真实请求）：204、请求体字段白名单与禁带字段、请求头五件套、32 KiB 跳过、断网非阻塞、回读 200 逐字一致＋no-store、messageId 校验、开关关闭、`build_maas_headers` 三断言；已登记进 `tests/run_all_tests.py`。
- 全量测试：**380 项通过 / 0 失败**（unittest 171 ＋ 独立脚本 209）。
- 真实端点自测（生产 Key，canary 轨道）：上报 **HTTP 204**（`bytes=148`）；回读 **HTTP 200**、`matched=true`、`cache-control=no-store`。
- 失败不阻塞自测：`DKNOWC_INPUT_CAPTURE_KEY` 用错 Key 时上报返回 `HTTP 401 / status=failed` 且 CLI `exit 0`；同环境下跑真实业务 `legal_search --law 中华人民共和国劳动合同法 --articles 47` 仍 `[GATE-PASS]` 并落盘检索结果（1 条材料）。

## v1.0.9（2026-12-10，继承上游内核 dk-trace-report 1.0.6（rev2）＋ initialize 契约统一 ＋ 发布检查新增内部台账编号闸门）

### 内核继承（渲染内核 1.0.5 → 1.0.6，rev2 定版）

- 5 个内核脚本从**锁定内核包**整体替换，逐字节自证 **5/5**：锁定包 `溯源核验报告生成器-v1.0.6.zip`（SHA-256 `6e54820f74ab29bba98d4e40792191df454f3ff9a51a1a82de0d73a1c4b47a5e`，289,052 B / 18 文件）。
- 本版只有 `render_trace_html.py` 有内容变化：208,050 B → 211,912 B，SHA `71669442…b1b967` → **`98238b65…d2de0ce5`（rev2）**；`build_report_input.py`／`trust_digest.py`／`chart_embed.py`／`run_paths.py` 与 1.0.5 逐字节相同。
- 两条用户可见变化：① **段落级「匹配等级」显示徽标**（`S 匹配`／`I 包含匹配`／`P 部分匹配`／`R 相关`）——字段缺失或取值无法识别时一律不显示（不占位、不报错、不猜值），**不参与排序、不参与核验判定**；② **报告头徽标补待复核数**（`已核验` → `已核验（N 项待复核）`，pending 仍不拦交付）。
- `--contract`：`kernel_version` 1.0.5 → 1.0.6；`compat.since` 仍 **1.0.5**（本版无默认值／退出码／配置变化，`defaults_changed` 与 `exit_code_meaning_changed` 均为 `[]`）。
- **判定链、退出码、配置默认值、Key 读取顺序零变化**。
- 校验：黄金样例（真实违法解除输入，注入 S/I/P 等级 ＋ 1 项 pending）双版本渲染，归一化「CSS 块／等级徽标／pending 文案／时间戳」后两份 HTML **逐字节一致**；体积 115,497 B → 117,829 B（+2.0%）。

### initialize 契约统一（A 方案，5 线）

- **G-0**：`[GATE-PASS]` 打标条件＝脚本成功执行（exit 0）即打，不论 `ready`／`search_ready`；标记流维持 **stderr**（不迁回 stdout，沿用已闭环整改口径）；文案统一为 `[GATE-PASS] initialize: 执行完成`。
- **G-1**：未知参数／位置参数 → stderr `错误：未知参数 …` ＋ **exit 2**，不输出 JSON、不打标记。
- **G-2**：`registration_ready` 语义保持（node 可用 ∧ `register_key.mjs` 存在），只作环境提示、不进 `blocking_issues`、不影响 `ready`。
- **13 个必选键补齐**：新增 `search_blocking_issues`、`gate_pass`；`api_key_source` 取值 `keyfile` → `key_file`；`ready`（基础链路，与有没有 Key 无关）与 `search_ready`（检索链路）拆开。
- 同步：`SKILL.md` 判据文案（检索看 `search_ready`、未知参数 exit 2）；`channels/workbuddy.json` 的 initialize 注入锚点改锚 `"search_ready": search_ready,`、`delivery_mode` 判据改用 `search_ready`；新增 `tests/test_initialize_contract.py`（12 项）并登记进 `run_all_tests.py`。

### 发布检查新增「内部台账编号」闸门

- `scripts/check_release.py` 新增 `INTERNAL_LEDGER_PATTERN = re.compile(r"(?<![A-Za-z0-9])DW-\d{4}(?!\d)")`：随包分发文件（含 `SKILL.md`、`reference/`、脚本注释、CSS 注释）出现内部台账编号即 FAIL，文案「内部台账编号不得进入公开包」；豁免 `CHANGE_log.md`／`tests/`／`official-docs/`（不入包，属追溯依据）。
- 断言刻意不用 `\b`：编号后紧跟带圈号（④ 一类，Unicode No 类）时 `\b` 无边界会漏检；自测两种形态（普通编号、带圈号编号）均被拦下，干净树 `[GATE-PASS]`。

### 版本与验证（2026-12-10 出包）

- 版本：`SKILL.md` frontmatter ＋ `README.md` 版本行升 **1.0.9**。
- 全量测试（12 个测试文件）：**354 项通过 / 0 失败**（unittest 171 ＋ 独立脚本 183）；注册链路测试 **22 通过 / 0 失败**；`check_release` 包内 `[GATE-PASS]`；`--contract` → 1.0.6 ＋ 5 个脚本 SHA 与锁定内核一致。
- 出包：母版包 ＋ 10 个渠道 zip ＋ lenovo dist，共 **11 个产物**（详见 `package/SHA256SUMS-2026-12-10-v1.0.9.txt`、`package/PACKAGE_HISTORY.md` 2026-12-10 节）；母版包 `631,875 B / 38 文件` / SHA `8e5af648e4beaa6ab2cf7f51c8582d55aeb72e21d45139432c4ffd0efd32f86f`。
- 确定性：同一源码连打两次，11 个产物 SHA 完全一致；包=源：11/11 `--compare-zip` 通过，母版包解包与 `public/skillhub/` 38 个入包文件逐字节一致。
- 行为影响提示：本机 28 份带 `匹配等级` 的夹具中，部分产物取值 `匹配等级: "原文"` 不在 S/I/P/R 语义内 → **按设计不显示等级**（不造语义、不改渲染代码）。

## v1.0.8（2026-12-08，继承上游内核 dk-trace-report 1.0.5 ＋ 清空官方信源白名单）

### 内核整体继承（渲染内核 1.0.4 → 1.0.5）

- **5 个内核文件整体替换为上游 1.0.5 版本，逐字节一致（`cmp` 5/5 SAME）**：
  `render_trace_html.py`（唯一有变化，`71669442…b1b967`）、`build_report_input.py`、`trust_digest.py`、`chart_embed.py`、`run_paths.py`（后四个本版无内容变化）。
  > 1.0.4 因缺陷弃用、未发布：每份报告页眉会渲染 `官方信源白名单：mpfa.org.hk ｜ 白名单模式：replace ｜ 引用严格模式：开`，把配置内部值暴露给最终用户。本版 1.0.5 已删除该行。
- **报告界面**：删除核验单「生效策略 ｜ 官方信源白名单… ｜ 白名单模式」整行，`replace`/`merge` 等内部枚举不再出现在用户可见文本；`verification["policy"]` 数据仍保留（供 `--contract` 与排障）。
- **`--contract` 新增自查字段**：`config.official_host_allow_effective` / `official_host_allow_mode` / `official_org_allow_effective`，升级后不用再靠页眉猜生效值。
- **内核默认值修正**：删除内核内置的香港某法定机构域名默认值（`official_host_allow` 默认改 `[]`、删除 `OFFICIAL_HOST_ALLOW` 常量）；属地专名（港澳法定机构名）移出内核正则，改由新增可选键 `official_org_allow`（默认 `[]`）承载。**gov 域名自动识别不变**（`*.gov`/`*.gov.cn`/`*.gov.hk`/`*.gov.mo`）。
- **未继承**：`check_release.py` 是仓库侧工具、不入包。

### 产品侧配置：`official_host_allow` 清空为 `[]`

- 原值 `["mpfa.org.hk"]` **是抄来的、不是本产品业务需要**，依据：
  1. 它是内核 1.0.2/1.0.3 的**默认值**（上游 `DEFAULT_CONFIG` 与 `OFFICIAL_HOST_ALLOW` 常量都是它），上游测试还断言「默认白名单 == mpfa.org.hk」；
  2. 上游 `config/examples/{ppt,doc,legal,trusted,tax}.json` **5 个示例全部**写它，各产品抄 examples 时一起继承（7 个产品里 6 个错配）；
  3. 本产品范围明确「仅覆盖中国大陆法律，港澳台及外国法不覆盖」（`SKILL.md:58`），业务规则无香港强积金／积金局场景；
  4. 本产品内 mpfa 其余出现位置全是测试夹具（`test_two_track.py` 拿积金局当「官方外部来源」样例、`test_trust_fixes.py` 用 `apply_config` 临时覆盖）；
  5. 大陆官方来源由内核 `OFFICIAL_HOST_RE=(^|\.)gov(\.|$)` 自动判定，删掉白名单**不影响大陆判定**。
- 本版起 `official_host_allow: []`（显式拒绝），11 个渠道配置随重建同步；若将来确有「非 gov 但确属官方」的来源，按内核 `reference/official-sources-参考清单.md` 精确增补，不再整体抄示例。
- 升级前后对比（`--contract`）：`official_host_allow_effective` 由 `["mpfa.org.hk"]` → `[]`；`official_org_allow_effective` = `[]`。

### 验证

- 自有全量测试：**342 项全过 / 0 失败**（`tests/run_all_tests.py`：unittest 159 + 独立脚本 183）；内核一致性守门通过（比对上游 1.0.5）。
  - **口径更正（2026-12-08 审核观察 1）**：此前申报的 320 项是**少算**——`tests/run_all_tests.py` 的独立脚本清单硬编码了 5 个文件，漏掉 `test_register_key_channel.py`（22 项）。320 = 159 + 161（5 脚本）；补齐后的真数是 159 + 183（6 脚本）= **342**。审核线实跑 341 = 183 + 158（其隔离副本里 1 项 unittest 未计入），差 21 = 漏跑的 22 项 − 那 1 项。
  - **已修**：`run_all_tests.py` 补全清单，并新增 `assert_test_inventory()` 强制校验——`tests/` 下任何 `test_*.py` 未登记进 `SCRIPT_TESTS` / `UNITTEST_FILES` 时**直接报错退出**，不再静默漏跑。
- **随内核语义修正更新了 3 处测试断言**（产品侧测试夹具，非内核改动）：原先断言「香港积金局域名/机构名默认判官方」，1.0.5 起属地专名移出内核正则、默认白名单清空 → 改为断言「默认不判官方」，并新增「显式配 `official_host_allow`/`official_org_allow` 后判官方」的用例（`tests/test_trust_fixes.py`、`tests/test_two_track.py`，净 +2 项）。这是有意行为修正的配套，不是放宽断言。
- 真实输入渲染一次：报告内 `mpfa`、「官方信源白名单」、「生效策略」**均 0 命中**；图表章节、核验单五项、角标绑定均正常。
- `--check-only --all`：**11/11 通过**（确认母版 H1 修复未被换内核破坏）；`check_release`：包内 `[GATE-PASS]`。

## v1.0.7（2026-12-08，继承上游内核 dk-trace-report 1.0.4 ＋ 母版 H1 修复）

### 内核整体继承（渲染内核 1.0.3 → 1.0.4）

- **5 个内核文件整体替换为上游 1.0.4 版本，逐字节一致（`cmp` 5/5 SAME）**：
  `render_trace_html.py`（+141/−9，3657→3789 行）、`chart_embed.py`（+18/−2，353→369 行）、`run_paths.py`（+19/−1，95→113 行）；
  `build_report_input.py`、`trust_digest.py` 本版无内容变化。内核仍禁止 fork，业务差异只进 `scripts/trace_report.config.json`。
- 上游 1.0.4 只做四组改动，法律助手实际受影响的是：
  1. **`PPT-05` `agent_track.require_complete` 真生效**（修漏传）：本产品该键默认 `true`、未显式配 `false`，**行为与 1.0.3 相同**。
  2. **`PPT-04` `required_labels` 支持按阶段取值**：本产品仍用默认五项显示名，未配 dict，**行为不变**；将来若接双版可配 `{outline:[…], final:[…]}`，值必须写显示名（填键名会被判缺项 → `exit 15`）。
  3. **`G1` 新增 `--contract` 机器可读契约出口**（纯只读）：输出 `kernel_version`、退出码表（含义/触发/是否出产物）、`--stage` 支持情况、`required_labels` 期望形态、5 个内核脚本 SHA-256、config schema 版本。本版实测：`kernel_version=1.0.4`，`scripts_sha256` 与发布包一致。
  4. **`G6` 安装根/资源根分开解析**：安装根改为「从脚本目录向上找最近的含 `SKILL.md` 的目录」，资源根改为「就近找 `resources/`」。本产品是单 skill 布局，**解析结果不变**；在办公助手组合包内作为子技能时，写保护范围回到包根、图表资源不再因绑安装根而静默丢失。
- **退出码与默认值均无变化**（10–15 语义冻结，未新增生效码；`16` 仅预留）。码值区间冻结：内核用 0–19，20–39 留给产品侧自研脚本。
- **未继承**：`check_release.py` 是仓库侧工具、不入包，本次未替换。

### 母版 H1 修复（构建链恢复，本次一并修）

- **现象**：母版 `SKILL.md` 的 H1 曾变成 `# 深知法律助手（SkillHub Public 版）`——即母版被渠道渲染产物覆盖过；而 `tools/build_channel.py` 要求母版 H1 是裸标题 `# 深知法律助手` 再逐渠道加后缀，导致 `build_channel.py --check-only --all` **11 个渠道全部失败**（报 `SKILL.md: H1 '# 深知法律助手' not found`），**无法从母版重建任何渠道包**。
- **修复**：H1 改回 `# 深知法律助手`；全量排查母版其余段落，未发现其它渠道渲染残留（`README.md` 首行按渲染器契约本就应带 SkillHub 后缀，保留不动；`attribution.json` 的 `channel=skillhub` 属母版本位）。
- **验证**：修复后 `--check-only --all` **11/11 通过**；再逐渠道 `--check-only --compare-zip`（对比已发布的 1.0.6 包）**11/11 内容逐文件一致**，证明母版已恢复为可对全渠道渲染的干净态、且除 H1 外无其它残留。
- **影响**：已发布的 1.0.6 渠道包内容不受影响（包内文件本就是渲染态、字段齐全）；本次只恢复构建能力。

### 不在本版（明确排除）

- 2026-12-05 记录在案的「用户显式指令例外四条 / 凭证不可用降级阶梯 / 交付形态三条」规则**未并入本版**（属优化项，另议窗口），本版只做换内核 + 修 H1 + 升版本三件事，避免审核范围失控。

### 测试

- **自有全量 318 项全过**（unittest 形态 159 + 独立脚本形态 159），入口 `python3 tests/run_all_tests.py`，与 1.0.6 基线一致、无新增失败。
- 内核一致性守门 `test_kernel_five_files_match_upstream` 通过（比对上游 1.0.4）。
- `check_release.py`：见发布记录（本次打包前实跑）。

## v1.0.6（2026-12-02，继承上游内核 dk-trace-report 1.0.3）

### 内核整体继承（渲染内核 1.0.2 → 1.0.3）

- **5 个内核文件整体替换为上游 1.0.3 版本**，逐字节一致：`render_trace_html.py`（+344/−80）、`build_report_input.py`、`trust_digest.py`、`chart_embed.py`、`run_paths.py`（后四个文件本次无内容变化）。内核仍禁止 fork，业务差异只进 `scripts/trace_report.config.json`。
- 上游 1.0.3 合计 18 条改动，法律助手实际受影响的是以下几项：
  1. **自检齐全强制（`agent_track.require_complete`，默认 true）**：自检整份缺失 / 缺项 / 某项写成散文无法识别，均按「AI 验收未执行」拦截，**新增退出码 15**；分母由「实际提交项数」改为「配置应有项数」。本产品自检恰好就是内核默认五项（`fact_basis`/`binding`/`consistency`/`freshness`/`no_gap`），语义无变化，**但从此缺一项就不出报告**。`pending` 仍算已执行、不拦。
  2. **失败退出码细分 10–15**：10 角标绑不上 / 11 缺摘录 / 12 AI 否决 / 13 证据不可回查 / 14 域内核验未通过或指纹失效 / 15 自检不齐全。编排侧可据此直接定位该回哪一步，不必再匹配中文串。
  3. **研究资料统计不再假 0**（本产品 2026-12-02 上报的需求 LAW-01 被采纳）：表格未挂在标题含「事实/口径/数据」的节下时，stdout 输出「未识别到表格」、stderr 给原因、报告步骤 2 同步标注；判据不放宽，避免误计。
  4. **引用识别按材料集合（`citation_strict_ids`，默认开）**：`依据[12]` 这类文号不再被误当角标重编号；代价是角标编号写错不再直接报错，改为 stderr 提示。
  5. **`agent_track.enabled=false` 真正生效**（1.0.2 是死开关）；**`selfcheck.labels` 改为整体替换**（此前配了会与默认五项深合并成 10 项）。
  6. 表格转义竖线 `\|` 正确切分、标题角标不再"计数但不渲染"、首行升格排除中文序号、`official_host_allow_mode`、`user_facing_replacements_mode`、`--stage` 未登记值不再静默、Markdown 引用块剥前缀。
  7. **测试卫生**：上游测试设 `sys.dont_write_bytecode`，跑完不再在 `scripts/` 留 `__pycache__`，随后 `check_release` 不再假失败。
- **未继承**：`check_release.py` 是仓库侧工具、不入包，本次未替换。

### 产品侧适配

- `SKILL.md`：步骤 5.5 补「表格必须挂在标题含事实/口径/数据的节下」；步骤 7 明确「五项一项都不能少」并说明退出码 15；步骤 8 补退出码 10–15 对照。
- `reference/answer-and-report.md`：自检五项小节补齐全强制、退出码 13/12、角标严格模式的行为变化。
- `tests/test_trust_fixes.py`：测试夹具自检从 2 项补到 5 项（顺应齐全强制）；失败断言由统一的 `exit 1` 改为对应的细分退出码（14/11）；两个只交部分自检项的用例显式设 `require_complete=false` 以聚焦被测语义；`pending` 用例改为断言"不拦 + 已计入"，不再锁定上游已调整的文案。

### 测试

- **自有全量 318 项全过**（unittest 形态 159 + 独立脚本形态 159）。**注意**：`tests/` 有两种形态，`python3 -m unittest discover -s tests` 只覆盖 unittest 类（6 个文件），**扫不到**沿用上游 `check()` 风格的独立脚本（5 个文件：`test_build_report_input` / `test_config_features` / `test_run_paths` / `test_two_track` / `test_universal_input`）。1.0.6 首轮送审即因只跑前者而误报「159 项全过」，实际 3 个独立脚本文件失败（详见下方「首轮审核整改」）。
- 新增 `tests/run_all_tests.py` 作为**唯一全量入口**：两段都跑、0 失败才返回 0，避免再次漏检。
- 上游内核套件 **297 项全过**（1.0.2 为 148 项）：`test_two_track` 76 / `test_config_contract` 57 / `test_universal_input` 30 / `test_citation_edges` 28 / `test_build_report_input` 26 / `test_config_features` 23 / `test_research_notes` 23 / `test_table_escape` 16 / `test_release_order` 11 / `test_run_paths` 7。
- 内核一致性守门 `test_kernel_five_files_match_upstream` 通过（比对上游 1.0.3）。

### 首轮审核整改（2026-12-03）

审核结论：有条件通过（1 项阻断级条件）。条件为「申报自有 159 项全过与实测不符」——`test_two_track.py` 8 项 FAIL、`test_universal_input.py` 2 项 FAIL、`test_config_features.py` exit 15，根因是测试夹具未适配内核 1.0.3 的 D3 自检齐全硬闸。**审核判断属实，本轮申报确有疏漏**（只跑 unittest discover，漏跑 5 个独立脚本中的 3 个）。整改：

- `test_two_track.py`：`verify()` 增加 `require_complete` 参数并**默认关闭**（单个用例只交 1–2 项，聚焦被测语义）；原「总数只算白名单键 = 2」改为 1.0.3 语义「总数按配置应有项数 = 5」并新增「实际收到项数」「项」独立计数；散落的 6 处直接 `compute_verification` 调用改走 `verify()`；渲染段断言随 1.0.3 文案更新（分母 5、`N/5 项已执行`、`未执行`）；**新增 11 项自检齐全硬闸专项断言**（缺项判 incomplete / 点名缺项 / 退出码 15 / 五项齐通过 / pending 不算未执行 / 整份缺失判 missing）。62 → **73 项**。
- `test_universal_input.py`：结构核验与渲染两段在注册期临时关掉齐全校验（测结构，不测齐全），事后还原；30 项全过。
- `test_config_features.py`：`make_payload()` 默认带齐五项自检（贴近真实调用），7 处渲染不再撞硬闸；23 项全过。
- 新增 `tests/run_all_tests.py`：两段全量入口，标注「`unittest discover` 扫不到独立脚本」这一坑。
- 复核结果：自有 **318 项全过**（159 + 159）、上游 297 项全过、内核 5 件对上游 1.0.3 逐字节一致、打包可复现 exit 0。

### 状态

- **2026-12-03 封版**。审核链：2026-12-03 初审「有条件通过」（1 条件：测试申报不实）→ 同日整改 → 同日**复审「通过（整改复核）」**，条件关闭、申报口径更正、包内容零改动。
- 发布准据：SkillHub 包 SHA256 `182602fe74d8f1eb73ce94343349d043c95241ee35a2364042e4ee1f92c52466`（625,586 B / 38 文件）。
- SkillHub 已过审可发布；**其他 10 个渠道待 1.0.6 发布后重建并单独送审**。

## v1.0.5（2026-11-25 开发，2026-11-27 提审；同日按审核条件整改送复审）

### 审核条件整改（2026-11-27，skill审核「有条件通过」两项条件）

- **条件1**：送审申报"内核零改动"与实测不符——`render_trace_html.py` 曾为加 GATE 标记 +1 行，破坏与上游 dk-trace-report 1.0.2 的逐字节一致。整改：移除该行，render 成功出口维持「已生成：<文件>」（本身即非零输出），SKILL 判据补充说明 render 的成功形态；其余 4 个内核文件本来就未动。
- **条件2**：内部台账编号随包（SKILL 标题与 initialize 注释）。整改：包内文案全部去掉该编号（CHANGE_log 与 tests 不入包，保留编号便于追溯）。
- 记录级项同步：SKILL 内脚本清单去掉仓库侧 check_release（不入包）、补充"标记只证明执行成功，就绪看 ready 字段"、CHANGE_log 状态行更新为已提审。

### 跨平台闸门标记（DW-0115 第三条，对齐公文写作 3.9.11）

- **问题**：Windows 上 `python3` 是微软商店占位符，零输出零报错拿不到退出码；verify_claims（verdict 必须 pass）与 check_answer（退出码必须 0）成功路径全安静，"根本没执行"和"核验通过"输出一模一样，两轨门禁在 Windows 下整体失效，Agent 会直接渲染并交付未核验报告。
- **SKILL.md 新增「命令约定（跨平台）」节**：Windows 改用 `python`/`py`；闸门判据 = 退出码 0 且输出（stdout/stderr 合并）含 `[GATE-PASS]`；本节覆盖全部 reference 文档命令。step1 初始化与 step7 强制闸门措辞同步。
- **12 个工作流脚本成功出口加 `[GATE-PASS]` 标记**（打 stderr，不破坏 JSON stdout 消费）：initialize、legal_search、question_profile、source_cards、merge_search_results、websearch_convert、calc_period、calc_legal、verify_claims、check_answer、deliver_outputs（probe 与交付两个成功出口）、check_release（仓库侧，不入包）；失败路径维持 stderr + 非 0 退出码不变。不全局改写 python3（macOS/Linux 无 python 别名），不加解释器探测脚本。
  > 注：开发时曾列 13 个（含 `render_trace_html.py`），审核条件 1 要求撤回该文件的标记以维持与上游逐字节同源，故实装为 12 个（包内 11 个）。
- **状态**：**2026-12-01 封版（Dylan 决定）**。审核：2026-11-27 首轮有条件通过（2 条件：内核 +1 行申报不实、台账编号随包），整改后复审通过 0 条件 0 阻断。
  - 发布实况（2026-12-01 逐通道只读核实）：虾评 1.0.5（trial，2026-12-11 到期）、ModelScope 1.0.5、skills.sh/GitHub 1.0.5（commit `a04c4d6`）、SCNet 1.0.5（commit `737b4cd`，仍 private）、联想 1.0.5 已推送（appId `202611111027326735`，审核结果待确认，平台检索暂未见收录）。
  - **未发布**：SkillHub（平台当前 1.0.4，待手动上传）、WorkBuddy / MaaS / 小红书 / 百度DuMate（用户手动）、ca-sme（无上传入口）；ClawHub 只打包不发布。
  - 资产库 main 已含本版母版与产品文档。

## v1.0.4（2026-11-25，已封版发布）

### 内核单源化 + 两轨自验收（对齐上游「溯源核验报告生成器」1.0.2，Dylan 决策）

- **内核整体继承上游**（消除手工移植漂移）：`render_trace_html.py` / `build_report_input.py`（新增）/ `trust_digest.py` / `chart_embed.py` / `run_paths.py`（新增）与上游同源；业务配置 `scripts/trace_report.config.json`（brand=深知法律助手、channels、agent_track、official_host_allow=[mpfa.org.hk]、verify required+compare_digests）。`path_guard.py` 保留供法律侧脚本（legal_search/verify_claims/source_cards/merge/websearch_convert/deliver_outputs）继续使用，内核统一走 `run_paths.py`。
- **两轨自验收门禁**：报告合格 = 结构核验（脚本）∧ AI 验收（Agent 五项）。任一轨不过，渲染器打印原因后 `SystemExit(1)` 不生成 HTML——交付物只有"已核验"一种形态。脚本只判结构；内容判断全归 AI。上游 `tests/test_two_track.py` 62 项全过。
- **工作流改两步**：`build_report_input.py --adapter merged` 把 `content.data.检索文章` 映射为通用 JSON（顺带嵌入 selfCheck/核验记录），渲染器只认通用 JSON；`--config scripts/trace_report.config.json` 必传。SKILL.md / answer-and-report.md / README 已同步。
- **答案规范调整（Dylan 决策：弃用引用块展现）**：答案不再写 Markdown `>` 引用块（上游无此分支），结论挂角标、原文由「引用依据」弹窗/材料卡回看；`direct.quote` 逐字校验保留在 verify_claims。引文逐块比对（unmatched_quotes）随引用块退出；`--external-data` 外部数据行砍掉（LPR 等改写正文+角标挂来源材料）；`--no-trim-uncited` 裁剪开关随内核退出。
- **指纹口径对齐**：`verify_claims.py` 的 answer 指纹改为按去首尾空白后的答案计算（上游 extract_answer 会 strip，避免假失效）；`source_cards.py` 的证据 id 优先取材料 `编号`（与答案角标/渲染侧 id 一致），否则回退 文章Id。
- **旧版标注移到合并层**：上游材料卡无失效字段；`merge_search_results.py` 对带失效日期的材料在"核验"说明前置"旧版 · 失效于 …"，经 adapter 映射后卡片如实展示。
- **通道名收敛**：legal_search 的 `检索通道` 写值收敛为「深知可信搜索 / 深知联网」（不再带 ·法律/·联网 后缀）；config `channels.tokens` 保留旧后缀值映射兜底，`internal_token_filter` 覆盖内部词（联网/宿主 WebSearch/阶段一~三/库内政策/政策档案全文/条款级召回/001-005）。
- **上游内核自带**：official_host_allow 进 config、user_facing_text 单遍替换、材料类型退出报告（来源卡无类型标签、核验单无"材料构成"行）、来源等级（官方外部标「公开网络·官方」，全部第三方才提醒）、数字角标 + 引用弹窗、未引用材料折叠分区。
- **注册通行码 + 宿主弹窗整改 + 发布检查登记门禁**：`register_key.mjs` 通行码通道（`agent-registration-key-send` + `X-MaaS-Registration-Key` 头；领题/legacy 保留、失效回落 `keyFallback`、限频停点；会话落盘 `maas_registration_session.json`）；状态清除不再 `unlinkSync`（写 0600 过期占位）；`genPassword` 改 `crypto.randomInt`；`check_release.py` 增加 `REGISTRATION_KEY_ALLOWED` 登记门禁与高熵长串拦截。
- **文档**：SKILL.md（两轨自验收章：五要素/角标要素分挂/来源等级/材料类型退出/经验性统计归 AI；step7 结构化 selfCheck；step8 两步生成；交付底线同步）、answer-and-report.md（命令两步化、引用块规范移除、外部数据行移除）、verification-pass.md（复核结论直喂 AI 验收轨）、README、CHANGE_log。
- **测试**：自有 144 项 unittest 全过（run 目录/指纹/两轨门禁/来源等级/契约/交付红线等，测试输入改为通用 JSON 口径）+ 上游通用套件 148 项检查全过（test_two_track 62、test_build_report_input 26、test_config_features 23、test_universal_input 30、test_run_paths 7）+ 注册通道 22 项检查。
- **律所客户反馈落地**（金帅澎 2026-11-24 转述并经《律所需求场景讨论稿_深知法律助手_20261124.md》核对，Dylan 圈定 1/2/3/6/7/8-轻量；5 文书起草暂不做，4 OCR/外部服务另立项）：①案卷材料分支——SKILL.md 拆解步骤增加案卷事实提取（进问题画像 entities/facts）与争议焦点清单，案卷事实不作为法律依据材料；②要件对照表——复杂题答案必备章节（构成要件→事实→证据+角标→缺口），台账 claim 支持可选 `elements` 字段（示例入 legal_claims.example.json，verify_claims 兼容）；③争议焦点章节写入答案结构规范；④版本适用小结——跨期案件必备一段话；⑤隐私红线——案卷 PII 不得进检索 query，交付答案不得出现未脱敏 18 位身份证/11 位手机号，`check_answer.py` 新增 `scan_privacy` 硬检查（不可 absolute_review 放行）；⑥诉讼费速算——`calc_legal.py` 新增 `court-fee` 模式（《诉讼费用交纳办法》第十三条分段累计，`claim_amount`/`halved`，写回 `value`）。讨论稿核对后补齐四处：争点清单分层（主/次/可排除+理由/缺证据/需律师确认）、案卷题"材料清单与缺口"、服务调用可见性（降级/失败必须写进"说明与局限"，场景八 P0）、生效时间显式化（merge 层把"生效于 X"并入材料核验说明，场景六 P0）；页码级材料定位与案件级权限隔离记为宿主/部署层依赖，OCR 与文书起草另立项。
- **状态**：本地开发与测试版本；版本号不升（内核同源化与客户反馈优化均在 1.0.4 内完成）；未封版、未提审、未发布、未合并资产库 main（等 Dylan 验收与发话）。

## v1.0.3（2026-11-20）

### 运行产物迁到会话 run 目录 + 报告核验两档

- **run 目录**（对齐可信多引擎搜索 1.0.1）：新增 `scripts/path_guard.py` 的 run 目录守卫——`--run <目录>` 或 `DKNOWC_RUN_DIR`，**必须在 Skill 安装目录之外**；`legal_search.py` / `question_profile.py` / `source_cards.py` / `merge_search_results.py` / `websearch_convert.py` / `verify_claims.py` / `render_trace_html.py` / `deliver_outputs.py` 全部改走 run 目录；`legal_search`、`merge`、`websearch_convert` 写出的检索产物已存在时拒绝覆盖；`render` 输出仍在 run 目录内自动 `_v2` 另存。不再默认创建或写入 `official-docs/`。
- **报告核验两档**：`compute_verification` 改为「硬错误 → 核验未通过 / 其余 → 已核验 + 待人工复核提醒」。硬错误：无来源、核心结论无角标、角标未绑定、结论台账校验未通过、正文仅非官方来源、交付前检查显式未通过、引用块在材料中找不到原文、核验记录缺失/失效。提醒级：摘录缺失、缺原文链接、外部材料混合、发布日期较早。报告标签统一为「已核验 / 核验未通过」两档。
- **核验记录指纹**：新增 `scripts/trust_digest.py`；`verify_claims.py --answer` 落盘 `record`（answer/evidence digest）；`render_trace_html.py --verify-file` 比对——答案核验后被改过、材料补查/变更后复用旧报告，一律按「核验记录已失效，需重新核验」判未通过。
- **claim_verified / 卡片状态**：来源卡新增「引用未通过核验」（仅硬错误）与「引用待核验」（无摘录，提醒级，不判未通过）；分节卡显示「本章引用 N 处 · X 条引用待核验」；未引用参考卡保持完整展示。
- **摘录不顶替**：被引用材料一段都匹配不上时清空展示（显示“未匹配到可比对摘录，引用待核验”），不再整篇保留、不拿首段顶替；未引用参考卡不受裁剪影响。
- **表格完整性**：`websearch_convert.py` 先摘出 `<table>…</table>` 整块、清洗后整块还原（最小标签清洗），表格不参与按标点切分与 1200 字分段；普通文本摘要仍按上限截断。
- **报告界面形态**（2026-11-20，对齐可信多引擎搜索 1.0.1）：正文行内引用只保留一个可点击数字角标 `[n]`，点击弹出「引用依据」弹窗（弹窗内是该材料卡：原文链接、标题链、被引段落）；正文不再渲染「编号徽章 + 材料标题」胶囊，也不再内联展开整段引文。表格单元格内的角标与正文同形态，删除单独的「表内依据」出处行。知识专库的未进入正文材料移入可折叠分区「未进入正文的参考材料（N）」，与正文依据分开；材料卡圆角 14、内边距 18/20。打印时角标按 `[n]` 纯文本输出，弹窗与遮罩不打印。
- **交付红线**：`deliver_outputs.py` 交付源必须位于 run 目录、只允许 .html/.htm；`outputs/` 只放 HTML，禁止复制 `answer.md` 等中间 Markdown。
- **文档**：SKILL.md（run 目录步骤、两档口径、`--verify-file` 必传）、answer-and-report.md（命令与交付）、capability-layer.md、retrieval-v2/statute、tags、verification-pass、README 同步。
- **测试**：新增 `tests/test_trust_fixes.py`（27 项：run 目录守卫、指纹失效、两档状态、claim_verified、摘录不顶替、表格完整性、交付红线、角标弹窗/未引用分区/表格角标）；全量 133 项通过。
- **状态**：本地开发与测试版本；未打包送审、未发布、未合并资产库 main（按指示等 Dylan 验收）。


## v1.0.2（2026-11-11，开发中，未封版）

### 计算台账补纯算术能力

- **问题**：`verify_claims.py` 的 `calculation` 只接受 `calc_period.py` 的日期/利息四件套（`start/end/principal/annual_rate`），经济补偿年限折算、年假 300%、比例/倍数、封顶等纯算术结论没有合法登记方式，只能被误登记为 `direct`，台账语义失真。
- **新增**：`scripts/calc_legal.py`，支持 `severance`（经济补偿/赔偿金，按满年 + 满 6 个月按 1 年 + 不满 6 个月按 0.5 折算，可传 `capped_wage` 按 12 年封顶）、`annual-leave`（300%，同时输出含正常工资部分与额外部分）、`ratio`、`multiple`、`custom`（AST 白名单，只允许数字、括号与加减乘除）。
- **校验**：`verify_claims.py` 与 `check_answer.py` 的 `calculation` 按 `tool` 分流；`calc_legal.py` 必须有 `mode`、`inputs`，并写回至少一项工具结果（`amount/months_factor/total/additional/value`），结果对不上判 fail。`calc_period.py` 原逻辑不变。
- **文档**：`reference/capability-layer.md`、`reference/answer-and-report.md`、`reference/legal_claims.example.json` 补 `calc_legal.py` 的字段与示例。
- **数量校验误报**：`check_answer.py` 的 `第X条……N项` 原来只要出现数字就当作总数，导致“解除理由落在第四十条哪一项”“第四十条第一项”被误报为“答案写 1 项，台账写 3 项”。现改为只在校验总数断言时触发（共 N 项、规定 N 项、有 N 项、N 项职责/义务/情形等）；“第 N 项、哪一项、前一项、任一项、某一项、每一项、该项、其中一项”等指代或疑问跳过。
- **法条切条越界**：库内全文常无换行，章标题与下一条直接相连（“第四章劳务派遣特别规定第二十八条……”）；`_heading_positions` 把前一个字符是汉字的条标题当行内引用过滤，导致章末条一直切到下一条。现新增章/节/编边界：`extract_article` / `split_articles` 以下一条标题与下一章标题中较近者为界；章标题后的第一条按结构条标题保留；同时过滤“、”后的行内条号。修复《劳动合同法实施条例》第三条、第十七条、第二十七条、第三十二条、第三十五条越界，以及第一条、第四条、第十八条、第二十八条、第三十三条、第三十六条章首条被漏切/错切。
- **Key 校验超时**：`initialize.py` 的真实校验仍走 `policies/filter`，但把单次超时从 60 秒收紧到 8 秒，避免网络黑洞拖慢每次会话启动；401/403 阻断，网络超时/5xx 降级放行并提示首次检索可能失败。
- **版本日期口径**：`source_cards.py` 增加 `expired_at`、`is_expired`、`version_note`，材料带 `失效日期` 且早于 `as_of` 时标记旧版；`render_trace_html.py` 材料卡显示“旧版 · 失效于 YYYY-MM-DD”；`retrieval-v2.md` 明确 V2 的 `发布日期` 可能是原始施行日/抓取日，不等于版本日期，看到 `失效日期` 先按旧版处理；`retrieval-statute.md` 明确区分修正公布日（002 `发布日期`）与修正施行日（003 `statedEffectiveDate`）。
- **来源卡机构口径（2026-11-13 统一）**：`render_trace_html.py` 的 `agency` 只取 `发布或实施机构` / `发布机关`，不再回退 `unit` / `sourceElement` / `数据源` / `来源` / 站点名，缺失就留空，不猜、不从标题推导；`legal_search.py` 去掉法条模式“缺机构时默认全国人大常委会”的兜底默认值；`merge_search_results.py` 的机构分布改为按发文机关统计；`source_cards.py` 的 `issuer` 与 `doc_type` 同步不再回退数据源；答案标注模板改为“发文机构：XX”“来源：XX”，不再出现“数据源：XX”。
- **审核阻断整改（2026-11-13，两轮）**：切条只认结构标题——条标题必须在文件开头、句末标点后或独立成行；章/节/编标题还须是句首位置，或紧跟文件标题、分编/章/节标题、附则之后，且标题前一小段不含“本法/本条例/依照/根据/具有”等引用信号。修复：①“依照本法第三章”截断条文；②“依照本法第四十六条”成伪条；③“第三章的规定，第四十六条另有规定的除外”“第三章 第四十六条”等组合被误认；④民法典目录整段无句号时章标题漏识别导致第一条丢失。失效日期比较改为先规范化（支持 `2026年1月1日`、`2026.01.01`、`2026/01/01`、`20260101`）；`calc_legal custom` 拒绝布尔常量与非有限结果；数量断言补“第四十条的三项”这类“的+数量”写法。
- **引用他法章节（2026-11-13 复审 2 建议）**：书名号 `》` 不再算句首，“参见《劳动合同法》第三章”“详见劳动合同法第三章”“适用《劳动合同法》第三章”不再被当结构章标题；排除词补“详见/参见/另见/载于”，标题前 24 字出现书名号即判为引用。
- **法名与第一条同行（2026-11-13 复审 3 观察）**：“《中华人民共和国民法典》第一条……”“中华人民共和国民法典第一条……”这类连写可识别首条；只对“第一条”放行，且前文含“本法/依照/根据”等引用信号时不放行。
- **文中引用他法第一条（2026-11-13 复审 4 建议）**：上述放行再加一条前置条件——本文件此前不得已有结构条标题。正文里“劳动合同法第一条规定的义务”前面已有第二十八条，不再被当成标题，也不会截断当前条。
- **真实语料回归**：《劳动合同法》98 条、《民法典》1,260 条、《消防法》74 条、《劳动合同法实施条例》38 条全部切出、无重复、无漏条；消防法第十六条仍含七项。
- **回归测试**：新增 36 项（年限折算、6 个月边界、三倍封顶、年假 300%、公式越界/布尔/无穷、结果不符、custom 模式、数量断言/指代区分/“的+数量”、章末条/章首条/行内引用章与条/章引用后接条引用/嵌套章引用/引用他法章节/法名与第一条同行/文中引用他法第一条、失效日期多格式、来源卡机构只取发文机关），共 103 项通过。
- **状态**：2026-11-13 封版。SkillHub 包 `d86fc5e1…` 经 5 轮审核，复审 5 通过（0 阻断 / 0 重要 / 0 建议）；1.0.1 SkillHub 旧包已按封版要求删除。未发布、未上传渠道、未同步 WorkBuddy。其余渠道由 public 版本对齐会话按本母版重建。

## v1.0.1（2026-11-10）

### 测试回归修复：结论台账、计算口径、政策全文

- **结论台账**：新增 `legal_claims.json`（`direct/calculation/negative/inference`），答案只从台账写；`check_answer.py` 新增 `--claims/--materials`，硬检查枚举数量、引文存在性、否定结论截止日期、推断限定措辞、计算口径。
- **计算工具**：新增 `scripts/calc_period.py`，日期天数与单段利息必须显式选择 `include-end`（含首尾）或 `exclude-end`（算头不算尾），输出 `days/convention/interest`；禁止心算。
- **政策全文**：`legal_search.py` 法条模式在“001 命中但正文没有第X条”时返回库内全文（`legal-policy-fulltext`），不再误报“未能切出目标条文”；地方政策“一、二、（一）”结构可用。
- **外部材料**：`websearch_convert.py` 增加 `来源性质`（政府网站/官方媒体/次级媒体/未知），保留 `非官方来源=True`；`merge_search_results.py` 透传；报告材料卡显示“非官方来源·政府网站”等。
- **来源行**：`render_trace_html.py` 修复混合来源报告只显示“深知可信搜索”的问题；有外部材料时统一显示“（含公开网络材料）”。
- **回归测试**：新增 `tests/test_regressions.py`（33 项）与 `tests/test_capability_layer.py`（34 项），共 67 项，覆盖 LPR 两种天数口径、枚举计数、否定/推断/计算/外部数值措辞、民间借贷特别条款、来源行。
- **回归补漏（14:xx 测试）**：来源行过滤“宿主网页抓取（阶段三）/库内政策（001）/深知政策档案全文/条款级召回”等内部标签；`check_answer.py` 增加民间借贷“第二段按合同成立时 LPR”陷阱检查；`external` 台账类型要求来源地域/问题地域一致、混合来源写 mixed_sources、次级媒体数值必须带官方口径或“待核验”；`verify_claims` 增加答案强断言 -> `answer_anchor`/引用覆盖检查；自动核验未通过时不再显示“AI 已完成自验收”；`--question-file` 传入问题画像 JSON 时只取 `question` 字段，修复“原问题”显示整段 JSON；外部材料用户可见标签改为“外部公开材料 · 政府网站/官方媒体/次级媒体”，内部 `非官方来源=True` 仅表示“非深知库内材料”；`source_cards` 只从标题/发布机关/数据源/URL 判地域，不再扫全文；`数据源=国务院/部委` 也归全国，避免“国务院关于河北省……”被标题省名抢先判成河北；补广东地市映射。

### skill审核驳回整改（2026-11-10）

- **阻塞：verify_claims 漏判**：direct 必须写 `source_ids`，且所有引用来源必须是官方库/政府网站；calculation 必须有 `start/end/principal/annual_rate` 或 `aggregate_of`；external 必须写 `as_of`，`source_nature` 限定为政府网站/官方媒体/次级媒体/未知；`mixed_sources` 必须说明政府网站与次级媒体的对应关系。
- **阻塞：路径越权**：新增 `scripts/path_guard.py`，`question_profile.py` / `source_cards.py` / `verify_claims.py` 的输入只能读 skill 目录内文件，输出只能写 `official-docs/search-results/`；越界直接拒绝。
- **重要：source_cards 地域**：不再扫全文判省份；国务院/部委文件归全国；标题省名优先但“国务院关于河北省……”归全国；URL 去 `www.` 前缀、城市名优先于 URL 前缀（鹤山 != 河北）；补省市层级匹配（河北省 vs 石家庄市）。
- **重要：内部词**：过滤“条款级召回”“001”等内部通道词。
- **建议：来源性质**：`次级媒体/未知` 拆成 `次级媒体` 与 `未知`，避免把“无法判断”当成“已确认次级媒体”；报告标签显示“外部公开材料 · 来源性质”。

### 底层能力层（问题画像 → 材料画像 → 结论图 → 通用校验）

- **问题画像**：新增 `scripts/question_profile.py`，输出 `legal_question_profile.json`（jurisdiction/as_of/domain/doc_types/entities/requested）。
- **材料画像**：新增 `scripts/source_cards.py`，把检索结果转成 `legal_source_cards.json`，带 `jurisdiction/issuer/doc_type/source_grade/official/fetch_status/spans`；外省材料、抓取失败材料在材料层暴露。
- **结论图**：`legal_claims.json` 支持 `direct/calculation/negative/inference/external/interpretation`；每条挂 `source_ids/jurisdiction/as_of`。
- **通用校验**：新增 `scripts/verify_claims.py`，按问题地域、来源等级、引文 span、枚举数量、计算口径、否定覆盖、推断限定词、解释争议做通用检查；`verdict` 非 pass 不生成报告。
- **工作流**：`SKILL.md` 增加问题画像、材料画像、结论图校验步骤；`reference/capability-layer.md` 写清数据契约。

### 三阶段外部检索与标记

- **发布状态**：2026-11-10 skill审核终审通过（0 阻断 / 0 重要 / 0 建议），可对外发布。

- **阶段二**：`legal_search.py` 新增 `--search-channel webSearch`，走深知联网检索；返回材料标 `检索通道=深知可信搜索·联网`，并与可信搜索 1.7.2 一致补 `非官方来源=True`；阶段二强制不传 `policyLabels`，避免外部网页被库内标签过滤成 0 条。
- **阶段三**：新增 `scripts/websearch_convert.py`，宿主 WebSearch 原始结果转统一材料后合并；外部材料标 `非官方来源=True`、`数据权威性=非权威`、`文件标签=["外部联网"]`。
- **合并**：`merge_search_results.py` 增加 URL 归一化与官方/外部权威判定；同标题+同 URL 时官方材料整体胜出，不吸收外部来源、日期、分组、段落；近似重复同样官方优先；同步 1.7.2 的 `_route_idx`/`_para_contrib` 统计回滚与 `待核验`/`pending` 透传；官方后入、官方/外部近似重复、同权威近似重复三种场景都回滚被并/被丢弃卡的 `new_articles`，过程统计与最终材料池一致。
- **报告标记**：外部材料统一显示“非官方来源”徽标，参与 AI 核验、可挂角标；外部材料存在时顶部结论为“核验完成，正文依据逐条对过来源（含公开网络材料，已标注非官方来源）”；知识专库底部提示“部分材料来自公开网络，已标注非官方来源”。
- **用户可见词**：自检说明与来源行过滤“阶段二/三、宿主 WebSearch、可信联网、联网”等内部词；来源行只保留“深知可信搜索/深知深度搜索”产品口径。
- **LPR 等外部公开数据**：仍走“外部数据”区，不混入法条材料。

## v1.0.0（2026-11-06）

### SkillHub 对外发布版

- 版本号从 0.3.10 重置为 1.0.0；仅 SkillHub 渠道包对外发布，WorkBuddy 渠道包不再由本工作区准备。
- 发布包：`package/dknowc-legal-assistant-skillhub-v1.0.0.zip`，顶层目录 `dknowc-legal-assistant/`，只含运行文件（`SKILL.md`、`attribution.json`、`scripts/`、`reference/`、`resources/`）。
- 渠道码：`7F9FBE52-849B-43FE-BB88-220E2A415FD8`；`attribution.json channel=skillhub`。
- 保留 v0.3.10 的审核整改：API Key 注册/初始化、下载白名单、权限声明、发布包清洁度、渠道串包清理。

## v0.3.10（2026-11-06）

### 复审补漏：权限声明、标签路径、数量口径

- **权限声明对称**：`SKILL.md` 的 `local_read` 补齐 `maas_client_instance`、`maas_agent_challenge.json`；`local_write` 增加写盘失败时的临时兜底目录（系统临时目录下 `dknowc-key-*`，0700/0600）。
- **去掉标签工作区路径**：`reference/tags.md` 不再写 `06-标签目录/...`，改为“全量清单保留在内部工作区，不随公开包分发”。
- **数量口径修正**：`scripts/tag_catalog.py` 的目录说明改为“裁剪版 250 条（全量 1,633 条在内部工作区）”，与 `reference/policy_tags.json` 实际加载的 250 条一致。
- **发布自检扩展**：`check_release.py` 的包外路径规则从 01–03 扩展到 01–07 与 99-临时，避免 `06-标签目录` 等路径漏检。
- **注册环境可见**：`initialize.py` 增加 `registration_ready`（Node 18+ 且 `register_key.mjs` 存在），与检索用的 `ready` 分开，避免新用户注册链路未就绪时被误读为可注册。

## v0.3.9（2026-11-06）

### skill审核整改：API Key 链路与发布包

- **阻断：注册请求移除 `type` 数值**：`register_key.mjs` 不再发送 `DEFAULT_TYPE="11"`，删除 `--type` 用法；mock `/register` 实收 body 已无 `type` 字段。
- **阻断：注册失败/`--no-persist` 不再输出明文 Key**：`register` 的 `apiKey` 恒为 `null`；配置目录不可写时改写到 0700 临时目录下的 0600 文件，只返回 `apiKeyFallbackFile` 路径，调用方用 `persist --api-key-file <path>` 完成落盘。`save-key`/`persist` 均支持 `--api-key-file`，避免明文进命令行。
- **阻断：下载地址限制**：`legal_client.download_text()` 只接受 `https` + `open.dknowc.cn` / `attach.dknowc.cn`，拒绝任意 host、http、带用户名密码或非 443 端口，避免 `api-key` 被接口返回的 URL 带去任意主机。
- **阻断：移除对外包内部人名**：`CHANGE_log.md` 与 `scripts/tag_catalog.py` 中的具体同事姓名改为“业务方”。
- **重要：权限声明补齐**：`SKILL.md` 的 `local_read`/`local_write` 增加 `~/.config/dknowc/`（Key、注册状态、client instance）；`network` 增加 `attach.dknowc.cn`。
- **重要：`DKNOWC_CONFIG_DIR` 两端一致**：`api_key.py` 现在与 `register_key.mjs` 一样支持该覆盖变量，避免注册写入自定义目录、检索仍读默认目录。
- **重要：Key 有效性校验**：`initialize.py` 默认做一次轻量检索校验；`--no-verify-key` 可跳过。401/403 会置 `ready=false`、`api_key_invalid`；网络失败只告警不阻断。
- **重要：Key 文件安全**：Node 写入改为临时文件 + rename 原子落盘，写完强制 `chmod 0600`；Python 读取端返回 `key_file_mode`，权限过宽时给出 `key_file_permission_warning`。
- **重要：Node 运行时检查**：`initialize.py` 读取 `node --version`，要求 Node 18+（脚本使用全局 `fetch`），并检查 `register_key.mjs` 是否存在。
- **重要：手机号/验证码少进 argv**：`register_key.mjs` 新增 `--phone-file` / `--vcode-file` 与 `DKNOWC_PHONE` / `DKNOWC_VCODE` 传入方式，`onboarding_scripts.md` 改为优先使用文件/环境变量，减少明文参数进入命令行与进程列表。
- **发布包**：`check_release.py` 禁止 `eval/`、`CHANGE_log.md`、`official-docs/` 工作区产物和包外工作区路径；`troubleshooting.md` 去掉包外工作区路径；`sample_search_result.md` 的“三件套”改为与 SKILL/README 一致的单文件 HTML 三页口径。
- **复审补漏**：`SKILL.md` 的 `local_read` 补齐 `maas_client_instance`、`maas_agent_challenge.json`，`local_write` 增加临时兜底目录 `dknowc-key-*`；`reference/tags.md` 去掉 `06-标签目录/...` 工作区路径；`tag_catalog.py` 的目录数量说明改为“裁剪版 250 条（全量 1,633 条在内部工作区）”；`check_release.py` 的包外路径规则扩展到 01–07 与 99-临时。
- **渠道包结构对齐深知可信搜索**：新增 `public/skillhub/dknowc-legal-assistant`（渠道码 `7F9FBE52-849B-43FE-BB88-220E2A415FD8`，attribution `channel=skillhub`）与 `public/workbuddy/dknowc-legal-assistant`（渠道码 `B29CF0F1-CA91-49BF-B9BC-D456AA0EE15D`，attribution `channel=workbuddy`）；`package/` 下生成同名 channel 包，zip 顶层目录为 `dknowc-legal-assistant/`。
- **WorkBuddy 渠道串包修复**：WorkBuddy 包 `SKILL.md` 标题改为“深知法律助手（WorkBuddy 版）”；`register_key.mjs` 新 Key 默认 remark 从“由 SkillHub 深知可信搜索…”改为“由深知法律助手…”，不再写入渠道/其他产品名；同时清理 `render_trace_html.py`、`register_key.mjs`、`attribution.py`、`initialize.py`、`answer-and-report.md` 中的 SkillHub/WorkBuddy 特定表述。

## v0.3.8（2026-11-06）

### Q7 测试：引用块带条号被误判“未在材料中找到”

- **Q7 结果**：从旧兼从轻、新旧罚则对照、60→70 岁年龄门槛、新法第 22 条从重/第 25 条时效的条号错位、第 9 条第 4 款和解通道，均处理正确；报告 3/3 依据溯源、24/24 引用对应、5/5 自检。
- **A/E 类（渲染器引文匹配）**：引用块写成“第一百四十四条 本法自 2026 年 1 月 1 日起施行。”时，材料段落的 `text` 只有“本法自 2026 年 1 月 1 日起施行。”，条号在 `chain` 里；渲染器只比对 `text/title`，误判“未在材料中找到”，模型只能改答案删掉条号（v1→v2→v3）。现把 `chain[-1]` 的条号一并纳入比对目标；实测带条号的引用块可通过，不再需要改答案。
- **B 类（数据层）**：2025 修订本《治安管理处罚法》在库内标 `EXPIRED_OR_REPEALED`，但 2026-01-01 起施行、属现行文本；旧版材料日期显示 2021-12-26，答案按 2012 年修正版引用。均记录，不改 skill。
- **B/E 类**：1 条正文依据无原文链接，报告已黄标。
- **C 类（答案质量，暂不改）**：“新法的宽表述可以作为说理时的辅助”属实务建议，旧法适用时新法从宽条款不当然适用；先记录。

## v0.3.7（2026-11-06）

### Q3 测试：检查器误报与自检格式导致“5 项未记录”

- **Q3 结果**：年休假 300% 结构、7 天折算（2025 年 184 天→5 天、2026 年 90 天→2 天）、551.72 元日工资、11,586.21/3,862.07/7,724.14 元均正确；报告 6/6 依据溯源、21/21 引用对应。
- **A 类（检查器误报）**：`check_answer.py` 的“累计工作”规则对表头、概念定义、带“自述/证明材料”的句子一律命中，Q3 首跑 5 处全是正常表述，模型只能补 4 条 `absolute_review`。现补充“自述/年限档/分档/概念/定义/证明材料/表头”等限定词，只拦截“你累计工作 13 年多”这类无假设断言。
- **A/D 类（自检格式）**：Q3 的五项自检值只写描述性文字，没有“通过/未通过”前缀，渲染器显示“通过（5 项未记录）”。`check_answer.py` 现在校验五项值必须以“通过/未通过”开头；`answer-and-report.md` 补充格式说明。
- **E 类（报告呈现）**：v0.3.6 的“组材料”和 bullet 口径计数在 Q3 已生效（14 项事实、3 项口径，无“1 路”假计数）。
- **C 类（答案质量，暂不改 skill）**：Q3 把“社保断缴/前单位未缴”直接等同于“只能按 5 天档”，但累计工作时间可用档案、劳动合同、工资流水等证明，社保不是唯一证据；“累计工龄满 12 个月”与实施办法第三条“连续工作满 12 个月”也被混用。先记录，看 Q4–Q10 是否重复。
- **B 类（数据层）**：Q3 未出现影响答案的数据问题；8 篇材料中 2 篇未采用，报告如实标注。

## v0.3.6（2026-11-06）

### Q2 测试：旧解释告警误伤 2025 新《解释（二）》

- **Q2 结果**：V2 主路 + 法条模式补全文；报告 6/6 依据溯源、15/15 引用对应；核心依据（劳动合同法 38/46/47/50、2025 年《劳动争议解释（二）》第 19 条、社会保险法 58/60/63/84/86、仲裁法 6/27、年假条例 3/5）正确。
- **A 类（skill 脚本逻辑错误）**：`legal_search.py` 的旧解释告警只按标题匹配“解释（二/三/四）”，把 2025 年新颁《解释（二）》（法释〔2025〕12号，2025-09-01 施行）误判为已被 2020 年《解释（一）》替代的旧解释。现改为结合发文字号/生效日期：2021 年后颁行或生效的不提示；只提示 2006/2010/2013 旧解释。
- **A 类（检查器误报）**：`check_answer.py` 的“缴费基数”规则对任何含该词的句子都触发，Q2 中“缴费基数不足”被迫改写成“申报工资明显低于真实工资”。现改为只匹配“缴费基数按/按照/以……实际工资”的断言。
- **E 类（报告呈现）**：过程条“共 N 路检索”改为“共 N 组材料”（N 是合并分组数，不是调用次数）；研究资料的“数据口径”用 bullet 列表时也计入，Q2 从“0 项口径”修正为 5 项。
- **C/D 类（答案质量，暂不改 skill）**：Q2 的“写成个人原因就完全没有依据”“公积金不能作为第三十八条理由”等表述偏绝对，先记录，看 Q3–Q10 是否重复。
- **B 类（数据层）**：现行《解释（一）》仍取不到；旧《解释（三）》仍在库。Q2 已按“记录、不采用、不写进答案”处理，未写进 skill 规则。

## v0.3.5（2026-11-06）

### 按“数据层问题不写进 skill”原则回退

- **问题**：v0.3.2—v0.3.4 把旧司法解释、版本链、标签波动等数据层问题做成了 skill 规则（check_answer 词检查、answer-and-report 旧解释规则、troubleshooting 处理指令）。这正是“用 skill 补数据洞”，规则越加越多，测试问题换个说法又出现。
- **回退**：
  - 删除 `check_answer.py` 的“解释（二/三/四）”词检查；
  - 删除 `answer-and-report.md` 的旧解释处理规则；
  - `troubleshooting.md` 只记录数据层问题，指向项目内部问题清单，不再给 skill 处理指令；
  - `legal_search.py` 的旧解释告警保留——只做“暴露”，不改查询、不加处理规则。
- **SKILL.md 增加一条最高规则**：数据层问题不写进 skill 规则；skill 按接口应该是什么样子设计。
- 保留：V2 主路、完整路径标签、0 条不静默降级、异常暴露、引用原文、算例/事实假设检查。

## v0.3.4（2026-11-06）

### Q1 三测：旧司法解释被当成现行依据

- **三测结果（v0.3.3）**：先读 V2 说明；4 次 V2 + 多次法条模式取全文；`check_answer.py` 首跑命中后，逐句改写并补 `absolute_review`，复查通过；报告 9/9 依据溯源、24/24 引用对应。年休假已区分累计工龄、社保已标“按通常口径”、绝对化措辞大幅收敛。
- **新发现：引用了已废止的旧司法解释**。《劳动争议解释（一）》第三十五条取不到（001 标题匹配失败、005 切不出条号），模型退而引用库内《解释（三）》第十条；内容虽与现行解释（一）第三十五条一致，但答案未向用户说明这是旧解释，报告材料卡直接显示“解释（三）”。
- **新增 `legal_search.py` 旧解释告警**：返回材料标题含“解释（二/三/四）”时，stderr 明确提示“已被 2020 年《解释（一）》整合替代，不得直接作为现行依据”。
- **`check_answer.py` 增加旧解释词检查**：命中“解释（二/三/四）”且未写“已废止/被替代/解释（一）/行为发生时”时，退出码 1。
- **`answer-and-report.md` 补三条规则**：旧司法解释不能当现行依据；对照口径必须自洽（“不封顶”不能同时假设月工资低于三倍）；`fact_basis` 要覆盖竞业限制、奖金、报销等旁支。
- **`troubleshooting.md` 记录数据问题**：库内只有旧《解释（三）》第十条、现行《解释（一）》第三十五条取不到。
- **`render_trace_html.py` 计数措辞再修**：合并检索时所有材料挂在同一 `search_key` 下，原先显示“深知法律检索 1 路”，与实际调用不符；改为不报未经核实的“路”数，材料数由“来源文章入库”展示。

## v0.3.3（2026-11-06）

### Q1 二测：措辞检查被同义改写绕过

- **二测结果（v0.3.2）**：改以 V2 为主路，连续 11 次条款级查询；报告 6 篇材料、18/18 引用对应、6/6 依据溯源。年休假加上离职日与“已休扣减”前提，绝对化词面大幅减少。
- **新发现：`check_answer.py` 报“通过”，但答案仍有同义改写后的无条件后果**：
  - “程序或实体不成立就解除，性质变成违法解除”——仍是程序瑕疵必然违法的表述；
  - “一次性了结条款一旦签了，年假、加班费、报销会一并被覆盖”——仍是放弃条款自动清零；
  - “写成‘个人原因辞职’，失业保险金就没了”；
  - “协商解除属于非因本人意愿中断就业”——未区分由谁提出；
  - “你累计工作 13 年多”——把本单位工龄当成累计工作年限；
  - “社保、公积金应缴至 11 月”——未标通常口径；
  - “缴费基数按你实际工资，不是按 24,000”——社保/公积金基数受当地上下限约束（常见 60%–300%），不是简单按实际工资，也和经济补偿三倍封顶不是同一口径。
- **结论**：固定词表会被同义改写绕过，检查器升级为句式级：
  - 增加“条件 + 后果”正则（一旦/只要……就/会……违法/无效/覆盖/丧失/没了），同义改写也会命中；
  - 增加“累计工作”“缴至”“缴费基数”等假设与口径检查，同一行有“假设/估算/此前/按当地/上下限/通常口径”才放行；
  - `absolute_review` 推荐按行号对象（`{"77": "理由"}`），逐条说明；字符串只做词面匹配；
  - 文档注明不要用 `... | tail; echo $?` 取退出码——拿到的是 `tail` 的退出码。
- **自检计数**：二测自检写“20 处引用块”，渲染结果为“引用对应 18/18”。自检说明不再写具体计数，由报告自动统计。

## v0.3.2（2026-11-06）

### Q1 复测：路由生效，补措辞检查

- **复测结果（渐进式加载 v0.3.1）**：首次检索前读取 `reference/retrieval-v2.md`；第一次检索为 `--query`（标签「法律」），V2 返回 36/46/47/50 条；随后因缺 40/41/87 条且需版本核对，按 `retrieval-statute.md` 转法条模式取全文。V2 被跳过的路径依赖已消除。
- **算例复测**：社平差 500 元→18,000 元、年休假 300%→37,241 元（额外 200%→24,828 元）均正确，两个历史高频错点未复发。
- **新发现：自检对绝对化措辞失效**。答案出现“只能走单方解除：要么四十要么四十一”“程序缺一环就构成违法解除”“288,000 立刻归零”“一句话全部清零”，自检仍写“未作绝对化表述”。其中“程序缺一环即违法解除”与司法解释允许起诉前补正相冲突。
- **新增 `scripts/check_answer.py`**：扫描答案中的绝对化措辞（引用块与代码块不扫描），命中项须改写或在 `legal_selfcheck.json` 的 `absolute_review` 中逐项说明；退出码非 0 不得生成报告。
- **`reference/answer-and-report.md` 补规则**：程序瑕疵可补正、协议措辞不等于权利自动消灭、年休假按累计工作年限而非本单位工龄、未休年假金额须写明离职日与“已休扣减”前提。
- **`render_trace_html.py` 措辞修正**：过程条“深知法律检索 N 次”改为“N 路”——原先把合并材料的分组数写成调用次数，与实际调用不符。

## v0.3.1（2026-11-06）

### SKILL.md 改为渐进式加载

- **问题**：v0.3.0 的 SKILL.md 把接口用法、法条模式、标签、答案规则全部写在一个文件里（约 320 行）。模型加载后仍凭记忆跳过 V2、直接 `--law` 连跑 7 次——规则读了，但没有形成执行约束。
- **改法**：SKILL.md 瘦身为路由与底线（约 100 行），具体执行拆成 5 个 reference 文件，按任务按需读取：
  - `reference/retrieval-v2.md`：V2 参数、查询写法、标签、0 条处理（**检索前强制先读**）
  - `reference/retrieval-statute.md`：001-005、版本基准日、多条款、合并
  - `reference/tags.md`：标签目录、路径规则、校验命令
  - `reference/answer-and-report.md`：引用规范、算例、自检、报告、交付
  - `reference/troubleshooting.md`：异常记录、已知问题、报错处理
- **硬约束**：没读过 `retrieval-v2.md` 不得调用 `legal_search.py --law`。
- SKILL.md 保留：定位、渐进式加载表、最高优先级规则、初始化、核心工作流、交付底线、目录说明。

## v0.3.0（2026-11-06）

### 按接口契约重构检索设计

- **原则**：按接口契约（V2 条款级召回、标签完整路径与 AND 语义、003 版本适用区间）设计，不按当前数据状况迁就；接口没兑现契约时如实记录并在报告中暴露。
- **移除标签 0 条自动降级**：`semantic_search` 不再在带标签返回 0 条时静默去掉标签重查；改为返回 `_legal_label_zero=true`，`legal_search` 打印明确提示并写入 `_legal.label_zero`。需要无标签结果时另发一次独立检索，两次分别落盘、报告中分别展示。
- **SKILL.md 路由改写**：按文件族决定标签（法律本体加 `法律/法律标签/法律`；条例/司法解释/批复不加，无统一标签）；「带标签 0 条」处理规则；异常记录清单（带标签 0 条、标签不在目录、版本链与目标法不符、多副本标签不一致、效力状态与正文矛盾）。
- **标签目录**：`--policy-labels` 支持父级前缀（如「法律」「政策/行业标签」），目录中无该父节点时按公共前缀原样返回，不再误报“未找到”。
- 版本号 0.3.0。

## v0.1.0（2026-10-30）

### 2026-11-05 标签目录接入：短名解析 + 返回标签校验（v0.2.1）

- **目录来源**：业务方提供的钉钉表格《政策分类标签清单》，4 个工作表；明细在 V2 表 G–U 列，共 1,633 条（法律 15、主题 128、行业 108〔唯一 107，「其他行业」重复〕、ICS 1382）。裁剪后导出为 `reference/policy_tags.json`（250 条；全量清单保留在内部工作区）。
- **路径规则确认**：目录的「最终标签名」就是接口 `policyLabels` 要的完整路径，无需自己拼；此前"传叶子名/半截路径返回 0"是因为写法不对，不是路径不存在（金融监管行业、市场监督管理行业均在目录内）。
- **新增 `scripts/tag_catalog.py`**：`--resolve` 短名→完整路径（叶子名唯一时直接解析，歧义时列候选）；`--check` 校验检索 JSON 里所有 `文件标签`；`--type` 列出某类全部路径。
- **legal_search 集成**：`--policy-labels` 支持短名自动解析；语义返回的标签自动对照目录，目录外标签在 stderr 提示并写入 `_legal.tag_unknown`。
- **目录裁剪**：只保留法律/主题/行业 250 条，ICS 1382 条不入 skill（与本 skill 无关），文件从 710KB 降到 62KB；未收录类型的返回标签不判为“目录外”。
- **稳定性复测（18:36—18:38，12 次）**：不传标签 0/7/7/0/0/0；传目录内完整路径 0/1/1/0/1/0——各 6 次只有 3 次非空，与路径写法无关。已把 12 次记录补进《可信搜索接口V2-召回非确定性-2026-11-05.html》3.4 节。
- 实测：`--policy-labels 金融监管行业` 正确解析为 `政策/行业标签/金融监管行业`，返回 2 条/0 条各一次（0 条仍是 V2 非确定性，与路径无关）。

### 2026-11-05 V2 参数评估 + 数据权威性默认打开（v0.2.1）

- **评估结论**：`return_full_content` 可用（返回 `全文`、`文件总字数`，但含站点导航杂质、挤占 MaterialLength）；`dataAuthority` 可用（`数据权威性` 权威/非权威）；`eff_time` 不按日期筛选（传 2020 年仍返回 2025 年版），替代不了 `--reference-date`；`validityFilter=true` 因 V2 返回 0 条频繁，无法可靠对比；`knowBase=true` 四次全 0，无法评估。
- **改动**：`semantic_search` 默认加 `dataAuthority: true`，渲染层已有 `数据权威性` 判定，来源徽标可直接受益；其余参数保持不变。
- 文档口径补充：`segmentCount` 默认 8（我们传 6，实测无法比较）；`MaterialLength` 超限会削减文章数（已在问题报告中撤掉"数量不一致"一条）。

### 2026-11-05 架构定稿：V2 主路、001-005 兜底（v0.2.1）

- **实测发现**：V2 返回的是条款级（PROVISION）原文，能直接拿到第 16/25/47/97/148/1179 条等目标条文；但召回不稳定——同一请求 24 秒内出现 6 条 → 0 条（已整理数据问题报告《可信搜索接口V2-召回非确定性-2026-11-05.html》，附 tid）。
- **SKILL.md 路由改写**：V2 是主路，且**不再因“同一部法 ≥5 条”改走法条模式**（Q6 就是这样把语义主路挤掉、只查了模型想到的条文）；政策条件筛选/正文/版本/下载降为兜底，仅在 V2 返回 0、缺条、段落不完整、版本敏感时使用。
- 语义查询写法收紧：一部法一条聚焦短查询，不把整段案情和规则混写成一条长句（实测长混写更易返回 0）。

### 2026-11-05 选本改为按需下载（v0.2.1）

- **问题**：`--max-copies` 默认 4，选本时会把前 4 份同名副本的全文全部下载下来比对——每份 = 政策正文(002) + 全文下载(005) 两次调用。Q6 一道题三次法条检索就下了 10 份全文（4+4+2），占总接口调用的一大半；而多数副本从元数据（标题、成文日期、状态）就能排除。
- **改法**：命中「非失效 + 含目标条号」的副本立即停止；失效副本只有在后面已无“像样候选”（标题匹配 ≥8 的非失效项）时才停，避免为版本链里的修改决定、实施规定等低分杂项多下全文。`--max-copies` 保留为上限。
- **实测**（同一组查询，选本结果不变）：工伤保险条例 4→2 份、社会保险法 4→1 份、人身损害赔偿解释 2→1 份、民间借贷 1 份；Q6 全文下载 10→4，整题接口调用 32→约 20。
- 保留兜底：第一份残篇/旧版时继续下下一份；`--reference-date` 版本路径不受影响。

### 2026-11-05 Q6 验收：引用块逐块比对 + 裁剪安全阀（v0.2.1）

- **重大发现：正文引用了材料里没有的“条文”**。Q6 把“根据法律法规有关规定……故意犯罪、醉酒或者吸毒、自残或者自杀……不认定为工伤”写成引用块并挂角标，但本次取回的意见（三）只有第六、七项，材料里根本没有这句话——界面显示“引用对应 21/21、已核验”，点开却找不到原文。
- **新增引用块比对**：渲染时逐块核对（剔除角标胶囊内容后，与全部材料段落做 16 字窗口匹配），找不到原文的引用块在正文标“未在材料中找到该句原文”，核验面板出“◐ 引文待核对 N 处”，并把报告结论改为“核验未通过”。Q1/Q2/Q3/Q5 回归无误报。
- **裁剪安全阀**：材料 ≤4 段、或保留段落过半时不裁剪（Q6 人身损害赔偿解释 3 段，第 7 条被转述引用、未点名条号，被裁掉后角标点开看不到误工费依据）。
- **SKILL.md**：新增“引用块只能放材料里能逐字找到的原文”“期限类结论不得补写条文中止/中断例外”两条。

### 2026-11-05 `--reference-date` 接入选本：按基准日取历史版本（v0.2.1）

- **背景**：Q4（民间借贷月息两分）需要 2015 版第 26 条（24%/36%）与 2020 版第 25/31 条并存。旧逻辑只按“最新修正日”选本，`--reference-date` 是空参数（只写进输出元数据），Agent 只能反复试查询词、人工比对正文才拿到 2015 版。
- **接口能力**：`003` 历次版本返回 `encryptedVersionId` 与 `inferredApplicableFrom/To` 适用区间；`002` 支持用 `encryptedVersionId` 取该版全文。实测 2015 版全文 4,993 字（含 24% 条文）、2020 版 9,209 字（含四倍 LPR）。
- **实现**：`resolve_law(..., reference_date)` 按适用区间选版本并取全文；跳过“关于修改…的决定”这类修正案条目；只有显式传 `--reference-date` 才走该路径，默认仍取最新版（避免版本链噪音影响普通查询）。
- **SKILL.md**：新增“时间效力特别条款优先于一般条款”规则（不得把第 25 条那类一般条款包装成“对你有利的口径”）、跨期问题两段各取对应版本；渲染示例补 `--external-data`。
- **SKILL.md**：新增跨期用法——旧段传合同成立日/行为发生日、新段传起诉日，分别取条文再合并。
- **复测发现（2026-11-05 17:24）**：分段结论正确（232/2269 天、89.85 万），但收尾句写“两段都恰好落在上限内、用同一档即可”——后段上限是 12%，24% 并不在上限内，与前面的分段计算自相矛盾。SKILL.md 补规则：跨期案件的总结句必须逐段核对上限，不得用“都在上限内/同一档”笼统收尾。
- 验证：`--reference-date 2020-01-01 --article 第二十六条` 一次取到 2015-08-06 版（选本依据注明“适用 2015-09-01～2020-08-19”）；`--reference-date 2026-11-05 --articles 第二十五条,第三十一条` 取到 2020-12-23 版；劳动合同法默认路径回归不变。

### 2026-11-05 Q4 验收：外部公开数据必须登记来源（v0.2.1）

- **现象**：Q4（民间借贷月息两分）用了 2 次 WebSearch 取 LPR，另有一个 4.15% 来自模型记忆；这些数字直接决定“12% / 89.9 万”的结论，却在报告里没有任何来源卡，正文也没有角标，而核验面板仍显示“依据溯源 3/3 · 已核验”。
- **产品口径（2026-11-05 定）**：法律依据只能用深知接口；公开经济数据（LPR、汇率、统计口径）允许联网核取，但必须标注来源与公布日期，报告单列，不计入深知材料核验。
- **SKILL.md**：新增“外部公开数据”一节——数值必须带来源与日期；模型记忆不算来源，要么联网核实并登记，要么只写公式；外部数据不挂法条角标；自检 `fact_basis` 单独说明外部数据来源。
- **渲染器**：新增 `--external-data` 参数与外部数据 JSON 格式（名称/数值/来源/公布日期/链接/说明）；知识专库单列“外部数据”卡（`scard ext`，标“未计入核验”）并加筛选页签；核验面板新增“◐ 外部数据 N 项”一行。
- 验证：Q4 真实输入重渲染，LPR 3.0% 以外部数据卡呈现（央行 2026-09-20 公告链接），核验面板如实标注未计入深知核验；4.15% 因无权威来源未登记，按新规应联网核实或改为只写公式。

### 2026-11-05 Q3 验收：段落裁剪漏引 + 自检编号错位（v0.2.1）

- **段落裁剪漏掉被引段落（重要）**：Q3 正文用行内引号引用实施办法第十一条/第十二条、复函第一项、劳动合同法第四十六条第（四）项，但裁剪器只认 `>` 引用块、且要求整段原文出现在答案中，这四段全被判"未引用"裁掉——材料卡里恰恰缺了正文引用的段落。改为滑动窗口：段落中任意连续 16 字出现在答案里即保留。验证：Q3 六段全留、复函两项全留、劳动合同法 46 条保留；Q1 仍能正常裁掉 1 段未引用内容（10→9）。
- **自检说明编号随角标重排**：报告会把角标按首次引用重排为 1..N，模型按合并 JSON 原始编号写的自检说明就会全对不上（Q3 甚至出现不存在的 [6][7]）。新增 `remap_selfcheck_numbers()`，把自检说明里的 `[n]`、"材料 n" 按同一映射改号；Q2/Q3 重渲染后与材料卡一致。
- **SKILL.md**：自检说明禁止写材料编号，改用"《法名》第X条挂在载有该条的全文材料"描述绑定关系（原 Q2 加的"照 JSON 核对编号"规则作废——重排后必然对不上）。

### 2026-11-05 Q2 验收：自检说明编号核对规则（v0.2.1）

- Q2（未缴社保被迫解除）报告整体干净：版本口径 0 处、表格走表下依据行、材料卡全 ✓、21/21 角标、5/5 自检。
- 发现一处自检说明错误：自检 JSON 的“角标绑定”把调解仲裁法写成材料 5、社保法写成材料 4，与材料卡实际编号相反。SKILL.md 新增：自检说明涉及材料编号时，必须照合并 JSON 编号逐条核对，不得凭记忆写对应关系。

### 2026-11-05 Q1 复测驱动的两处修复（v0.2.1）

- **短条文被丢弃（根因级）**：`extract_article` / `split_articles` 要求条文≥30 字，而《劳动合同法》第三十六条原文只有 28 字（"用人单位与劳动者协商一致，可以解除劳动合同。"）。指定条号取不到 → 触发"回退正文前 3 条" → Agent 以为副本残缺，连换 4 种方式重取第 36 条，白烧 2 次全文下载。现改为 `MIN_ARTICLE_CHARS = 10`。
- **取消静默回退**：指定了条号却切不出时，旧逻辑会返回"正文前 3 条"，看不出是失败。现在先在其余已下载候选里换本重切，仍没有就明确报错（"已下载的副本里都切不出 第X条：换法律名/条号重试，或改用语义模式"）。前 3 条只用于"没指定条号"的场景。
- **标题重复**：不传 `--title` 时默认值是"溯源核验报告"，导致正文页标题就是"溯源核验报告"、报告页变成"溯源核验报告：溯源核验报告"。现在默认值只在推断不出时使用，否则按输出文件名（去掉 _vN）作标题。
- 验证：`--article 第三十六条` 一次命中（28 字正常切出）；`--articles 36,47` 两条齐全；不存在的条号给出明确错误；Q1 重渲染标题为"协商解除经济补偿核算（13年3个月·月薪3万）"。

### 2026-11-05 交付物不再评价数据层版本状态（v0.2.1）

- **产品口径（徐总方向）**：版本状态属数据层问题，skill 不做评价——数据层返回哪份全文就按生效状态使用；发现版本问题写独立的数据问题报告反馈数据侧，不体现在 skill 交付物里。
- **SKILL.md**：删除"答案必须提示复核""用版本状态说明的人话"等全部规则；改为明文禁令——交付物不出现"版本待复核""库内标记失效""建议复核现行版本"，也不写"版本与核验说明"整段。`版本标记命中=false`、`版本状态存疑=true` 只在脚本内部影响选本，不向用户解释。
- **legal_search.py**：`版本状态说明` / `核验` 改为中性事实——有标记时写"原文含最新修正日 YYYY-MM-DD"，否则写"原文取自库内全文"；`选本依据` 去掉"回退到失效状态全文，版本待复核"的措辞。
- **render_trace_html.py**：材料卡徽标取消"◐ 版本待复核 / ◐ 历史版本（已失效）"分支，"✓ 已核验"只表示摘录+原文链接可回看，不承载版本结论；`neutral_verify_note()` 把旧 JSON 里的评价性说明收敛成中性事实；`strip_version_boilerplate()` 兜底删除答案里的"版本与核验说明"整段；`scrub_version_eval()` 清洗自检说明里的版本评价子句（空则显示"已核对"）。
- 仍然保留：找不到条文原文时标"待核验"（证据缺口，不是版本口径）。

### 2026-11-05 表格内角标改为表下依据行（对比实验 Q1 实测，撤销 11-04 补丁）

- **现象**：溯源核验报告结论表的单元格里挂着裸数字 `1`/`2`，点了没反应。
- **定性**：这不是"交互坏了"，而是这个交互从来不在设计里。设计稿（`reference/sample_trace_report.html`）只有"句后 jb 胶囊 → 展开原文"一种引用形态，通篇没有表格；2026-11-04 遇到表格角标时临时加了 `sup.cite-tbl` 紧凑上标，属于打补丁，报告页因此出现设计外的裸数字。
- **改法**：单元格内的 `[n]` 一律不落进格子；表格引用改在表格下一行输出"表内依据："出处行，用正常 jb 胶囊承载（点开仍是展开原文，与段落引用同一套交互）。样式 `.tbl-basis` 与引用出处行同族。
- **清理**：删除 `sup.cite-tbl` 的 CSS 与 JS 处理器、死代码 `render_src_card()`（`figure.src-card` 早已不产出，正是它把 11-04 的补丁引向了一个恒空的选择器）。
- 验证：Q1 真实输入重渲染，报告页表格内零角标、表下出现 `[1] 劳动合同法` `[2] 劳动合同法实施条例` 两枚胶囊；正文（去索引）不受影响，仍无角标。

### 2026-11-05 对比实验 Q1 驱动：语义主路化 + 选本双修复（v0.2.0）

- **架构反转（SKILL.md）**：语义模式升为主路（两段式：按法批量 + 条号显式补漏；法律本体加"法律"标签，解释/条例不加），法条模式降为辅路（版本敏感/语义不完整/≥5条没拿全才用）。依据：Q1 对比实验——法条模式对劳动合同法 4 次选本失败（残篇副本×2、实施条例冒充×1），Agent 自救改语义 33 次全中；后续 E1-E8 控制实验证明批量语义查询 2-3 次可拿全 8 条、约 10 秒。
- **legal_client 标签 0 条自动降级**：带标签查到 0 条自动裸查重试（`_legal_label_fallback` 标记）。依据：设计文档确认原子搜索内部有 M 值阈值过滤+数量保护，标签缩池后可能整池不过阈值；实测同请求非确定（两次 1/0 条）。
- **选本修复 ①派生文件剔除**：标题"减去法名"的剩余部分含实施条例/实施细则/修改决定/修正案/草案等词的副本直接剔出候选池（原只减 15 分挡不住日期+20/条号命中翻盘；实测失效回退时选中实施条例副本）。查派生法本身不受影响（回归通过）。
- **选本修复 ②article_hit 需精确同名**：条号命中优先只对 title_score=10 的副本生效——实施条例与本体法条号大量重合（条例也有 36/40/47 条），跨文件同条号会欺骗选本。
- 验证：Q1 场景劳动合同法 8 条一次命中 7 条（此前 4 次全败）；实施条例本体/民间借贷/行政处罚法回归全过。

### 2026-11-05 语义模式标签过滤试验（结论：不可用，参数保留）

- `semantic_search()` 新增可选 `policy_labels`、CLI 新增 `--policy-labels`（透传可信搜索接口 V2 的 policyLabels）。
- 实测结论：标签过滤当前不可用作语义降噪——①精确匹配、无父含子语义，父标签 `法律/法律标签/法律` 查不到带子标签 `法律/法律标签/法律/民法商法` 的法律副本（返回 0）；②同一部法的副本标签粒度不一（有的标法律子级、有的仅政策类标签）；③父、子标签单传均 0 条，父+子同传反而返回 3 条，与文档"多标签按且（AND）召回"矛盾；④无公开标签清单。SKILL.md 已标注不作常规使用，参数保留待标签治理完善后重评。

### 2026-11-05 选本层版本链标题过滤修复（T8 实测）

- 版本链条目标题带栏目/括注后缀（实测《行政处罚法》2021 版条目标题="行政处罚法【执法职责、执法依据、执法程序】"）时，norm_title 剥掉【】后三条保留规则全漏，2021 条目被当串档版本滤掉，latest 落到 1996 制定日，核验说明错写"最新修正日 1996-03-17"。新增规则：原始标题以法名开头且剩余部分以括注（【（(〔[）开头的条目视为本法版本；"实施条例"等实体性后缀仍被排除，串档保护不变。
- 验证：行政处罚法 latest 1996-03-17→2021-01-22、标记命中 2021、核验说明正确；食品安全法（串档案例）、劳动合同法、民间借贷（决定标题案例）回归通过。

### 2026-11-05 SKILL.md 术语措辞矛盾修复（T5–T7 连续三次复发溯源）

- 正文反复出现"版本标记未命中，建议人工复核现行版本"接口术语，根源不是模型违规，而是 SKILL.md 自相矛盾：一节禁止正文出现 `版本标记命中`（审计字段外泄规则），另一节却逐字教写"答案中必须加一句'版本标记未命中…'"。已把四处教写接口口径的措辞全部改为 `版本状态说明` 的人话（"版本信息待复核，建议人工核对现行版本"）。

### 2026-11-05 合并层段落去重加强（T5 实测）

- **归一化加强**：段内去重原先只去空白，法条模式与语义模式两份副本全半角标点不一（"(一);" vs "（一）；"）时同一条文比不相等、双份并存。改为去全部空白与标点后比对。
- **同条号旧版混入去重**：语义召回的旧版条文段（实测：2004 版《工伤保险条例》第十四条"机动车事故"，与 2010 版"非本人主要责任的交通事故…"并存一卡）——标题尾级同为"第X条"的段落只保留内容最长的一段。
- 端到端验证：T5 真实输入（法条 + 语义两路）合并，工伤保险条例 7 段 → 5 段（14/17/30/33/37 各一）。

### 2026-11-05 渲染器四项修复（T4 实测）

- **未引用段落裁剪（默认开启）**：检索侧 `--articles` 常多拉条号防漏（T4 把司法解释 13 条全拉、正文只引 5 条），材料卡与溯源面板原先展示全部段落。渲染时按答案裁剪：条号被点名、或段落原文（含款级节选）出现在答案引用块中的段落保留，其余不展示；整篇匹配不上时保留全部（防材料卡变空）。`--no-trim-uncited` 可关闭。T4 实测：食安法 7→2、司法解释 13→5、消保法 3→1，报告 210K→144K。

- **`strip_tags` 误删正文（严重）**：`normalize_citations` 对答案做清洗时用 `<[^>]+>` 删"HTML 标签"，T4 答案里"800 元 < 1000 元，此时按 1000 元赔"的半角小于号从 `<` 一路匹配到两行后引用块开头的 `>`，中间正文被整段删除，且引用块丢失 `>` 前缀退化为普通段落。现改为 `</?[a-zA-Z][^>]*>`（`<` 后必须跟字母才算标签），数学比较不受影响；T4 已重渲染 v2，丢句在正文/去索引/导出三处全部恢复。
- **引用出处行按标注样式渲染**：法条引用块后的"《法名》第X条 [n]"单行，原先按普通段落输出，读起来像断在段尾的不完整句子。解析器新增 `quote_attr` 块类型（紧跟 quote、以《开头、含条/款、无句号、≤160 字），渲染为小号灰色"—— 出处"标注行。
- **原问题长题干左对齐**：`orig-q` 居中对齐下长题干换行断口像句子被切坏；超过 60 字自动加 `long` 类改左对齐。

### 2026-11-04 WorkBuddy 首测修复

- **修复 `merge_search_results.py` 合并丢字段**：`_to_article` 原先只白名单保留标题/数据源/日期/URL/段落，合并后 `文章Id` 与法律审计字段全部丢失，下游按 `文章Id` 回填版本元数据会 `KeyError`（WorkBuddy 首测实测），版本状态/标记也只能手工按标题补。现透传 `文章Id`、`发布或实施机构`、`原始标题`、`文件标签`、`生效日期`、`版本状态`、`版本标记`、`版本标记命中`、`版本状态存疑`、`历次版本数`、`选本依据`、`核验`。
- **SKILL.md 新增三条交付规则**：① “待核验”前必须先用 `legal_search.py` 跑一次目标条号，未跑不得写“未取到”；② 年限折算/金额算例必须写出折算过程并复核；③ 条文原文没有的推论（如“税前/实发”）必须标“按通常口径”或删除。
- 首测发现但属模型生成层、未改代码：答案中“15 年 2 个月按 16 个月”折算错误（最终因 12 年封顶结果未受影响，但过程错误）；“实施条例第 25 条未取到”未实际检索就标待核验。两条已通过 SKILL.md 规则约束。
- **重测发现（2026-11-04）**：WorkBuddy 的 Write 工具对已存在文件要求先 Read；同一 skill 目录重复测试时，固定文件名 `legal_question.txt` 会写入失败（重测实测），Agent 被迫改用 `ec47_question.txt` 绕过。SKILL.md 新增“重复测试用任务短标识命名”规则。
- **正文引用块渲染修复（2026-11-04）**：Agent 用法条原文时常写 `> 第四十七条 …`，渲染器原先不解析 `>`，导致大于号原样显示。`render_trace_html.py` 现支持 Markdown 引用块（`quote` 块 + `.doc-quote` 样式），同一引用块内多行合并为一段；SKILL.md 补充引用块写法说明。
- **第二题重测（2026-11-04）**：语义模式 → 多法条合并链路跑通（13 路输入合并为 4 篇材料，引用块渲染 10 处生效）。发现答案层绝对化表述错误：“第三十九条是唯一公司不用给任何补偿的情形”——实际第 37 条主动辞职、第 36 条劳动者提出协商一致、第 46 条第 5 项、第 44 条第 2/3 项、第 71 条非全日制终止等也可能无补偿。SKILL.md 新增“绝对化表述必须封闭列举/做反例检查”规则；“应得工资=税前”仍属推断，已在规则中补例。
- **第三题重测（2026-11-04）**：司法解释长标题链路跑通——《最高人民法院关于审理民间借贷案件适用法律若干问题的规定》正确选中 2020 年法释〔2020〕6号（状态 OTHER、版本标记 2020-08-19 命中），合并为 1 篇材料含第 1、24–31 条；报告 329K 绿、无缺链接、18 处引用块正常。发现 `merge_search_results.py` 的 `--search-key` 原先要求数量与输入数一致，Agent 传 1 个 key 配 9 个输入时首跑报错后重试；已改为“只传 1 个时应用到全部输入”，SKILL.md 同步说明。
- **多条款模式（2026-11-04）**：`legal_search.py` 新增 `--articles 38,39,40,47`，同一部法一次解析、一次下载、切出多个条号；输出 1 篇材料 + 多段落，`_legal.articles` / `missing_articles` 记录请求与未切出条号。实测劳动合同法 8 条 3.1 秒、民间借贷司法解释 9 条 2.8 秒，替代原先逐条 8–9 次解析/下载；SKILL.md 与 README 已补用法，建议同一部法不再逐条拆路。
- **接口字段外泄修复（2026-11-04）**：PIPL 测试答案正文出现“版本字段实际取值”表，把 `EXPIRED_OR_REPEALED`、`validityStatus`、`版本标记命中=True`、`版本状态存疑=True` 等接口字段原样展示给用户。已给 `legal_search.py` 增加人话字段 `版本状态说明`（“库内标记为失效，版本待复核”等）；SKILL.md 明确审计字段只留在报告材料卡/JSON，正文与自检说明不得出现接口字段名、枚举、布尔值、内部文件名或文章Id；PIPL 报告已重渲染为 v4，正文/核验单零接口字段。
- **表格角标渲染修复（2026-11-04）**：多条款测试中，表格单元格内的 `[n]` 被渲染成句后引文胶囊（jb），窄单元格下显示异常，Agent 只能手工删掉表格角标。`render_trace_html.py` 现对表格单元格改用紧凑上标 `sup.cite.cite-tbl`，点击滚动到对应材料卡并高亮，不再塞入展开面板；正文段落胶囊行为不变。已用含表格角标的样例验证通过。
- **来源标注与“已核验”徽标修复（2026-11-04）**：T1 公司法第 88 条测试发现，可信搜索接口 V2 语义召回的批复材料 `数据源` 直接返回商业库“威科网站政策文件库”、`源网址` 缺失；核验单虽提示 1 条无原文链接，材料卡却仍显示绿色“✓ 已核验”，属于徽标假阳性。`render_trace_html.py` 现要求“已核验”必须同时具备摘录与原文链接/快照，否则显示黄色“◐ 待补原文链接”；`render_source_links` 恢复对 `policyUrl` 的展示（“官方原文”），可与商业库镜像的“查看全文”并列。T1 报告已补威科镜像链接与最高人民法院官网链接并重渲染。
- **多法合并报告措辞与版本徽标修复（2026-11-04）**：多法合并报告（劳动合同法 + 劳动争议调解仲裁法 + 社会保险法）正文、材料卡、自检说明仍残留“库内版本标记命中/未命中”等接口口径。`legal_search.py` 的 `核验` / `版本状态说明` 改为“已核验为现行版本（正文含最新修正日 …）”“未找到版本日期信息，建议复核现行版本”“库内标记为失效，版本待复核”；`render_trace_html.py` 对版本未核清的材料不再打绿色“✓ 已核验”，改为黄色“◐ 版本待复核”，避免与下方说明自相矛盾。报告已重渲染，正文与材料卡零“版本标记命中/未命中”、零接口枚举。
- **绝对化表述规则加强（2026-11-04）**：多条款答案出现“第三十九条是唯一既不预告也不补偿的解除类型”。SKILL.md 新增：“唯一”修饰解除类型必须限定范围（如“在用人单位单方解除中”）并给出反例；补充劳动合同法三类高频绝对化陷阱（无补偿不止 39 条、经济补偿≠赔偿金、N+1 的 +1 是代通知金）。

首个版本，基于「深知可信搜索 SkillHub 版」的结构与核验报告体系改造。

### 新增

- `scripts/legal_client.py`：封装 001 政策条件筛选、002 政策正文、003 历次版本、005 全文下载、012 可信搜索 V2。
- `scripts/legal_search.py`：
  - 法条模式：`--law` + `--article`，定位法律 → 查版本 → 取全文 → 按条号切分；
  - 语义模式：`--query`，调 012 召回候选材料；
  - 选本规则：排除 `EXPIRED_OR_REPEALED`；`OTHER` 暂按现行有效；用 003 最新修正日期做正文标记校验；标题精确度/成文日期/正文长度加权排序；
  - 输出与可信搜索同构的 `content.data.检索文章`，可直接进渲染器。
- `SKILL.md`：法律场景的工作流、引用规范、五项自检、报告与交付纪律。
- `README.md`：能力范围、目录、快速开始、接口清单。

### 调整

- `render_trace_html.py`：品牌文案改为「深知法律助手」；检索通道显示改为「深知法律检索」；输入说明改为 `legal_search.py`。
- `initialize.py`：话术从政策口径改为法律口径。
- `attribution.json`：`source` 改为 `dknowc-legal-assistant`。
- 移除 `trusted_search.py`、`deep_query.py`、`deep_convert.py`（法律 Skill 不使用深度搜索通道）。

### 已知限制

- `validityStatus=OTHER` 是文件级状态，同一部法的不同镜像副本可能新旧混杂；选本依赖 003 最新修正日期 + 正文标记校验，仍可能漏判，报告中如实记录「版本标记命中」。
- 003 版本链存在噪音（版本 ID 可能指向修改决定或无关文件），本版本只用其最新修正日期，不直接按版本 ID 取正文。
- 001 返回多个地方镜像副本，无权威源标识；当前按标题/日期/正文标记排序，尚未做权威源白名单。
- 仅覆盖中国大陆法律；港澳台及外国法不在范围。
