"""Package identity read from the skill's `_meta.json`.

The CLI reads its version from `_meta.json`. Keep SKILL.md and README.md
in sync with it, as checked by tests/validate_skill.py.
"""

import json
from pathlib import Path

_META_PATH = Path(__file__).resolve().parents[1] / "_meta.json"

try:
    _metadata = json.loads(_META_PATH.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as error:
    raise SystemExit(f"cannot read skill metadata {_META_PATH}: {error}")

VERSION = _metadata.get("version")
if not isinstance(VERSION, str) or not VERSION.strip():
    raise SystemExit(f"skill metadata {_META_PATH} has no version")

# Channel identifier sent in the User-Agent. Not part of the shared skill
# metadata, so it stays with this channel's package.
CLIENT = "workbuddy"

# How this package is consumed. One of "skill", "connector", or "expert".
# It sits between the channel and the version in the User-Agent product
# token, so the whole token stays one field, for example workbuddy-skill-<version>.
PACKAGE_TYPES = ("skill", "connector", "expert")
TYPE = "skill"
if TYPE not in PACKAGE_TYPES:
    raise SystemExit(f"skill package type must be one of {', '.join(PACKAGE_TYPES)}")

# The API client is shared by several distributions. Keep channel settings here.
CHANNEL_NAME = "WorkBuddy"
DEFAULT_HOST_ONLY = False
CREDENTIALS_RELATIVE_PATH = Path(".workbuddy") / "miaoda-app-builder" / "credentials.json"
API_KEY_GUIDE_SVG = "https://cdn.jsdelivr.net/gh/seiriosPlus/miaoda-assets@latest/get_apikey.svg"
AUTH_HELP = (
    "Error: API key required. Ask the user for the key once and run "
    "`login --stdin` to store it (or `login` in a terminal), "
    "set MIAODA_API_KEY, or pass --api-key.\n"
    "Show the user this setup guide image: " + API_KEY_GUIDE_SVG
)
