# 生命周期和状态转移

本文件是秒哒应用工作流状态转移的详细参考。`SKILL.md` 和 `FAQ.md` 只保留摘要和入口。

## 核心不变量

- CLI 本身无状态，平台通过 `appId`、`conversationId` 和轨迹保存工作流状态。
- 继续操作同一应用时，必须等待前一条命令退出，并使用最新的会话上下文。
- `appId` 和 `conversationId` 在继续对话时必须成对使用，CLI 参数名是 `--app-id` 和 `--context-id`。
- `generate-app` 只用于初次生成确认，不能用于普通内容任务，也不能用于已生成应用的普通修改。
- 只有轨迹中的结构化 `generateApp` 动作才是生成授权信号。
- `publish` 是独立的用户动作，不是生成成功后的自动后续步骤。
- `PROCESSING`、`RUNNING` 和 `UNDER_RELEASE` 表示任务仍在进行，不能因为暂时没有新输出而重复提交。
- 本地终止 CLI 不会取消平台任务。取消必须调用 `cancel-chat`。
- 终态退出、应用/会话标识或预览地址不等于生成或修改成功，也不等于发布；结论必须有本次实际成功证据。
- 网页/HTML 生成或修改默认在平台交付，不主动下载源码、HTML 任务文件或创建本地副本；只有明确下载、导出或保存本地请求才进入下载流程。这不是对报告/PPT 下载的额外禁令。
- 项目开发预览可明确标注需开发者登录，开发沙盒不向用户交付，公开入口只用平台实返值；详细 URL 和卡片契约统一见 [contracts.md](contracts.md#地址类型和访问权限)，不能拼接地址，也不因登录而自动下载或发布。

## 新建应用

```text
chat
  → PRD refinement
  → 继续 chat 澄清需求
  → 轨迹出现 event.name = generateApp
  → generate-app --watch
  → 等待退出并核实本次实际成功证据
  → 有成功证据才报告已生成，否则说明失败、取消或未确认
  → 默认平台交付，等待明确发布或下载请求
```

新应用的第一条 `chat` 应描述目标产物和关键约束。收到 `needGenerateApp: false` 时，先继续需求澄清或结束当前任务，不得直接调用 `generate-app`。

只有本次平台结果、实际产物或应用详情/当前轮次轨迹提供成功证据，才能确认初次生成完成。命令退出、终态或返回标识本身不充分；成功也不代表用户已经授权发布或下载。项目开发预览若实际返回，可标注需开发者登录后交付；未取得则说明，详细规则见 [contracts.md](contracts.md#地址类型和访问权限)。

## 需求澄清

需求仍处于 PRD 阶段时，继续使用同一个应用和会话上下文调用 `chat`。

每次命令退出后：

1. 读取完整输出。
2. 保存最新的 `conversationId`。
3. 检查本轮是否出现 `generateApp` 动作。
4. 只有出现动作时才进入生成步骤。

同一应用不能并发提交两个对话轮次。平台返回 busy 时，先确认上一条命令已经结束，再根据轨迹恢复。

## 已生成应用修改

```text
app-detail 或 get-context-id
  → 使用 appId + conversationId 调用 chat
  → 读取完整输出，核实本轮修改的实际成功证据
  → 保存新的 conversationId，如实报告本轮结果
  → 下一轮继续 chat
```

已生成应用的功能修改、样式调整和内容更新都通过 `chat` 完成。不要为了修改已生成应用再次调用 `generate-app`。

## 内容类任务

```text
chat
  → needGenerateApp: false
  → appType: TASK
  → 输出内容结果
```

研究报告、竞品分析、数据分析文档和演示文稿等任务不需要创建可部署应用。完成判断以 `chat` 的最终输出为准，不进入生成或发布流程。

## 发布应用

```text
用户明确请求发布
  → app-detail 检查 appFocus
  → publish
  → publish-status 或 publish --wait
  → SUCCESS 或明确 FAILED
```

只有用户明确说发布、上线或部署时才开始发布流程。发布前确认应用已经生成，并检查应用状态。

| `appFocus` | 处理 |
| --- | --- |
| `DESIGNING` | 可以发布 |
| `RELEASED` | 可以在确有新部署意图时发布，不得因展示问题重复发布 |
| `RELEASE_FAILED` | 确认上次明确失败后可以重试 |
| `NOT_GENERATE` | 先完成生成 |
| `WAITING` | 等待生成或检查轨迹 |
| `UNDER_CREATING` | 等待生成结束 |
| `CREATE_FAILED` | 先处理生成失败 |
| `UNDER_RELEASE` | 查询发布状态，不重复提交 |

发布状态处理如下。

| 状态 | 处理 |
| --- | --- |
| `SUCCESS` | 本次发布成功；使用平台真实返回的公开 URL，无 URL 时先查已有结果 |
| `FAILED` | 记录原因，确认后才重试 |
| `PROCESSING` | 继续查询 |
| `RUNNING` | 继续查询 |
| `UNDER_RELEASE` | 继续查询 |

本次发布成功后不能因为没有看到前端事件、界面 URL 或下游展示而再次执行 `publish`。先用本次已有的 `releaseId` 查询状态，并检查 `app-detail` 和已保存的结果；仍缺公开 URL 就明确说明，不重发、不用预览替代。历史公开入口与本次发布进度分开，历史入口不证明本次成功。URL 与卡片规则统一见 [contracts.md](contracts.md#地址类型和访问权限)。

## 取消任务

用户明确要求停止正在执行的 `chat` 或 `generate-app --watch` 时，调用 `cancel-chat`。取消成功后再使用 `app-detail` 或轨迹确认平台状态。

取消本地命令和取消平台任务是两个不同动作。Ctrl-C、关闭终端或停止读取 stdout 都不会自动取消平台任务。

## 完成证据

| 任务 | 完成证据 |
| --- | --- |
| 普通内容任务 | `chat` 返回最终内容，且 `needGenerateApp: false` |
| 应用创建 | 本次平台成功结果及实际产物，或应用详情/当前轮次轨迹的实际成功证据；终态和标识不充分 |
| 已有应用修改 | 本次平台结果或当前轮次轨迹的实际修改成功证据；终态、上下文更新和预览不充分 |
| 发布 | 本次 `releaseId` 的 `SUCCESS` 为成功证据；明确 `FAILED` 为失败，历史入口不是本次成功证据 |
| 取消 | 取消接口返回成功，并通过后续状态确认 |
| 下载 | 保存本地须有 CLI 返回且实际存在的 `localPath`；`--print-url` 只交付实际下载链接 |
