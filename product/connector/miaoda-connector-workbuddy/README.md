# 秒哒应用搭建连接器

WorkBuddy 连接器。命令、登录和参数见 [skills/SKILL.md](skills/SKILL.md)。

## 打包

在本目录执行 `sh build.sh`。可选的第一个参数是 zip 路径；省略时写到 `product/connector/miaoda-connector.zip`。目标文件已存在时脚本退出，不覆盖。

zip 的根就是连接器根，里面只有 `cli.json`、`connector-meta.json`、`icon.svg` 和 `skills/`。`.DS_Store` 不进入包。
