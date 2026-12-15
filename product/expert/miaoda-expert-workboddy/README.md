# 秒哒应用搭建专家

WorkBuddy 专家市场里的单专家包。资产标识是 `miaoda-expert`，展示名是「秒哒应用开发专家」。通过已上架的 `miaoda` 连接器用自然语言创建、修改和发布网站、微信小程序和移动 App。

## 包内容

| 路径 | 用途 |
| --- | --- |
| `.codebuddy-plugin/plugin.json` | 专家市场元数据、展示文案和连接器依赖 |
| `agents/miaoda-app-builder.md` | 专家系统提示：路由和不可违反的边界 |
| `avatars/expert.png` | 512×512 头像，来自仓库 `asserts/miaoda-logo.png` |

命令契约不在本包重复维护。认证、生成、发布、查询和源码下载以 `product/connector/miaoda-connector-workboddy` 的技能文档为准。连接器的 `miaoda` 没有 `cancel-chat`，也没有 `--node-json`；专家提示按这个边界路由。

## 打包

在 `product/expert/` 下打包，zip 根目录就是插件根，不套 `miaoda-expert-workboddy/` 这一层。排除本 README 和 `.DS_Store`。

```bash
cd product/expert/miaoda-expert-workboddy
zip -r ../miaoda-expert.zip \
  .codebuddy-plugin agents avatars \
  -x '*.DS_Store'
```
