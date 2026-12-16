# 秒哒应用生成器 · Qoder

本目录维护 Qoder 渠道的源码。从 `SKILL.md` 阅读技能，`scripts/` 放运行脚本。上传用的插件包由 `build.sh` 生成，不是把本目录直接压缩。

命令入口是 `python3 scripts/miaoda_api.py`。鉴权只用 `MIAODA_API_KEY` 或 `--api-key`，没有 `login` 子命令，也没有 `cancel-chat`。它和 npm 包 `miaoda-cli` 的 `miaoda` 命令是两套程序：后者由 WorkBuddy 连接器使用，登录方式是设备授权。用法以 [SKILL.md](SKILL.md) 为准。三套入口的对照见仓库根 README。

## 源码与交付结构

| 仓库文件 | Qoder 插件内的位置 |
|---|---|
| `SKILL.md`、`requirements.txt` | `skills/miaoda-app-builder/` 下 |
| `scripts/miaoda_api.py`、`scripts/miaoda_runtime.py` | `skills/miaoda-app-builder/scripts/` 下 |
| `.qoder-plugin/plugin.json`、`.qoder/marketplace.json` | 保留原路径 |

白名单写在 `scripts/package_plugin.py`。本 README、`build.sh` 和 `scripts/package_plugin.py` 都不在名单里，因此不会进入插件。不要复制 WorkBuddy 的渠道标识、版本或元数据。使用、鉴权和异常处理见 [SKILL.md](SKILL.md)。

## 打包

在本目录执行（Python 3.10+）：

```sh
sh build.sh
# 或指定尚不存在的输出路径
sh build.sh /tmp/miaoda-qoder.zip
```

省略参数时，zip 写到 `product/skill/miaoda-qoder.zip`。目标已存在时脚本退出，不覆盖。`build.sh` 调用 `scripts/package_plugin.py`，成员只有上表里的六个路径。

## 版本

[市场条目](https://qoder.com.cn/marketplace/plugin?id=miaoda-app-builder) · [官方包记录](https://qoder.com.cn/apphub/api/v1/marketplace/plugins/miaoda-app-builder/detail)。核对日期：2026-12-08。发布方 baidu-miaoda，插件与 CLI 均为 1.1.5，CLIENT 为 qoder。依赖文件首行的 1.1.4 是原包注释，未作版本依据。

本次入库以市场版 1.1.5 为基线。`chat` 和 `generate-app` 默认 `standard`，只接受 `standard`、`pro`、`ultra`。本次不发布市场新版。
