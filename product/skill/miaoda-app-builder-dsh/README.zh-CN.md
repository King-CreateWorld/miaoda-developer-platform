# 百度秒哒 × DeepSeek Harness

在 DeepSeek Harness（DSH）里用自然语言创建和修改秒哒应用，预览后再决定是否上线。此插件由第三方维护，非 DeepSeek 官方插件。

## 安装

1. 在运行 DSH 的电脑上准备 Git 和 Python 3.9 或更高版本。脚本只用 Python 标准库。
2. 打开「插件 → 添加插件」，粘贴下面的安装地址，点击「安装 → 立即启用」。

```text
github:seiriosPlus/miaoda_for_deepseek_harness
```

也可在「添加插件」里使用本地构建的 `.tgz` 绝对路径。安装后在智能体会话中输入以下指令，检查能否加载技能和列出命令。此操作无需密钥，不访问秒哒。

```text
/miaoda-app-builder 只运行随包脚本的 --help，检查安装
```

## 连接秒哒

从[秒哒](https://www.miaoda.cn)个人菜单的「秒哒 Skill」获取 API Key。首次输入 `/miaoda-app-builder 列出我的秒哒应用`，如果没有配置凭据，按回复中的实际路径在本机终端运行登录命令，在隐藏输入提示下粘贴密钥。不要把密钥发到对话里。

macOS 桌面端默认路径示例：

```sh
python3 "$HOME/.dsh/profiles/desktop/node_modules/dsh-plugin-miaoda/scripts/miaoda_api.py" login
```

Web 版将路径中的 `desktop` 改成 `web`。自定义配置、远程执行环境或 Windows 以实际技能目录为准。登录只保存密钥，重新查询应用列表才能验证授权。

密钥以明文保存在 `~/.miaoda/deepseek-harness/credentials.json`，Unix 下文件权限为 0600。脚本可读取 `MIAODA_API_KEY`，但 DSH 启动的子进程可能过滤该变量。卸载前可将命令中的 `login` 改为 `logout` 删除本地凭据。停用插件不会删除凭据或云端应用。

## 对话示例

- `/miaoda-app-builder 创建一个用户反馈中心，包含反馈表单和运营看板，先给预览，暂不发布。`
- `给刚才的看板增加按优先级筛选的功能。`
- `把刚才确认过的版本发布上线，返回公开地址。`

需求和操作参数会发送给秒哒，生成和下载等操作可能消耗秒点。项目预览可能需要登录，公开访问以发布结果为准。旧版用户仍可把整个分发仓库作为独立 Skill 使用。已安装同名技能时只保留一个入口，避免工作区旧版覆盖插件。

## 开发与同步

在[开放平台的 DSH 目录](https://github.com/baidubce/miaoda-developer-platform/tree/main/product/skill/miaoda-app-builder-dsh)维护源文件。构建时从同一仓库读取共享 Python 客户端、生命周期说明和图标，独立分发仓库只接收构建结果。安装时使用分发仓库或构建包，源码子目录缺少这些共享文件。

在源码目录执行以下命令。构建依赖 Python 3.9+、Node.js 和 npm，无需联网。

```sh
python3 tests/test_bundle.py
sh build.sh
python3 scripts/export.py --sync /path/to/miaoda_for_deepseek_harness
python3 scripts/export.py --check /path/to/miaoda_for_deepseek_harness
```

`--sync` 只更新分发仓库中由脚本管理的文件，校验 origin 和未提交的改动。核对差异后另行提交。`--check` 只检查两端内容是否一致。
