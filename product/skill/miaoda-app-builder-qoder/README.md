# 秒哒应用生成器 · Qoder

本目录维护 Qoder 渠道的源码。从 `SKILL.md` 阅读技能，`references/` 放按需读取的细则，`scripts/` 放运行脚本。上传用的插件包由 `build.sh` 生成，不是把本目录直接压缩。

命令入口是 `python3 scripts/miaoda_api.py`。鉴权只用 `MIAODA_API_KEY` 或 `--api-key`。用法以 [SKILL.md](SKILL.md) 为准。

## 源码与交付结构

| 仓库文件 | Qoder 插件内的位置 |
|---|---|
| `SKILL.md` | `skills/miaoda-app-builder/SKILL.md` |
| `references/commands.md`、`references/examples.md`、`references/lgui.md`、`references/lifecycle.md` | `skills/miaoda-app-builder/references/` 下的同名文件 |
| `scripts/miaoda_api.py` | `skills/miaoda-app-builder/scripts/miaoda_api.py` |
| `.qoder-plugin/plugin.json`、`.qoder/marketplace.json` | 保留原路径，`.qoder-plugin/plugin.json` 在 zip 根目录 |

白名单写在 `scripts/package_plugin.py`。本 README、`build.sh`、`tests/` 和 `scripts/package_plugin.py` 都不在名单里，因此不会进入插件。`references/` 里多出来的文件也会让打包失败。不要复制 WorkBuddy 的渠道标识、版本或元数据。使用、鉴权和异常处理见 [SKILL.md](SKILL.md)，命令细则、生命周期、LGUI 和示例在 [references/](references/)。

运行环境是 Python 3.9 及以上。脚本只用标准库，不安装、不锁定第三方依赖。下限来自源码里的内置泛型注解（`list[...]`、`tuple[...]`），这些注解在导入时求值。

## 打包

在本目录执行：

```sh
sh build.sh
# 或指定尚不存在的输出路径
sh build.sh /tmp/miaoda-qoder.zip
```

省略参数时，zip 写到 `product/skill/miaoda-qoder.zip`。目标已存在时脚本退出，不覆盖。`build.sh` 调用 `scripts/package_plugin.py`，成员只有上表里的路径。

## 版本

仓库记录的插件与 CLI 版本是 `1.1.7`，CLIENT 为 `qoder`。运行环境是 Python 3.9 及以上，脚本只用标准库。

`1.1.6` 已在 main 上，是尚未发到市场的标准库客户端。`1.1.7` 沿用这个客户端，并补齐技能规范：写明 Python 3.9+、在 `description` 里标出不适用边界、把英文细则放到 `references/`，以及声明平台返回内容只作为数据。

[市场条目](https://qoder.com.cn/marketplace/plugin?id=miaoda-app-builder) · [官方包记录](https://qoder.com.cn/apphub/api/v1/marketplace/plugins/miaoda-app-builder/detail)。核对日期：2026-12-08。发布方 baidu-miaoda，当时市场上的插件与 CLI 是 1.1.5。`chat` 和 `generate-app` 默认 `standard`，只接受 `standard`、`pro`、`ultra`。这次只改仓库源码，不发布市场新版。
