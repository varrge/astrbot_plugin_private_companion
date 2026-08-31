# 官方 6.4.4 更新调研与自维护分支兼容性评估

调研时间：2026-08-31（Asia/Shanghai）

范围：只读核对官方 `menglimi/astrbot_plugin_private_companion` 的 `v6.4.4`、`v6.4.4a` 至 `v6.4.4f` 标签、对应提交、源码和测试，并与当前 `custom-maintenance`（`2fbcb974`，官方基线 `v6.4.2a`）比较。未执行合并、部署或运行时数据修改。

## 结论摘要

- `6.4.4` 不是好感度功能版。主更新是插件内部 LLM 流式累积、扩展插件热重载连接、陪伴扩展状态检查、生图联动、资料柜密码兼容、回复分段归属，以及源码中未在发布说明单列的外部日程素材扩展点和身份/主动发送授权加固。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`v6.4.3...v6.4.4`](https://github.com/menglimi/astrbot_plugin_private_companion/compare/v6.4.3...v6.4.4)。
- `v6.4.4a` 至 `v6.4.4f` 不是六轮新功能开发，而是同一版本族的兼容性热修复：目录拆分兼容、旧 Image API、Image 在线诊断、自拍排障、资料柜受保护路由、资料归档前后端联动。来源：各标签 CHANGELOG 与提交，详见下表。
- 如果要升级，候选应是 `v6.4.4f`，不建议停在裸 `v6.4.4`。`e` 才恢复资料柜受保护路由，`f` 才把两套面板和通用 `archive_item` 重新接回这些正式路由。来源：[`7a85085f`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7a85085ffa2d04842fe753c8dbb63ea27137c4b8)、[`2ad6f302`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/2ad6f3029669850099324ff8f5202e8ef4b6c08a)。
- 官方 `v6.4.4f` 没有 `陪伴群 好感度` 命令；该能力仍是我们的自维护功能，合并时必须保留。官方范围还会覆盖关系保存、群观察目录、图片投递和回复去重的相邻代码，不能用官方文件直接覆盖。来源：对官方标签执行 `git grep -n '陪伴群.*好感度' v6.4.4f` 无结果，以及下文逐文件比较。
- 当前分支到 `v6.4.4f` 的真实三方合并模拟有 20 个冲突文件，并覆盖上述全部自维护关键链路。建议单独建升级分支，人工移植并跑完整回归后再部署，不建议在生产分支直接合并。

## 版本身份

| 版本 | 对应提交 | 提交时间（北京时间） | 性质 | 一手来源 |
| --- | --- | --- | --- | --- |
| `v6.4.4` | `3c467169` | 2026-08-30 22:26 | 功能整合版 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/3c467169c821f274b65cb75073f7c3da66de57a7) |
| `v6.4.4a` | `a111368e` | 2026-08-31 03:54 | 目录与兼容补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4a)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a111368eee39ba9c2a9cb045ac7bfb292d528346) |
| `v6.4.4b` | `93282c21` | 2026-08-31 13:25 | Image 旧接口补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4b)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/93282c218bbfce6feae5dfbcea46331df7221169) |
| `v6.4.4c` | `a0f6bd2d` | 2026-08-31 14:13 | Image 诊断补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4c)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a0f6bd2d236f418035734d4359a35035a0df6289) |
| `v6.4.4d` | `a91b4c5d` | 2026-08-31 16:57 | 自拍排障补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4d)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a91b4c5d7212652903cf5f534bfd149d975909d9) |
| `v6.4.4e` | `7a85085f` | 2026-08-31 17:59 | 资料柜路由补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4e)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7a85085ffa2d04842fe753c8dbb63ea27137c4b8) |
| `v6.4.4f` | `2ad6f302` | 2026-08-31 18:20 | 资料归档联动补丁 | [标签](https://github.com/menglimi/astrbot_plugin_private_companion/tree/v6.4.4f)、[提交](https://github.com/menglimi/astrbot_plugin_private_companion/commit/2ad6f3029669850099324ff8f5202e8ef4b6c08a) |

本地对象显示 `v6.4.4` 至 `e` 是 annotated tag，`v6.4.4f` 是直接指向提交的 lightweight tag；这不影响代码内容，但说明 `f` 的标签元数据形式与前几个不同。

## `v6.4.4` 正式版更新

### 1. 插件内部 LLM 调用支持流式累积

- 新增 `enable_llm_streaming` 配置。它只控制插件自己的后台 LLM 调用，例如私下创作、日程生成、审校和续写，不等于 AstrBot 全局流式回复。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`4587575b`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/4587575bcae9faddc0f1188bffa4cff31f4ae16b)。
- 开启后通过 Provider 的 `text_chat_stream` 累积 chunk；Provider 不支持、返回空流或能力缺失时回退原有非流式调用，短任务仍走非流式。官方新增流式、空流、超时和回退测试。来源：[`token_budget.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/token_budget.py)、[`tests/test_llm_streaming.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_llm_streaming.py)、[`af3a5ea4`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/af3a5ea45292cea1ac120393e0d61b4228413f45)。
- 实际收益主要是降低长输出经过 OpenAI 兼容中转时一次性响应丢包或截断的概率；它不会让最终聊天消息自动变成边生成边发送。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)。

