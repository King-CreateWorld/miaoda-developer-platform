# 产品能力

秒哒已经打包的开放能力都在这里。安装、登录和三套 CLI 的差别见 [根 README](../README.md)。

| 目录 | 内容 |
| --- | --- |
| [`connector/miaoda-connector-workboddy`](connector/miaoda-connector-workboddy/README.md) | WorkBuddy 连接器，调用 npm 命令 `miaoda` |
| [`expert/miaoda-expert-workboddy`](expert/miaoda-expert-workboddy/README.md) | WorkBuddy 专家，依赖上面的连接器 |
| [`skill/miaoda-app-builder-workboddy`](skill/miaoda-app-builder-workboddy/README.md) | WorkBuddy Skill，随包 Python CLI |
| [`skill/miaoda-app-builder-qoder`](skill/miaoda-app-builder-qoder/README.md) | Qoder 插件源码，随包 Python CLI |

目录名里的 `workboddy` 是现有拼写，保持不变。每个能力目录用自己的 `build.sh` 打上传包，见 [根 README 的打包一节](../README.md#打包)。
