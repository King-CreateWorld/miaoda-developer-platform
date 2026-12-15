# 创建与修改

新建应用、需求澄清、确认生成和进度查询。发布见 [miaoda-publish](miaoda-publish.md)。

## 命令

```bash
miaoda chat --text '创建一个待办事项管理应用'            # 新建，进入需求澄清
miaoda chat --text '把按钮改成蓝色' \
  --app-id <id> --context-id <id>                      # 修改已生成的应用
miaoda chat --text '...' --no-stream                   # 只返回本次响应，不轮询
miaoda generate-app --app-id <id> --context-id <id> --watch
miaoda trajectory --app-id <id>                        # 轮询到终止
miaoda trajectory --app-id <id> --last-event-id <n>    # 从已知事件续查
miaoda fetch-trajectory --app-id <id> --last-event-id <n>
```

`chat` 与 `generate-app` 还有 `--query-mode`、`--poll-interval`（默认 2 秒）和 `--fetch-timeout`（默认 10 秒）。

已发布的 `miaoda-cli`（核对过 `1.0.4` 与 `1.0.5`）把 `--query-mode` 的默认值留在 `deep_mode`，并且不限制取值。本仓库的 Python CLI 只接受 `standard`、`pro`、`ultra`，默认 `standard`；其代码注释写明平台已不再接受 `deep_mode`。通过本连接器调用时显式传入下面之一，不要依赖 CLI 默认值：

```bash
miaoda chat --text '...' --query-mode standard
miaoda generate-app --app-id <id> --context-id <id> --watch --query-mode standard
```

复杂任务用 `pro` 或 `ultra`。轮询间隔没有明确原因时保持默认。

## 流程

1. 新应用只传 `--text`，不传 `--app-id`。响应里取得 `appId` 和 `conversationId`，后续轮次原样复用。
2. 需求澄清阶段继续用同一对标识调用 `chat`。
3. 只有 trajectory 事件里出现生成按钮时才调用 `generate-app`，首次创建只调用一次，推荐加 `--watch` 等待完成。
4. 生成完成后的修改一律走 `chat`，不再调用 `generate-app`。
5. `conversationId` 丢失时用 `get-context-id` 恢复，不重新建应用。

修改已有应用时 `--app-id` 与 `--context-id` 必须成对出现。缺少 `--context-id` 时 CLI 以 `1` 退出，因为只传 `--app-id` 会被平台当成新建。

## 生成按钮的判定

`trajectory` 与 `chat` 的流式输出每个事件占一行 JSON：

```json
{
  "result": {
    "metadata": { "eventId": 42 },
    "status": { "state": "input-required" },
    "artifact": {
      "parts": [
        {
          "data": {
            "type": "prdAgentAction",
            "is_generated": false,
            "appInfo": { "requirementType": "WEB" },
            "actions": [{ "event": { "name": "generateApp" } }]
          }
        }
      ]
    }
  }
}
```

仅当任意 `result.artifact.parts[].data.actions[]` 中存在 `event.name = "generateApp"`，且 `is_generated` 不为 `true` 时，才调用一次 `generate-app`。普通任务可能不会产生该事件。

## 进度与终止

- 事件 ID 在 `result.metadata.eventId`，作为下次 `--last-event-id`。
- 终止状态是 `result.status.state` 为 `completed`、`input-required`、`failed`，或 `result.final` 为 `true`。
- `fetch-trajectory` 只拉取一次，把 `{ "maxEventId": ..., "isTerminal": ... }` 写到 stderr。续查时用其中的 `maxEventId`。
- 超时或中断后用 `--last-event-id` 续查，不重新发送同一条 `chat`，避免重复触发。

## 不需要生成的任务

报告、PPT、分析文档等任务在 `chat` 阶段直接完成，返回 `needGenerateApp: false`。此时不调用 `generate-app`，也不调用 `publish`。

## 原生应用

首轮 `chat` 的 `--text` 里写明目标是 iOS、Android 或双端原生 App，由平台决定产物形态，不在本地拼接工程。
