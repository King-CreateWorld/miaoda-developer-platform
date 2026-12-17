# Example Requests

Examples that should route to this skill:

* "Create a task management web app"
* "Build a personal blog website"
* "Make a dashboard for sales analytics"
* "Create a SaaS landing page"
* "Build an admin panel"
* "Write a snake game webpage"
* "Create a browser game"
* "Build a mini web game"
* "Build a native iOS habit-tracking app"
* "Make an Android app for expense tracking"
* "I want a mobile app that works on both iPhone and Android"
* "Modify my Miaoda project"
* "Publish this Miaoda app"

---

# Complete Workflow Examples

## Example 1: Create a New App

```bash
# Run from the skill root directory (the folder that contains SKILL.md)
# chat blocks until this turn ends. Keep the whole stdout: the first line is
# the id header, the last line is needGenerateApp. Do not pipe it through head.

python3 scripts/miaoda_api.py chat --text "创建一个简单的计数器应用" > chat-1.jsonl
APP_ID=$(python3 -c 'import json; print(json.loads(open("chat-1.jsonl", encoding="utf-8").readline()).get("appId",""))')
CONTEXT_ID=$(python3 -c 'import json; print(json.loads(open("chat-1.jsonl", encoding="utf-8").readline()).get("conversationId",""))')

# Generate and wait for completion (--watch polls until done)
python3 scripts/miaoda_api.py generate-app \
  --app-id $APP_ID \
  --context-id $CONTEXT_ID \
  --watch

# Publish only after the user explicitly agrees:
# python3 scripts/miaoda_api.py publish --app-id $APP_ID --wait
```

---

## Example 2: Modify an Existing App

> **IMPORTANT — Always update `CONTEXT_ID` from each `chat` response.**
>
> Each `chat` call prints a JSON header line `{"appId": "...", "conversationId": "..."}`.
> The platform may return an updated `conversationId` in this response.
> **Always capture it and use it for the next `chat` call**, or the next round will create a brand-new app.

```bash
# Run from the skill root directory (the folder that contains SKILL.md)

APP_ID="app-abc123xyz"

# Step 1: Get app detail — conversationId is auto-injected
DETAIL=$(python3 scripts/miaoda_api.py app-detail --app-id $APP_ID)
CONTEXT_ID=$(echo $DETAIL | jq -r '.data.conversationId')

# Abort early if conversationId is missing (app may have no history yet)
if [ -z "$CONTEXT_ID" ] || [ "$CONTEXT_ID" = "null" ]; then
  echo "Error: could not retrieve conversationId. Try: get-context-id --app-id $APP_ID"
  exit 1
fi

# Step 2 (optional): Review conversation history to understand previous work
python3 scripts/miaoda_api.py conversation-history --app-id $APP_ID

# Step 3a: First modification. Let chat exit, then read the header line.
python3 scripts/miaoda_api.py chat \
  --text "把背景颜色改成深色模式" \
  --app-id $APP_ID \
  --context-id $CONTEXT_ID > chat-2.jsonl
CONTEXT_ID=$(python3 -c 'import json; print(json.loads(open("chat-2.jsonl", encoding="utf-8").readline()).get("conversationId",""))')

# Step 3b: Second modification — starts only after 3a has exited
python3 scripts/miaoda_api.py chat \
  --text "添加暗黑模式切换按钮" \
  --app-id $APP_ID \
  --context-id $CONTEXT_ID > chat-3.jsonl
CONTEXT_ID=$(python3 -c 'import json; print(json.loads(open("chat-3.jsonl", encoding="utf-8").readline()).get("conversationId",""))')

# Step 4: Re-publish only after the user explicitly agrees.
# python3 scripts/miaoda_api.py publish --app-id $APP_ID --wait
```
