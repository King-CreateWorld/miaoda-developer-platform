# FAQ

## 什么时候使用这个 skill？

当用户要在百度秒哒平台创建、修改、生成或发布网站、Web 应用、SaaS、内部工具、小游戏、微信小程序、原生移动应用或内容类产物时使用。与秒哒无关的一般编程任务不使用本 skill。

## 新应用应该从哪个命令开始？

从 `chat` 开始。首次请求用于创建应用并进入需求澄清阶段。保存命令返回的 `appId` 和 `conversationId`，后续请求继续使用这组上下文。完整状态转移见 [references/lifecycle.md](references/lifecycle.md)。

## 已有应用如何修改？

对已经生成的应用继续使用 `chat`，同时提供 `--app-id` 和 `--context-id`。不要再次调用 `generate-app`。如果缺少上下文，先使用 `app-detail` 或 `get-context-id` 恢复。

## 什么时候可以调用 `generate-app`？

只有当前轨迹事件中出现 `event.name` 为 `generateApp` 的生成动作时才可以调用。普通文本中的“生成应用”不能替代平台返回的生成动作。一次初始创建流程只调用一次。

## 为什么生成完成后不会自动发布？

生成和发布是两个独立动作。发布会改变应用的线上状态，只有用户明确提出发布、上线或部署请求时才能调用 `publish`。只有平台返回本次实际成功证据后，才能报告应用已生成或修改完成；终态退出、应用/会话标识和预览地址都不等于成功或发布。成功后默认在平台交付并等待用户决定，不因预览需要登录而自动发布或转为下载。

## 内容类请求为什么不需要生成应用？

报告、PPT、竞品分析和数据分析等内容类产物可以在 `chat` 阶段完成。最终结果通常是 `needGenerateApp: false`，此时不要调用 `generate-app` 或 `publish`。

## `appId`、`conversationId` 和 `context-id` 是什么关系？

`appId` 标识应用，`conversationId` 标识应用当前对话上下文，CLI 用 `--context-id` 传入这个对话上下文。继续修改已有应用时，两者必须同时提供。字段和输出位置见 [references/contracts.md](references/contracts.md)。

## `chat` 卡住时应该怎么做？

