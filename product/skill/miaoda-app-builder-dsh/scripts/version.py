"""Identity and credential policy for the DeepSeek Harness build."""

import json
from pathlib import Path

VERSION = json.loads((Path(__file__).resolve().parents[1] / "package.json").read_text(encoding="utf-8"))["version"]
CLIENT = "deepseek-harness"
TYPE = "skill"
CHANNEL_NAME = "DeepSeek Harness"
DEFAULT_HOST_ONLY = True
CREDENTIALS_RELATIVE_PATH = Path(".miaoda") / CLIENT / "credentials.json"
AUTH_HELP = (
    "Error: API key required. Run the bundled miaoda_api.py login in a local "
    "terminal and enter the key at the hidden prompt. Never paste a key into chat."
)
