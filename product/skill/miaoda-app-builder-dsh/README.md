# Baidu Miaoda for DeepSeek Harness

[中文安装指南](README.zh-CN.md) · [Miaoda](https://www.miaoda.cn) · [Source](https://github.com/baidubce/miaoda-developer-platform/tree/main/product/skill/miaoda-app-builder-dsh)

Build, modify, preview and publish Miaoda apps from DeepSeek Harness. This third-party Cordis bundle registers the `miaoda-app-builder` skill. It uses the Python standard library and has no npm runtime dependencies.

## Install

Open **Plugins → Add plugin**, enter the following Git spec, then install and enable the plugin. The machine running DSH needs Git for this install method and Python 3.9+ to run the skill.

```text
github:seiriosPlus/miaoda_for_deepseek_harness
```

Alternatively, with the DSH CLI and pnpm, install into the Web profile and start or restart it.

```sh
dsh plugin --profile web add github:seiriosPlus/miaoda_for_deepseek_harness
dsh web
```

## Use

1. Send `/miaoda-app-builder Check the installation with --help only` to verify the skill without accessing your account.
2. Send `/miaoda-app-builder List my Miaoda apps`. If no credential is available, run the indicated Python login command in a local terminal. Paste the Miaoda API key only at the hidden terminal prompt. Retry the list request.
3. Send `/miaoda-app-builder Create a feedback portal and show me the preview. Do not publish.` Continue in the same conversation to revise it. Publication requires a separate explicit request.

The CLI sends app requests to Miaoda and may consume Miaoda credits. It stores the key in plaintext at `~/.miaoda/deepseek-harness/credentials.json` with user-only permissions on Unix. Run the same script with `logout` to remove the saved key before uninstalling. The plugin does not need your DeepSeek API key.

Existing filesystem skill users can keep the repository as a standalone skill. Use either the plugin or a single filesystem copy to avoid name conflicts. The command remains `/miaoda-app-builder`. The new CLI uses the standard library, adds local login and no longer relies on a desktop gateway. The [previous Python version](https://github.com/seiriosPlus/miaoda_for_deepseek_harness/tree/998a14803090cc7b8dedd870a59ec3bdade1061f) remains available.

## Maintenance

Edit the [developer platform source](https://github.com/baidubce/miaoda-developer-platform/tree/main/product/skill/miaoda-app-builder-dsh). In that directory, `sh build.sh` produces the installable archive. For the Git distribution, run the following against a clean checkout of the dedicated repository, review the diff and commit the changes there.

```sh
python3 scripts/export.py --sync /path/to/miaoda_for_deepseek_harness
python3 scripts/export.py --check /path/to/miaoda_for_deepseek_harness
```

The export includes the shared API client, reference documents, icon and license. It does not fetch code at runtime or publish to GitHub. Install the exported repository or archive, not the source subdirectory.

Apache-2.0
