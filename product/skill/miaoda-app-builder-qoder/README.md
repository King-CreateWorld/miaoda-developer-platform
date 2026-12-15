# 秒哒应用生成器 · Qoder

本目录与 WorkBuddy 一样，从根目录的 `SKILL.md` 阅读技能，`scripts/` 放运行脚本，`tests/` 放离线校验。它维护 Qoder 渠道，不是可直接压缩上传的插件根目录。

命令入口是 `python3 scripts/miaoda_api.py`。鉴权只用 `MIAODA_API_KEY` 或 `--api-key`，没有 `login` 子命令，也没有 `cancel-chat`。它和 npm 包 `miaoda-cli` 的 `miaoda` 命令是两套程序：后者由 WorkBuddy 连接器使用，登录方式是设备授权。用法以 [SKILL.md](SKILL.md) 为准。三套入口的对照见仓库根 README。

## 源码与交付结构

| 仓库文件 | Qoder 插件内的位置 |
|---|---|
| `SKILL.md`、`requirements.txt` | `skills/miaoda-app-builder/` 下 |
| `scripts/miaoda_api.py`、`scripts/miaoda_runtime.py` | `skills/miaoda-app-builder/scripts/` 下 |
| `.qoder-plugin/plugin.json`、`.qoder/marketplace.json` | 保留原路径 |

打包使用白名单；README、打包脚本和测试不进入插件。不要复制 WorkBuddy 的渠道标识、版本或元数据。Qoder 的使用、鉴权、示例和异常处理见本渠道的 [SKILL.md](SKILL.md)。

## 版本与验收

[市场条目](https://qoder.com.cn/marketplace/plugin?id=miaoda-app-builder) · [官方包记录](https://qoder.com.cn/apphub/api/v1/marketplace/plugins/miaoda-app-builder/detail)。核对日期：2026-12-08。发布方 baidu-miaoda，插件与 CLI 均为 1.1.5，CLIENT 为 qoder。依赖文件首行的 1.1.4 是原包注释，未作版本依据。

本次入库以市场版 1.1.5 为基线，含三处门禁修订：为两个 Python 接口补充 docstring；历史记录的正数条数显式转换为整数再切片。另同步同仓官方渠道的推理档位：chat 和 generate-app 默认 standard，仅接受 standard、pro、ultra。两个运行脚本及 SKILL.md 与市场原件不同，其余三个交付文件不变。本次不发布市场新版。

随后又对齐了 CLI 说明：脚本的模块说明写明这是 Qoder 的 API key 客户端；SKILL.md 的英文示例改为等 `chat` 退出后再解析，并把发布留到用户明确同意之后。行为、依赖版本和 1.1.5 基线不变。`tests/validate_skill.py` 里这两个文件的固定摘要已按当前内容更新。

在本目录运行（Python 3.10+）：

```sh
python3 scripts/package_plugin.py /tmp/miaoda-qoder-1.1.5.zip
python3 tests/validate_skill.py /path/to/official-1.1.5.zip
```

第一条输出路径须尚不存在。第二条校验官方 ZIP 的 SHA-256，再重新打包核对全部六个路径：三个文件逐一与原件比对，另三个文件与本次评审修订的固定摘要比对，不发起线上调用。官方 ZIP 为 37,824 字节，SHA-256 为 `dfa4f0ce9da6a6d7670d49b98f15886b4ff118931bfb260ced49121515f229fb`。重新打包的容器时间戳可能不同，以六个成员的路径和内容比对为准。
