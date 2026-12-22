# 秒哒应用生成器 · 千问办公 1.1.5

这是千问办公独立 Skill 的源码。使用自然语言创建、修改秒哒应用，查看生成进度、取消当前任务、获取预览链接，以及按需发布和下载源码。使用随包 Python CLI 和环境变量 `MIAODA_API_KEY`，不依赖连接器。

## 安装与验证

在秒哒官网的个人菜单中打开「秒哒 Skill」，将 API Key 配置到千问办公运行环境的私密变量 `MIAODA_API_KEY`。请勿把密钥写进对话、脚本或提交到仓库。下列离线检查无需 API Key。

在本目录下使用 Python 3.10 或更高版本，建议在独立虚拟环境中安装依赖。

```sh
python3 -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python3 -B scripts/miaoda_api.py --help
python3 -B -m unittest discover -s tests
python3 -B tests/validate_skill.py
```

测试使用模拟响应，不会创建或发布应用。若有原始 1.1.5 ZIP，可将路径作为 `tests/validate_skill.py` 的第一个参数。校验器分别核对原始 ZIP 和源码构建版的文件清单、内容摘要及归档路径，并检查重复构建结果是否一致。更新版本时需同步核对版本号、渠道标识和校验基线。

## 版本说明

源码构建版的 CLI 不将开发环境链接作为预览或发布地址返回。查询历史记录时，未指定条数或传入非正数时返回全部，正数只取最近的相应条数。其余 4 个随包文件与原始 ZIP 一致。

## 打包

```sh
sh build.sh
# 或指定尚不存在的输出文件，父目录须已存在
sh build.sh /tmp/miaoda-qwenwork-1.1.5.zip
```

默认输出到 `../miaoda-qwenwork.zip`，已有文件不会被覆盖。仓库目录带渠道后缀，包内保留技能名 `miaoda-app-builder/`。按[打包清单](scripts/package_plugin.py)只收录以下文件：

- [SKILL.md](SKILL.md)：技能元数据和使用说明
- [scripts/miaoda_api.py](scripts/miaoda_api.py)：命令行入口，渠道标识为 `qwenwork`
- [requirements.txt](requirements.txt)：固定版本及哈希的运行依赖
- [references/lgui.md](references/lgui.md)：界面编辑参考
- [LICENSE](LICENSE)：许可证

测试、构建工具、配置文件、截图和录屏均不随包分发。

版本兼容：1.1.5 原包的 `references/lgui.md` 在末尾分隔线后多一个空行。源码按 Git 规范保留单个换行，打包时补回这一个空行，使该文件与原包一致。