### 2. 扩展插件热重载与陪伴扩展检查

- 生图、创作、NAI、现实触及优先解析当前模块 getter 或 AstrBot 当前注册表实例，减少热重载后“旧模块单例”和“新注册实例”不一致造成的假未安装、假不可用。屏幕伙伴和记忆桥接也补了对应兼容路径。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`63e8ea55`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/63e8ea55f2a45f510dcde2c5af5affa58b87b37e)。
- 陪伴面板总览增加“陪伴系插件连接检查”，集中显示主插件、记忆、生图、创作、现实触及、NAI 的发现/启用/可用状态，并提供重新检查、排障和功能页入口。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`34d599b2`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/34d599b2407277d841720b08be5431c3f2f4d48b)。
- 生图在线 API 测试发现旧实例时会清缓存并重新发现；确认接口过旧时给出重载/重启提示，而不是统一报“未安装”。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`tests/test_image_api_endpoint_management.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_image_api_endpoint_management.py)。

### 3. 资料柜密码兼容

- 恢复 `_ensure_bookshelf_password_async` 及兼容导出，修复 `陪伴 输出夹层密码` 和页面解锁调用缺失方法的问题；已有密码不会因升级被替换。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`f6a1e0f6`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/f6a1e0f6efd498a622886e87d7f73a5e83f3fd4d)、[`reading_archive.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/reading_archive.py)。
- 注意：基础版只修了密码能力，不代表资料柜页面链路已经完整；受保护路由和归档前端联动分别到 `e`、`f` 才补齐。来源：[`7a85085f`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7a85085ffa2d04842fe753c8dbb63ea27137c4b8)、[`2ad6f302`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/2ad6f3029669850099324ff8f5202e8ef4b6c08a)。

### 4. 回复分段只处理本插件结果

- 插件创建的结果增加 `_private_companion_owned_result` 归属标记；全局分段钩子不再改写其他插件的普通群聊文本，同时保留私聊、引用、TTS 和反应链的兼容。来源：[v6.4.4 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/CHANGELOG.md)、[`event_dispatch.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/event_dispatch.py)、[`tests/test_segmented_result_ownership.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_segmented_result_ownership.py)。
- 这项更新与我们的“前置语音组件后仍正确绑定 Reply”同属分段/组件排序链，合并时必须同时跑两边测试，不能只保留任一方。来源：官方 [`test_segmented_result_ownership.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_segmented_result_ownership.py) 与当前分支 [`test_segmented_component_planner.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/tests/test_segmented_component_planner.py)。

### 5. CHANGELOG 未单列但正式标签已包含的变化

