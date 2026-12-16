<h1 align="center">秒哒开放能力</h1>

<p align="center">秒哒（Miaoda）的开放能力集合：Skill、连接器、专家，以及各自随包的命令行。</p>

<p align="center">
  <img src="./asserts/miaoda-logo.png" alt="秒哒" width="96">
</p>

<p align="center">
  <a href="https://www.miaoda.cn">miaoda.cn</a>
  ·
  <a href="./LICENSE">Apache-2.0</a>
  ·
  <a href="https://www.npmjs.com/package/miaoda-cli">miaoda-cli</a>
</p>

<details>
<summary><strong>目录</strong></summary>

- [这个仓库是什么](#这个仓库是什么)
- [仓库里有什么](#仓库里有什么)
- [先分清三套 CLI](#先分清三套-cli)
- [安装与登录](#安装与登录)
- [命令对照](#命令对照)
- [一条最短路径](#一条最短路径)
- [目录约定](#目录约定)
- [打包](#打包)
- [许可证](#许可证)

</details>

## 这个仓库是什么

秒哒是对话式应用搭建平台。用户用自然语言描述产品，平台生成可继续修改、可发布的网站、Web 应用、小程序、原生 App，或在对话里直接完成报告、PPT 和数据分析。

本仓库收集这些能力已经打包的接入方式，供 WorkBuddy 和 Qoder 使用。它同时包含命令行，但命令行是各能力包里的调用入口，仓库本身不是一个独立发行的 CLI 产品。

官网：[https://www.miaoda.cn](https://www.miaoda.cn)

## 仓库里有什么

| 路径 | 版本 | 给谁用 | 怎么调用秒哒 |
| --- | --- | --- | --- |
| [`product/connector/miaoda-connector-workboddy`](product/connector/miaoda-connector-workboddy/skills/SKILL.md) | 连接器 `1.1.1`，要求 `miaoda` ≥ `1.0.4` | WorkBuddy 连接器 | 全局命令 `miaoda` |
| [`product/expert/miaoda-expert-workboddy`](product/expert/miaoda-expert-workboddy/README.md) | `1.0.3` | WorkBuddy 专家市场 | 依赖已安装的连接器 `miaoda`，自身不带脚本 |
| [`product/skill/miaoda-app-builder-workboddy`](product/skill/miaoda-app-builder-workboddy/README.md) | `1.3.20` | WorkBuddy Skill | `scripts/miaoda_api.py`（Python 标准库） |
| [`product/skill/miaoda-app-builder-qoder`](product/skill/miaoda-app-builder-qoder/README.md) | `1.1.5` | Qoder 插件源码 | `scripts/miaoda_api.py`（Python 3.10+，锁定依赖） |
| [`skills/`](skills/README.md) | — | 预留 | 当前没有独立技能包 |
| [`product/README.md`](product/README.md) | — | 目录索引 | 指向上面四个包 |

版本取自各包自己的元数据：`connector-meta.json`、`cli.json`、`.codebuddy-plugin/plugin.json`、`_meta.json`、`.qoder-plugin/plugin.json`。

各包能做的事以该包文档为准，范围都落在秒哒平台已经提供的这些动作上：列出和查看应用、对话创建与修改、确认生成、查看轨迹、发布、以及按该 CLI 自己的方式下载源码或产物。连接器额外提供版本、回收站、秒点、本地预览和本地编译。Qoder 的 `publish` 可以在用户明确要求后打开微信小程序渠道。

## 先分清三套 CLI

三套入口都在操作秒哒，命令名大量重合，登录方式和个别子命令并不相同。调用前先确认当前目录属于哪一个包。

| | `miaoda` | WorkBuddy `miaoda_api.py` | Qoder `miaoda_api.py` |
| --- | --- | --- | --- |
| 安装物 | npm 包 [`miaoda-cli`](https://www.npmjs.com/package/miaoda-cli) | 技能目录里的脚本 | 插件源码里的脚本 |
| 运行时 | Node.js ≥ 18 | Python 3 标准库，无第三方依赖 | Python 3.10+，首次运行按 `requirements.txt` 装锁定依赖 |
| 登录 | 设备授权：`miaoda login`，浏览器完成后 `miaoda status` | API key：`login` / `login --stdin` | API key：环境变量或 `--api-key`，没有 `login` 子命令 |
| 凭证放在哪 | `~/.miaoda/token`（已发布的 `miaoda-cli`） | `~/.workbuddy/miaoda-app-builder/credentials.json`（Windows 为 `%USERPROFILE%\.workbuddy\miaoda-app-builder\credentials.json`） | 启动 Qoder 的环境里的 `MIAODA_API_KEY` |
| 源码怎么到本地 | `projects pull`（会扣秒点，并解压） | `download-source` | `download-source`，文件只进 `./miaoda-downloads/` |
| 取消进行中的任务 | 没有取消命令 | `cancel-chat` | 没有 `cancel-chat` |

安装 `miaoda` 时使用包名 `miaoda-cli`。不要安装 `@lark-apaas/miaoda-cli`，那是另一个产品的命令行，可执行文件名碰巧也叫 `miaoda`。

`miaoda chat` 和 `miaoda generate-app` 在已发布的 `miaoda-cli`（核对过 `1.0.4` 与 `1.0.5`）里把 `--query-mode` 默认成 `deep_mode`，并且不限制取值。本仓库两套 Python CLI 只接受 `standard`、`pro`、`ultra`，默认 `standard`；脚本注释写明平台已经不再接受 `deep_mode`。走 `miaoda` 时显式加上 `--query-mode standard`（复杂任务用 `pro` 或 `ultra`）。

同一条命令的默认分页也不要互相照搬：`miaoda list-apps --size` 默认 `20`，两套 Python CLI 默认 `12`。

## 安装与登录

### WorkBuddy 连接器：`miaoda`

连接器的安装、登录和最低版本写在 [`cli.json`](product/connector/miaoda-connector-workboddy/cli.json)。

```bash
npm i -g miaoda-cli
# 连接器登记的国内源
npm i -g miaoda-cli --registry=https://registry.npmmirror.com

miaoda --version    # 需要 >= 1.0.4
miaoda status
miaoda login        # 未登录时。打印授权地址后立即返回
miaoda status       # 浏览器授权完成后再执行一次，成功时输出 Logged in
```

`miaoda login --no-browser` 只打印授权地址。`miaoda logout` 删除本地登录凭证。查询或生成失败时重新登录，不要靠 `logout` 来“修复”。

已发布的 `miaoda` 二进制还接受 `miaoda login --api-key` 和环境变量 `MIAODA_TOKEN`。本仓库的连接器和专家不向用户索要 API key，登录入口以 `cli.json` 的 `miaoda login` 为准。专家路由见 [`agents/miaoda-app-builder.md`](product/expert/miaoda-expert-workboddy/agents/miaoda-app-builder.md)，命令细节见连接器技能：

- [认证](product/connector/miaoda-connector-workboddy/skills/references/miaoda-auth.md)
- [应用、版本、回收站、秒点](product/connector/miaoda-connector-workboddy/skills/references/miaoda-apps.md)
- [创建与修改](product/connector/miaoda-connector-workboddy/skills/references/miaoda-generate.md)
- [发布](product/connector/miaoda-connector-workboddy/skills/references/miaoda-publish.md)
- [源码与本地预览](product/connector/miaoda-connector-workboddy/skills/references/miaoda-source.md)

### WorkBuddy Skill：标准库脚本

脚本路径相对技能目录解析，不依赖当前工作目录。API key 在秒哒「秒哒 Skill」页的「连接 WorkBuddy」区域复制。助手用 `login --stdin` 保存一次，不在回复里复述 key。

```bash
SKILL_DIR="product/skill/miaoda-app-builder-workboddy"
MIAODA_API="$SKILL_DIR/scripts/miaoda_api.py"
python3 "$MIAODA_API" --help
python3 "$MIAODA_API" login --stdin <<'MIAODA_KEY'
<user-provided-api-key>
MIAODA_KEY
```

凭证优先级：`--api-key` > `MIAODA_API_KEY` > `login` 保存的文件。脚本不读 `.env`。说明见该目录的 [README](product/skill/miaoda-app-builder-workboddy/README.md) 和 [SKILL.md](product/skill/miaoda-app-builder-workboddy/SKILL.md)。

### Qoder：锁定依赖的脚本

在插件技能根目录执行 `python3 scripts/miaoda_api.py`。Key 配置在启动 Qoder 的环境里，变量名是 `MIAODA_API_KEY`。获取步骤、网络边界和打包方式见 [Qoder README](product/skill/miaoda-app-builder-qoder/README.md) 与 [SKILL.md](product/skill/miaoda-app-builder-qoder/SKILL.md)。

```bash
cd product/skill/miaoda-app-builder-qoder
python3 scripts/miaoda_api.py list-apps --brief
```

## 命令对照

下表只标明“有没有这条命令”。参数、输出和状态机以对应包的文档和 `--help` 为准。

| 命令 | `miaoda` | WorkBuddy 脚本 | Qoder 脚本 |
| --- | --- | --- | --- |
| `login` / `status` / `logout` | 设备授权 | API key 的 `login` / `logout` | 无 |
| `list-apps` | 有 | 有 | 有 |
| `projects list` / `delete` / `restore` / `versions` / `rollback` / `pull` | 有 | 无 | 无 |
| `points` | 有 | 无 | 无 |
| `preview` / `build` | 有，先 `projects pull` | 无 | 无 |
| `app-detail` | 有 | 有 | 有 |
| `get-context-id` | 有 | 有 | 有 |
| `conversation-history` | 有 | 有 | 有 |
| `chat` | 有 | 有，另支持 `--node-json` | 有，另支持 `--node-json`、`--input-field-type`、`--max-wait` |
| `generate-app` | 有，`--watch` 等待生成结束 | 有，`--watch` | 有，`--watch`、`--max-wait` |
| `cancel-chat` | 无 | 有 | 无 |
| `trajectory` | 有 | 有，另支持 `--sse` | 有，另支持 `--sse`、`--max-wait` |
| `fetch-trajectory` | 有 | 有 | 有 |
| `publish` / `publish-status` | 有，`--env` 默认 `PRODUCE` | 有 | 有；微信小程序渠道要加 `--enable-weapp-mini-program` |
| `download-source` | 无，用 `projects pull` | 有 | 有，落在 `./miaoda-downloads/` |
| `list-task-files` / `download-task-file` | 无 | 有 | 有 |

共用的约束：

- 修改已有应用时，`--app-id` 和 `--context-id` 成对出现。只传 `--app-id` 会被平台当成新建。
- `generate-app` 只在轨迹里出现 `generateApp` 动作后调用，一次创建只调用一次。之后的修改继续 `chat`。
- 发布会改变线上状态。生成完成本身不是发布。
- 对外地址只用命令返回的 `publishUrl` / `previewUrl`，不要按 `appId` 拼接。
- `chat`、`generate-app --watch`、`trajectory`、`publish --wait` 要读到进程退出。不要用 `head`、`tail` 把输出提前截断。

## 一条最短路径

新应用在三套入口上都是同一条业务顺序。下面用连接器命令演示；换成 Python 脚本时，把 `miaoda` 换成该包的 `python3 …/miaoda_api.py`，并改用那个包的登录方式。

```bash
miaoda status
miaoda list-apps --brief
miaoda chat --text '创建一个待办事项管理应用' --query-mode standard
# 从输出保存 appId、conversationId
# 轨迹里出现 generateApp 之后：
miaoda generate-app --app-id <appId> --context-id <conversationId> --watch --query-mode standard
# 用户明确要求上线之后：
miaoda publish --app-id <appId> --wait
```

报告、PPT、分析文档在 `chat` 返回 `needGenerateApp: false` 时结束，不调用 `generate-app`，也不调用 `publish`。

## 目录约定

WorkBuddy 的三个目录名写成了 `workboddy`（少了一个 `i`）。这是已经对外使用的路径，本仓库保持不动：

- `product/connector/miaoda-connector-workboddy`
- `product/expert/miaoda-expert-workboddy`
- `product/skill/miaoda-app-builder-workboddy`

`.gitignore` 忽略 `.DS_Store`、`__pycache__`、`*.pyc`、虚拟环境和 `*.zip`。发布用的 zip 因此不会被普通 `git add` 收进去；确需提交时使用 `git add -f path/to/release.zip`。

## 打包

四个能力目录各自有 `build.sh`。在该目录执行 `sh build.sh`；也可以把尚不存在的 zip 路径作为第一个参数。默认产物被 `.gitignore` 忽略。

| 目录 | 默认 zip | 包里有什么 |
| --- | --- | --- |
| [`product/connector/miaoda-connector-workboddy`](product/connector/miaoda-connector-workboddy/README.md) | `product/connector/miaoda-connector.zip` | `cli.json`、`connector-meta.json`、`icon.svg`、`skills/` |
| [`product/expert/miaoda-expert-workboddy`](product/expert/miaoda-expert-workboddy/README.md) | `product/expert/miaoda-expert.zip` | `.codebuddy-plugin/`、`agents/`、`avatars/`，根目录就是插件根 |
| [`product/skill/miaoda-app-builder-workboddy`](product/skill/miaoda-app-builder-workboddy/README.md) | `product/skill/miaoda-app-builder.zip` | 顶层目录名 `miaoda-app-builder`。不含 `tests/`、该目录的 README、`build.sh`、`__pycache__/`、`*.pyc`、`.DS_Store` |
| [`product/skill/miaoda-app-builder-qoder`](product/skill/miaoda-app-builder-qoder/README.md) | `product/skill/miaoda-qoder.zip` | 只含 `scripts/package_plugin.py` 白名单里的六个路径 |

根目录 `ci.yml` 调用的是仓库根上的 `build.sh` 和 `publish.sh`。那两个文件不在本仓库，也不是上面这四个脚本。

## 许可证

[Apache License 2.0](LICENSE)。
