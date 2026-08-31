# 官方 6.4.2 更新调研与自维护分支兼容性评估

调研时间：2026-08-31（Asia/Shanghai）

范围：只读核对官方 `menglimi/astrbot_plugin_private_companion` 的 `v6.4.1..v6.4.2`，并与本地 `custom-maintenance` 分支比较。未执行合并、部署或运行时数据修改。

## 结论摘要

- `6.4.2` 的重点不是好感度，而是 AstrBot 4.27.4 数据库兼容、群聊上下文与 LLM 自主分段、主动候选队列、纯媒体历史持久化、生图提示词兼容，以及陪伴面板联动优化。官方依据见 [6.4.2 Release](https://github.com/menglimi/astrbot_plugin_private_companion/releases/tag/v6.4.2) 和 [v6.4.2 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.2/CHANGELOG.md)。
- 当前 `custom-maintenance` 已经包含 `v6.4.2` 的前 4 个官方提交，实际分叉点是 [`1d831025`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/1d831025e022ced1ab3c7e257144e38e47d2b7d2)，不是 `v6.4.1` 标签本身。因此待吸收的是分叉点之后的 17 个拓扑提交。
- 对 `HEAD=6842317e` 与 `v6.4.2` 进行 Git 三方合并模拟，得到 2 个内容冲突：`README.md` 和 `main.py`。`event_dispatch.py`、`metadata.yaml` 同时被两边修改但可自动合并。模拟只生成临时树对象，没有更新工作树或分支引用。
- `main.py` 的冲突很大一部分由官方提交把整文件改为 CRLF 引起；忽略行尾后，双方的功能修改区并没有直接落在同一逻辑块，但仍必须人工保留自维护分支的关系迁移/回放修复。
- 官方 `v6.4.1..v6.4.2` 没有修改 `command_handlers.py` 或 `relationship_*.py`；`page_api_users_groups.py` 只增加群聊 Bot 回复投影。因此 `6.4.2` 没有提供新的好感度查询或修复当前自维护的“陪伴群 好感度”功能。依据为官方比较页及本地逐文件差异：[`v6.4.1...v6.4.2`](https://github.com/menglimi/astrbot_plugin_private_companion/compare/v6.4.1...v6.4.2)、[`c9a46bf9`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/c9a46bf9e6cea0e58b88ab0ff355471b33b57616)。

## 版本身份

| 项目 | 结果 | 一手来源 |
| --- | --- | --- |
| `v6.4.1` tag 对象 | `7453099e653eafa725390af57fc9f8434b61687d1` | [v6.4.1 tag](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.1) |
| `v6.4.1` 对应 commit | `8d708fa713aa282b4c1fab82881ae13379def890` | [`8d708fa7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/8d708fa713aa282b4c1fab82881ae13379def890) |
| `v6.4.2` tag 对象 | `1f7f946d49fc575bbc376e66715fd363df1f67d1` | [v6.4.2 tag](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.2) |
| `v6.4.2` 对应 commit | `61b30cb7e00d0f3319376262f0ffb42710f8c029` | [`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029) |
| 官方发布时间 | 2026-08-27 18:37:07（北京时间） | [6.4.2 Release](https://github.com/menglimi/astrbot_plugin_private_companion/releases/tag/v6.4.2) |
| 官方安装包 | `astrbot_plugin_private_companion-v6.4.2.zip` | [Release asset](https://github.com/menglimi/astrbot_plugin_private_companion/releases/download/v6.4.2/astrbot_plugin_private_companion-v6.4.2.zip) |

官方对比显示 `v6.4.2` 相对 `v6.4.1` ahead 21、behind 0；21 包含 PR 合并提交，按 first-parent 观察为 14 个主线提交。来源：[官方 compare](https://github.com/menglimi/astrbot_plugin_private_companion/compare/v6.4.1...v6.4.2)。

## 用户可感知的更新

### 1. AstrBot 4.27.4 数据库兼容

- SQLite WAL 优化只作用于陪伴插件自己的数据库，不再修改 AstrBot 主库、知识库、其他插件数据库，也移除了向 AstrBot SQLAlchemy 引擎安装连接钩子的行为。这会降低共享连接池、锁和 `no active connection` 类问题。来源：[官方 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.2/CHANGELOG.md)、发布提交 [`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029)。
- AstrBot 人格查询超时后，插件不再取消底层数据库任务；同一人格的并发读取会复用未完成任务。官方新增 `tests/test_astrbot_4274_database_compat.py` 覆盖超时保护、任务复用和数据库隔离。来源：[`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029)。

### 2. 群聊上下文与分段回复

- 群聊上下文改为插件整理的结构化时间线，并新增“启用群聊历史消息注入”“拦截 AstrBot 群聊对话注入”“群聊上下文消息数”“最大注入字数”等控制，避免插件与 AstrBot 重复注入历史。来源：[`c9a46bf9`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/c9a46bf9e6cea0e58b88ab0ff355471b33b57616)、[`ac8da502`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/ac8da50292e3b820653c65a34367fdf2595de899)、[`7e73cd1b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7e73cd1b265f7c37447f0c6bbf0bd1a80a6a5585)。
- 新增 LLM 自主分段：模型可用独立标记控制消息边界；保留插件规则分段作为独立子开关。重复标点、字面逗号清理标记和英文空格切句也得到修复。来源：[`828c16f3`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/828c16f367c36bfd5f26b0ffacbbee2c3ecc9093)、[`59dacf7b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/59dacf7b3b5c34e62d4b638a2b3996b2879e3fc6)、[`690d9f51`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/690d9f5145b8908bf9abbedd8db66e02ad4e0d64)、[`bdd45e2b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/bdd45e2b25af0a73bea504f84545be8b842795c8)。

### 3. 主动陪伴队列与去重

- 被高优先级内容挤占的主动候选可以进入待发送队列；“外部分享类主动优先级”和“排队候选最长存活小时数”从硬编码变为可配置，默认分别为 `48` 和 `2` 小时。来源：[`30ffddb1`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/30ffddb153d34b11c680c05ff16ef49330d8116e)、[`159ba9d8`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/159ba9d873560d5cd2a188aa00be88836f295a52)。
- 主动消息主题去重不再把模板化 `motive` 计入签名，主要按 `topic` 判断，减少不同内容被误判重复。来源：[`6274ad12`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/6274ad128d6e664f3c243a20b452f3a4f30502c1)。
- 主动候选、表情资源、外部分享、私聊回复持久化等并发边界进一步收敛。来源：[`5ed3803d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5ed3803dc56e36328525372956d47fdfe60421fe)、[官方 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.2/CHANGELOG.md)。

### 4. 图片、语音与生图兼容

- 纯图片、语音等没有正文的回复也会写入会话历史，避免会话记录断档。来源：[`8c2d982b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/8c2d982b1148d521e0a4889f4ba1b8309b011d5e)。
- 生图工具提示词会按 NAI、自然语言或传统标签模式注入正确格式；保存负面提示词与参考图策略后，运行时状态也会同步。来源：[`5bc3c9b4`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5bc3c9b47cbfff00c93c5a94558b6261426a3245)、[`1d831025`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/1d831025e022ced1ab3c7e257144e38e47d2b7d2)。

### 5. 面板与联动

- 两套陪伴面板入口同步现实触及新版布局、成员目录群聊导航和运行状态展示，减少两个入口界面不一致。来源：[`43f0a7cb`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/43f0a7cb511e5a2c1deb2f59e082fa8c8ce8fa05)、[`159ba9d8`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/159ba9d873560d5cd2a188aa00be88836f295a52)、[`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029)。
- 现实触及兼容没有 `available` 字段的旧版米家桥接快照，可从实际能力数据恢复入口，但仍尊重上游明确的不可用状态。来源：[官方 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.2/CHANGELOG.md)、[`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029)。

### 6. 其他源码层变化

- 增加“发送前敏感凭据脱敏”配置，默认开启；关闭只影响最终回复文本，工具参数、内部历史和其他插件链路仍保持脱敏。来源：[`b5ccf398`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/b5ccf39804c7e6226deec62ac22ee97979831bc2)。
- 新增 `persona_sqlite_store.py`，把次级人格资料的旧 JSON 迁移到插件自有 SQLite，并做严格 JSON 校验、回读校验和 `quick_check`。这项源码变化没有在 6.4.2 CHANGELOG 中单列，但存在于正式标签。来源：[`c9a46bf9`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/c9a46bf9e6cea0e58b88ab0ff355471b33b57616)。

## 完整提交比较

以下为 `v6.4.1..v6.4.2` 的 21 个拓扑提交。前 4 个已经是本地自维护分支的祖先。

| # | 提交 | 说明 | 当前分支 |
| ---: | --- | --- | --- |
| 1 | [`b5ccf398`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/b5ccf39804c7e6226deec62ac22ee97979831bc2) | 可配置发送前敏感凭据脱敏 | 已包含 |
| 2 | [`c9a46bf9`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/c9a46bf9e6cea0e58b88ab0ff355471b33b57616) | 重构群聊上下文与结构化提示词 | 已包含 |
| 3 | [`bdd45e2b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/bdd45e2b25af0a73bea504f84545be8b842795c8) | 修复主动消息英文空格切句 | 已包含 |
| 4 | [`1d831025`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/1d831025e022ced1ab3c7e257144e38e47d2b7d2) | 保存负面提示词策略后保持运行时状态 | 已包含／实际分叉点 |
| 5 | [`43f0a7cb`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/43f0a7cb511e5a2c1deb2f59e082fa8c8ce8fa05) | 优化成员目录群聊导航 | 待吸收 |
| 6 | [`ac8da502`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/ac8da50292e3b820653c65a34367fdf2595de899) | 群聊历史上下文控制 | 待吸收 |
| 7 | [`59dacf7b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/59dacf7b3b5c34e62d4b638a2b3996b2879e3fc6) | 收敛分段回复重复标点 | 待吸收 |
| 8 | [`828c16f3`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/828c16f367c36bfd5f26b0ffacbbee2c3ecc9093) | LLM 自主分段 | 待吸收 |
| 9 | [`690d9f51`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/690d9f5145b8908bf9abbedd8db66e02ad4e0d64) | 展示字面逗号清理标记 | 待吸收 |
| 10 | [`5f7cafea`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5f7cafea6f9ecc557d0d62a12c8a60ade5da8aa8) | 合并 PR #175：群聊历史与自主分段 | 待吸收（合并提交） |
| 11 | [`6274ad12`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/6274ad128d6e664f3c243a20b452f3a4f30502c1) | 主动主题去重只按 topic | 待吸收 |
| 12 | [`30ffddb1`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/30ffddb153d34b11c680c05ff16ef49330d8116e) | Share 优先级与队列存活参数化 | 待吸收 |
| 13 | [`7e73cd1b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7e73cd1b265f7c37447f0c6bbf0bd1a80a6a5585) | 修复群聊历史为空时的注入判断 | 待吸收 |
| 14 | [`ccafe33d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/ccafe33dd746df456ad62a47644b23e232678108) | 合并 PR #176：主动主题去重 | 待吸收（合并提交） |
| 15 | [`fb20ba1f`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/fb20ba1f58b74748ee1b341f4972b65af5f5dea6) | 合并 PR #177：Share 参数化 | 待吸收（合并提交） |
| 16 | [`f46c7099`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/f46c709975b6e5e860cb4fae912dfddce5dd9937) | 合并 PR #179：群聊历史空值判断 | 待吸收（合并提交） |
| 17 | [`159ba9d8`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/159ba9d873560d5cd2a188aa00be88836f295a52) | 面板与主动陪伴稳定性 | 待吸收 |
| 18 | [`5ed3803d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5ed3803dc56e36328525372956d47fdfe60421fe) | 主动陪伴与表情资源稳定性 | 待吸收 |
| 19 | [`5bc3c9b4`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5bc3c9b47cbfff00c93c5a94558b6261426a3245) | 生图工具提示词注入兼容 | 待吸收 |
| 20 | [`8c2d982b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/8c2d982b1148d521e0a4889f4ba1b8309b011d5e) | 纯媒体回复写入历史 | 待吸收 |
| 21 | [`61b30cb7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/61b30cb7e00d0f3319376262f0ffb42710f8c029) | 发布 6.4.2 / AstrBot 4.27.4 兼容 | 待吸收 |

## 文件变化规模

本地对官方标签执行：

```bash
git diff --name-status v6.4.1..v6.4.2
git diff --shortstat --ignore-cr-at-eol v6.4.1..v6.4.2
```

结果：

- 91 个文件变化：19 个新增、72 个修改、0 个删除。
- 忽略 CRLF/LF 差异后为 13,511 行新增、1,976 行删除。
- 普通统计显示 89,736 行新增、78,201 行删除；这是 `main.py`、`page_api.py`、`proactive_engine.py`、面板文件等被行尾转换放大的结果，不代表真实功能代码全部重写。对应大规模整理提交为 [`159ba9d8`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/159ba9d873560d5cd2a188aa00be88836f295a52)。

新增的核心运行模块包括：

- `conversation_injection_plan.py`
- `conversation_prompt_section.py`
- `group_context_interception.py`
- `group_prompt_context.py`
- `persona_sqlite_store.py`
- `segmented_message.py`

其余新增文件主要是上述能力及 AstrBot 4.27.4 兼容的回归测试。完整文件清单见 [官方 compare](https://github.com/menglimi/astrbot_plugin_private_companion/compare/v6.4.1...v6.4.2)。

## 与 `custom-maintenance` 的实际关系

核对时本地状态：

- 分支：`custom-maintenance`
- HEAD：`6842317e336d34a19fcea0d24c31efd578139c00`（`fix: reject unsynced relationship updates`）
- 与 `v6.4.2` 的 merge-base：`1d831025e022ced1ab3c7e257144e38e47d2b7d2`
- 自维护分支相对该分叉点有 6 个自定义提交，涉及群内关系称谓、关系迁移回放、更新源和关系保存一致性。

从真实分叉点 `1d831025..v6.4.2` 计算，官方待吸收范围为 48 个文件；忽略行尾后约 6,081 行新增、1,291 行删除。双方同时修改的文件只有 4 个：

| 文件 | 自维护修改 | 官方修改 | 三方模拟 |
| --- | --- | --- | --- |
| `README.md` | 增加“陪伴群 好感度”命令与隐私说明 | 面板/文档大幅整理并转换行尾 | 内容冲突 |
| `main.py` | 关系读取代际标记、迁移恢复、回放追平 | 数据库兼容、群聊上下文、分段与其他运行时改动，且整文件行尾转换 | 内容冲突 |
| `event_dispatch.py` | 修复无法解析的 `@` 目标，避免错认发言者 | 分段、发送和表情/持久化相关改动 | 自动合并 |
| `metadata.yaml` | 固定自维护更新源、增加好感度命令 | 版本号升至 `6.4.2` | 自动合并 |

自维护分支的下列核心关系文件不在官方分叉点后的改动范围内，因此没有文本级冲突：

- `command_handlers.py`
- `migration_coordinator.py`
- `migration_replay.py`
- `page_api_users_groups.py`
- `relationship_account_store.py`
- `relationship_ledger.py`
- 对应的关系/迁移回归测试

注意：`page_api_users_groups.py` 在完整的 `v6.4.1..v6.4.2` 中确实被官方改过，但改动属于已经进入本地祖先的 [`c9a46bf9`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/c9a46bf9e6cea0e58b88ab0ff355471b33b57616)，内容是投影 `recent_bot_replies` 和 `active_bot_conversation`，不是关系好感度。

### 合并模拟证据

使用 Git 自带三方合并树模拟：

```bash
git merge-tree --write-tree --messages HEAD v6.4.2
```

输出明确报告：

```text
CONFLICT (content): Merge conflict in README.md
CONFLICT (content): Merge conflict in main.py
Auto-merging event_dispatch.py
Auto-merging metadata.yaml
```

此命令没有 checkout、merge 或更新任何分支引用。模拟后工作区仍只包含本调研文档这一项新增。

## 风险判断与建议

总体风险：**中等，可控，但不适合直接在生产分支一键合并。**

1. `README.md` 冲突容易解决，但必须保留自维护的“陪伴群 好感度”说明。
2. `main.py` 虽然逻辑块未直接重叠，官方 CRLF 转换会造成整文件冲突；应先统一行尾，再人工确认自维护的 `req041` 读取代际、恢复暂停迁移和回放追平逻辑全部保留。
3. `metadata.yaml` 自动合并后仍需确认 `repo` 保持 `varrge/.../tree/custom-maintenance`，版本号升级为 `6.4.2`，帮助中保留“陪伴群 好感度”。
4. `event_dispatch.py` 虽可自动合并，但两边都影响群聊发送链，应运行 `@` 身份解析、LLM 分段、表情资源与纯媒体历史测试。
5. 合并后的最低验证集应覆盖：官方 `test_astrbot_4274_database_compat.py`、群聊上下文与分段测试、主动候选/分享优先级测试，以及自维护的 `test_group_companion_command_status.py`、`test_req041_*` 和 `test_req028_user_update_contract.py`。
6. 官方仓库截至本次核对已经存在 `v6.4.2a`、`v6.4.3`、`v6.4.4` 至 `v6.4.4e`；如果目标是长期跟随官方，正式动手前应再决定是只吸收 `v6.4.2`，还是直接评估较新的稳定标签。官方当前主线可见 [`upstream/main`](https://github.com/menglimi/astrbot_plugin_private_companion)。

## 复核命令

```bash
git fetch upstream --tags --prune
git rev-parse v6.4.1^{} v6.4.2^{}
git log --reverse --format='%H %s' v6.4.1..v6.4.2
git diff --name-status v6.4.1..v6.4.2
git diff --shortstat --ignore-cr-at-eol v6.4.1..v6.4.2
git merge-base HEAD v6.4.2
git merge-tree --write-tree --messages HEAD v6.4.2
```
