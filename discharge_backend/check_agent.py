import json
import os

import httpx

import database  # loads .env

agent_id = os.getenv("ELEVENLABS_AGENT_ID")
response = httpx.get(
    f"https://api.elevenlabs.io/v1/convai/agents/{agent_id}",
    headers={"xi-api-key": os.getenv("ELEVENLABS_API_KEY")},
    timeout=15,
)
print("status:", response.status_code)
data = response.json()
prompt = data.get("conversation_config", {}).get("agent", {}).get("prompt", {})
print("llm:", prompt.get("llm"))
print("custom_llm:", json.dumps(prompt.get("custom_llm"), indent=2))
print("versioning keys:", [k for k in data if "version" in k.lower() or "branch" in k.lower()])