- 日程生成和主动消息增加可选的外部“今日实况”素材扩展点；内容会经过清理，并明确作为生活素材而非既定事实。未安装提供方或调用失败时不阻断生成。来源：[`4fbcf039`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/4fbcf039c770fbcae134147394fe1c3f6965263a)、[`763a6250`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/763a62502456842da8b9360e00f9531a5e6c1be9)、[`5708ad07`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/5708ad07d756e79ebf39c0e7aec267e33181b175)、[`tests/test_planning_reference_sources.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_planning_reference_sources.py)。
- 主动发送要求可验证的平台账户绑定，拒绝存储 subject 不一致和重复精确绑定；群聊身份判断对歧义别名、临时 observed name、非定向唤醒和一般“没兴趣”表述更谨慎。来源：[`dac4b2f7`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/dac4b2f7c139842acc91aab343ede93c3fdf2026)、[`tests/test_active_identity_authority.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_active_identity_authority.py)、[`tests/test_group_identity_attribution.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4/tests/test_group_identity_attribution.py)。

## `v6.4.4a` 至 `v6.4.4f` 热修复

| 版本 | 修复内容 | 实际意义 | 一手来源 |
| --- | --- | --- | --- |
| `6.4.4a` | 将日历、QZone 合同及扩展桥接实现整理到 `companion/` 子包，旧顶层路径保留门面；修正发布包收集规则 | 主要是模块边界和旧导入兼容，不是面向群聊的新功能 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4a/CHANGELOG.md)、[`9cb4f6b3`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/9cb4f6b343f7264d4264173f0cd67224aa53f3f3) |
| `6.4.4b` | 正式 ImageTask v1 优先；仅对确认属于 `astrbot_plugin_image_companion` 的旧 API 做受控回退，并标为 `legacy_api_compat` | 旧 Image 插件可继续普通生图和 API 测试，但不会伪装成新版，也没有引用图租约等新能力 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/CHANGELOG.md)、[`93282c21`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/93282c218bbfce6feae5dfbcea46331df7221169)、[桥接源码](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/companion/integrations/image_companion_bridge.py) |
| `6.4.4c` | 正式契约存在 `test_endpoint()` 时真正执行在线图片 API 测试；兼容 Image 0.3.4 的新任务元数据和旧执行器参数 | 修正诊断误报和旧执行器参数不兼容 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4c/CHANGELOG.md)、[`a0f6bd2d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a0f6bd2d236f418035734d4359a35035a0df6289) |
| `6.4.4d` | 配合 Image 0.3.5，缺身份参考图时排障自拍可按人物提示词软降级；修复排障按钮卡在“处理中” | 只影响自拍排障体验，不改变普通关系逻辑 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4d/CHANGELOG.md)、[`a91b4c5d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a91b4c5d7212652903cf5f534bfd149d975909d9) |
| `6.4.4e` | 恢复资料柜解锁、会话恢复、图片、删除、评分、标签、重读批注、阅读进度路由，继续要求夹层访问令牌 | 修复密码正确却提示路由不存在，以及一批资料柜操作不可用 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4e/CHANGELOG.md)、[`7a85085f`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/7a85085ffa2d04842fe753c8dbb63ea27137c4b8)、[`test_page_api_route_bindings.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4e/tests/test_page_api_route_bindings.py) |
| `6.4.4f` | 两套面板从禁用占位地址接回正式接口；恢复通用 `archive_item`、图片 URL 和 `archive-` ID 处理；增加前端 API 字面量与后端路由一致性检查 | 完成资料归档图片、重读批注、合并去重和删除链路 | [CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/CHANGELOG.md)、[`2ad6f302`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/2ad6f3029669850099324ff8f5202e8ef4b6c08a)、[`test_page_api_route_bindings.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/tests/test_page_api_route_bindings.py) |

还有两项不应被“Image 兼容补丁”标题掩盖的源码行为变化：

- `6.4.4b` 新增 `primary_store_ownership`。主人格变化时不会自动迁移旧主存储，而是创建本地快照、标记 `pending_review` 并提示人工确认归属。来源：[`core_store.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/core_store.py)、[`93282c21`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/93282c218bbfce6feae5dfbcea46331df7221169)。
- `6.4.4b` 把多处缺省的 `enable_creative_writing` 从开启改为关闭，包括启动配置、创作推进和主动分享清理。已显式保存该配置的安装不依赖缺省值；依赖旧缺省值的安装升级后可能看到创作功能静默关闭，应单独验收。来源：[`plugin_bootstrap.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/plugin_bootstrap.py)、[`creative.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/creative.py)、[`proactive_engine.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4b/proactive_engine.py)。

`6.4.4d` CHANGELOG 所说的“缺身份参考图时自拍排障软降级”是与外部 Image 0.3.5 的联动说明；该标签在本仓库实际修改的是面板按钮重绘后的 busy 状态释放，没有修改 Image bridge。来源：[`a91b4c5d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a91b4c5d7212652903cf5f534bfd149d975909d9)、[`test_companion_extension_workspace_ui.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4d/tests/test_companion_extension_workspace_ui.py)。

## 从当前 `6.4.2a` 升级时还会带入什么

当前分支与官方 `v6.4.4f` 的 merge-base 是 `e82c2090`，即 `v6.4.2a`。因此实际升级不只是 `v6.4.4` 正式版加 a-f，还会完整带入中间的 `v6.4.3` 和相关重构。

- `6.4.3` 官方说明包括模块中文来源标签、动态 AstrBot logger 兼容、SQLite WAL 只读预检对活动 sidecar 的修复及日志代理测试。来源：[v6.4.3 CHANGELOG](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.3/CHANGELOG.md)、[`daef624d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/daef624dce65826642dc2eefd1dae6912f5d7573)。
- 标签间源码还包含核心生命周期和扩展边界重构、LLM 工具/反应媒体块整理、自主分段与历史记录增强。来源：[`6278a055`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/6278a055377948d9bb210fe1d2d8a96f615a5761)、[`03dede37`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/03dede3743e632ac4f9942886c2a7d01c047f610)、[`4391daf5`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/4391daf56839a7abbf07fad6d05850edf281990b)。
- 本地对 `v6.4.2a..v6.4.4f` 统计为 38 个拓扑提交、277 个文件变化；忽略行尾差异后约 34,152 行新增、9,985 行删除。`v6.4.3..v6.4.4` 原始统计为 47 个文件、2,940 行新增、157 行删除；忽略行尾差异后是 46 个文件、2,891 行新增、108 行删除。可通过官方比较页复核：[`v6.4.2a...v6.4.4f`](https://github.com/menglimi/astrbot_plugin_private_companion/compare/v6.4.2a...v6.4.4f)。

## 与 `custom-maintenance` 自维护功能的关系

### 1. `陪伴群 好感度`：官方没有，必须保留

- 官方 `v6.4.4f` 的 `command_handlers.py`、`metadata.yaml` 和 README 均没有 `陪伴群 好感度`；官方 README 只有通用好感度机制说明。来源：[官方 `command_handlers.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/command_handlers.py)、[官方 README](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/README.md)。
- 当前自维护分支实现了群友只查本人、仅显示关系称谓、不泄露数值。来源：[当前 `command_handlers.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/command_handlers.py)、[当前 `test_group_companion_command_status.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/tests/test_group_companion_command_status.py)。
- `command_handlers.py`、README、`metadata.yaml` 都会发生内容冲突；若直接接受官方侧，命令和自维护更新源会丢失。

### 2. 关系保存同步：官方最新版仍没有我们的持久化确认闭环

- 官方 `v6.4.4f` 页面更新关系时先调用 `_req041_emit_relationship_snapshot()`，之后才调用 `_save_data_sync()`；页面返回前没有等待目标 revision 真正 applied 的确认方法。来源：[官方 `page_api_users_groups.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/page_api_users_groups.py)、[官方 `main.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/main.py)。
- 当前分支先保存并冲刷旧关系数据、确认无 dirty 状态，再 enqueue 快照；释放锁后等待该 revision applied，并处理 replay task 被清空、完成或取消的竞态。来源：[当前 `page_api_users_groups.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/page_api_users_groups.py)、[当前 `main.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/main.py)、[当前 `test_req028_user_update_contract.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/tests/test_req028_user_update_contract.py)。
- `main.py`、`page_api_users_groups.py` 及两组 REQ-041 测试都有实际冲突。这是部署阻断项：如果丢失自维护逻辑，面板显示保存成功与群内读取的关系账户可能再次短暂或永久不一致。

### 3. 群观察与私聊目录：官方页端仍缺少我们的足迹复核

- 官方 `v6.4.4f` 页面 `_user_summary()` 只要看到 `profile_origin == group_observation`、`observation_only` 或特定 legacy marker 就归入群目录，没有再用真实私聊足迹推翻旧 marker。来源：[官方 `page_api.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/page_api.py)。
- 当前分支会调用 `_private_user_has_private_footprint()`，并过滤伪造/合成路由后重新判断，避免已经真实私聊的群观察成员仍被留在错误目录。来源：[当前 `page_api.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/page_api.py)、[当前 `core_store.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/core_store.py)。
- `page_api.py` 有实际冲突，应保留自维护页端筛选，再吸收 `6.4.4e/f` 的资料柜路由变化。

### 4. 图片投递：Image 桥接更新有价值，但不能覆盖我们的回执状态机

- 官方 a-d 主要改善 Image 扩展发现、旧接口和在线诊断；这是“怎么连接生图插件”的能力。来源：[官方 Image 桥接](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/companion/integrations/image_companion_bridge.py)、[`93282c21`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/93282c218bbfce6feae5dfbcea46331df7221169)、[`a0f6bd2d`](https://github.com/menglimi/astrbot_plugin_private_companion/commit/a0f6bd2d236f418035734d4359a35035a0df6289)。
- 官方 `private_image.py` 的发送结果没有当前分支使用的 `caption_sent`、`image_uncertain`、`caption_uncertain` 细分；当前分支依靠这些字段避免 caption 回执超时时重复正文，并准确处理 `separate_before`、`separate_after` 和私聊 fallback。来源：[官方 `private_image.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/private_image.py)、[当前 `private_image.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/private_image.py)、[当前 `test_photo_tool_delivery_contract.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/tests/test_photo_tool_delivery_contract.py)。
- `private_image.py` 和 `llm_tool_actions.py` 都有实际冲突。正确合并方向是吸收新 Image 桥接，但保留自维护投递结果合同。

### 5. 回复去重：官方版本会回退我们刚修好的两个边界

- 官方 `v6.4.4f` 的 `_outbound_duplicate_sources_match()` 允许仅因 `message_id` 相同而匹配，即使 sender 不同；模糊匹配按缓存迭代顺序取第一个命中。来源：[官方 `event_dispatch.py`](https://github.com/menglimi/astrbot_plugin_private_companion/blob/v6.4.4f/event_dispatch.py)。
- 当前分支把发送者纳入精确签名，不让不同发送者复用同一 `message_id` 时互相拦截；模糊匹配扫描全部候选并按最大 `ts` 选最新。来源：[当前 `event_dispatch.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/event_dispatch.py)、[当前 `test_outbound_duplicate_guard.py`](https://github.com/varrge/astrbot_plugin_private_companion/blob/2fbcb97423b5b6f684efcc5cbf6a80e476d30fad/tests/test_outbound_duplicate_guard.py)。
- `event_dispatch.py` 有实际冲突；必须保留自维护去重边界，同时吸收官方结果归属标记和群身份加固。

## 合并规模与冲突证据

核对时本地状态：

- 分支：`custom-maintenance`
- HEAD：`2fbcb97423b5b6f684efcc5cbf6a80e476d30fad`
- 官方目标：`v6.4.4f` / `2ad6f3029669850099324ff8f5202e8ef4b6c08a`
- merge-base：`e82c20908da50a0c6b524a43760590f95f752552`（`v6.4.2a`）
- 自维护侧修改 40 个文件，官方侧修改 277 个文件，重叠 28 个文件。

执行只读三方合并树模拟：

```bash
git merge-tree --write-tree --messages HEAD v6.4.4f
```

报告 20 个内容冲突：

```text
README.md
_conf_schema.json
command_handlers.py
event_dispatch.py
llm_tool_actions.py
main.py
memory_companion_adapter.py
metadata.yaml
page_api.py
page_api_users_groups.py
plugin_bootstrap.py
plugin_identity.py
private_image.py
proactive_engine.py
tests/test_companion_extension_workspace_ui.py
tests/test_group_atmosphere.py
tests/test_req028_user_update_contract.py
tests/test_req041_migration_startup.py
tests/test_smart_imagechat_integration.py
worldbook.py
```

`relationship_account_store.py`、`segmented_message.py` 和若干自维护测试也被双方修改，但 Git 当前可自动合并；“可自动合并”不等于语义无风险，仍应复审。

## 实用升级建议

建议：**可以合并，但只以 `v6.4.4f` 为目标，风险等级高，单独升级和验证，不直接动生产分支。**

1. 从当前生产提交建立 `merge-upstream-v6.4.4f`，合并官方标签，不用官方文件覆盖自维护文件。
2. 先解决架构类冲突：`companion/` 子包、旧路径门面、插件身份、扩展桥接和打包规则。
3. 再逐项恢复自维护合同：`陪伴群 好感度`、关系持久化后 enqueue/确认、群观察私聊足迹、图片四态回执、sender 隔离与最新 fuzzy 去重、自维护更新源。
4. 官方新增测试至少覆盖：`test_llm_streaming.py`、`test_segmented_result_ownership.py`、`test_active_identity_authority.py`、`test_group_identity_attribution.py`、`test_image_companion_bridge.py`、`test_page_api_route_bindings.py`、`test_bookshelf_access.py`。
5. 自维护回归至少覆盖：`test_group_companion_command_status.py`、`test_req028_user_update_contract.py`、全部 `test_req041_*`、`test_outbound_duplicate_guard.py`、`test_photo_tool_delivery_contract.py`、`test_segmented_component_planner.py` 及群观察目录测试。
6. 在真实 AstrBot 4.27.4 环境跑打包测试和相关完整回归；部署前做数据目录清单与源码备份，部署后实际验证 `陪伴群 好感度`、面板保存关系、图片 caption 超时路径、群成员目录和资料柜解锁/归档。

优先级上，如果当前没有 LLM 长输出截断、扩展热重载误报、Image 旧接口或资料柜需求，可以继续稳定运行 `6.4.2a`，等 `6.4.4f` 合并分支完成回归后再切换；没有必要为了版本号立即冒险上线。

## 复核命令

```bash
git rev-parse v6.4.4^{} v6.4.4a^{} v6.4.4b^{} v6.4.4c^{} v6.4.4d^{} v6.4.4e^{} v6.4.4f^{}
git log --reverse --format='%H %s' v6.4.2a..v6.4.4f
git diff --name-status v6.4.3..v6.4.4
git diff --name-status v6.4.4..v6.4.4a
git diff --name-status v6.4.4a..v6.4.4b
git diff --name-status v6.4.4b..v6.4.4c
git diff --name-status v6.4.4c..v6.4.4d
git diff --name-status v6.4.4d..v6.4.4e
git diff --name-status v6.4.4e..v6.4.4f
git diff --shortstat --ignore-cr-at-eol v6.4.2a..v6.4.4f
git grep -n '陪伴群.*好感度' v6.4.4f
git merge-base HEAD v6.4.4f
git merge-tree --write-tree --messages HEAD v6.4.4f
```