先让命令完整运行到退出。不要用 `head`、`tail` 或提前关闭输出的管道。如果希望轨迹保持实时可见并同时留档，可用 `tee` 保留完整副本，示例见 [长任务和输出解析](references/troubleshooting.md#长任务和输出解析)。若确实需要停止平台任务，另起进程调用 `cancel-chat`，本地终止 CLI 进程本身不会取消平台任务。

## 发布返回后为什么还要轮询？

`publish` 可能只返回 `releaseId` 或处理中状态。使用 `publish-status` 或 `publish --wait` 查询，直到状态为 `SUCCESS` 或明确的 `FAILED`。`PROCESSING`、`RUNNING` 和 `UNDER_RELEASE` 都应继续等待。

## 发布成功但没有看到 URL，可以再次发布吗？

不能再次发布。先使用本次已有的 `releaseId` 查询 `publish-status`，并检查 `app-detail` 和已保存的发布结果。已确认本次 `SUCCESS` 但仍无公开 URL 时，说明“发布成功，但未取得公开 URL”；不重复发布，不用开发预览替代。历史公开入口与本次发布状态分开报告，不能把历史入口当成本次成功证据。详细规则见 [发布输出契约](references/contracts.md#publish-输出)。

## 发布失败后什么时候可以重试？

只有命令本身失败，或最终状态明确为 `FAILED` 时才考虑重试。先记录失败原因和已有 `releaseId`，确认不是处理中状态，再发起新的发布尝试。

## 为什么不能根据 `appId` 拼接访问 URL？

所有入口必须是 CLI 或平台实际返回值，不能根据 `appId` 拼接项目开发预览或发布 URL，也不能从沙盒推导。三类入口摘要：项目开发预览可明确标注“需开发者登录”后交付；登录开发沙盒不交付、不放公开卡片；发布态公开入口用于公开交付。未取得真实项目入口就说明未取得，不能因登录改为下载或自动发布。详细分类唯一见 [地址类型和访问权限](references/contracts.md#地址类型和访问权限)。

## `mcp-app` 卡片都可以原样传递吗？

仅符合 [公开卡片契约](references/contracts.md#mcp-app-公开卡片) 的 marker 才原样传递。`url` 必须为真实发布态公开入口，`editUrl` 可选真实项目开发预览并标注需开发者登录，没实际值就省略，不能拼接。含沙盒的历史卡片不复用，不改写不合规 marker。

## `app-detail` 有 marker 时如何读取上下文？

完整读取 stdout 并等待命令退出，再用 Python `JSONDecoder.raw_decode` 读取首个 JSON 对象；也可以直接把 stdout 管道给 Python 解析，无需落盘。不要把含 marker 的整段输出直接交给 `jq`，也不在运行中用 `head`、`tail` 或 `grep` 截断。示例见 [app-detail 输出契约](references/contracts.md#app-detail-输出)，无需新增 CLI 模式。

## 原生 App 和移动端网页怎么区分？

如果用户要原生应用，首轮请求中要明确写出“原生 App”以及目标平台，例如 iOS、Android 或双端。只说“手机上能用”或“移动端”通常表示响应式 Web 页面，需要先确认交付类型。可参考 [references/examples_zh.md](references/examples_zh.md)。

## 如何下载生成的源码？

网页/HTML 生成或修改默认在秒哒平台交付，不主动下载源码、HTML 任务文件或创建本地副本。“生成 HTML”不是下载授权，只有明确要求下载、导出或保存本地才进入相应下载流程；这不是报告、PPT 下载禁令。

显式下载时，完整应用源码使用 `download-source`；Agent 任务文件先使用 `list-task-files` 获取列表，再使用 `download-task-file`。只要下载链接可用 `--print-url` 交付实际 `downloadUrl`，不宣称本地保存；保存文件须有 CLI 返回且实际存在的 `localPath`。详细规则见 [网页和 HTML 交付](references/contracts.md#网页和-html-交付) 与 [下载输出](references/contracts.md#下载输出)。

## 如何获取和配置 API key？

先登录秒哒，在个人菜单中进入“秒哒 Skill”页面，从“连接 WorkBuddy”区域复制 API_KEY。

普通用户不需要打开终端：在对话中把 key 发给助手一次，助手执行 `login --stdin` 保存，后续新对话直接复用，不再要求每个对话重新配置。助手不会在回复中复述 key。也可以请用户把 key 写入临时文件，再执行 `login --stdin < /path/to/key.txt`；不愿在对话中发送 key 时，改用终端 `login` 的隐藏输入。

```bash
python3 "$MIAODA_API" login --stdin <<'MIAODA_KEY'
<user-provided-api-key>
MIAODA_KEY
```

凭据保存在 `~/.workbuddy/miaoda-app-builder/credentials.json`（Windows 为 `%USERPROFILE%\.workbuddy\miaoda-app-builder\credentials.json`），目录权限 0700、文件权限 0600。临时调用仍可使用 `MIAODA_API_KEY` 或 `--api-key`；优先级为 `--api-key` > `MIAODA_API_KEY` > 本地凭据。配置图和步骤见 [SKILL.md](SKILL.md#api-key-配置)。

对话内配置会把 key 留在会话记录中，建议使用专用 key，并避免分享或导出会话内容；需要更高安全性时改用终端或临时文件方式。不要把真实 key 写入 `SKILL.md`、README、FAQ、脚本、示例、测试输出或 ZIP；助手不得在回复中复述或记录 key，对话内配置时 key 仅由用户主动发送一次。CLI 不读取 `.env` 文件。

## 为什么每个对话都要重新配置 API key？

环境变量只对当前进程及其子进程有效，新对话通常是新进程，所以旧方式会反复要求配置。WorkBuddy 不注入 Token，由 CLI 自行保存并跨重启读取；在对话中完成一次 `login --stdin`（或终端 `login`）把凭据保存到用户目录后，即可跨对话复用。如果仍被要求配置，检查 `HOME` 是否一致、`credentials.json` 是否存在且未被损坏或符号链接，必要时执行 `logout` 后重新 `login`。如果宿主为每个对话使用不同的临时 `HOME`，本地文件无法复用，此时需要宿主向 CLI 进程注入 `MIAODA_API_KEY`。

## 如何清除本地保存的 API key？

运行 `logout`：

```bash
python3 "$MIAODA_API" logout
```

它只删除 `login` 保存的凭据，不影响 `MIAODA_API_KEY` 环境变量或其他单次传入的凭证。

## 为什么从项目目录执行时找不到脚本？

CLI 路径必须从 skill 文件所在目录解析。设置 `SKILL_DIR` 和 `MIAODA_API` 后使用绝对路径调用，不能假定当前工作目录就是 skill 目录。调用说明见 [SKILL.md 快速上手](SKILL.md#快速上手)。

## `MIAODA_API_KEY` 已设置但仍然认证失败怎么办？

检查 key 是否为空、是否已过期，以及当前进程是否继承了环境变量。详细故障路径见 [references/troubleshooting.md](references/troubleshooting.md)。
