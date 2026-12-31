import json
import os
import sys

import httpx

import database  # loads .env

session_id = sys.argv[1]
secret = sys.argv[2] if len(sys.argv) > 2 else os.getenv("VOICE_LLM_SECRET")

body = {
    "model": "anything",
    "stream": True,
    "messages": [
        {"role": "system", "content": "ElevenLabs placeholder prompt"},
        {"role": "assistant", "content": "Hi, I'm Dr. Heart. What would you like to know?"},
        {"role": "user", "content": "What are my medicines?"},
    ],
    "elevenlabs_extra_body": {"voice_session_id": session_id},
}

with httpx.stream(
    "POST",
    "https://tarnish-washbowl-remover.ngrok-free.dev/v1/chat/completions",
    json=body,
    headers={"Authorization": f"Bearer {secret}"},
    timeout=60,
) as response:
    print("status:", response.status_code)
    for line in response.iter_lines():
        if line.startswith("data: ") and line != "data: [DONE]":
            delta = json.loads(line[6:])["choices"][0]["delta"].get("content")
            if delta:
                print(delta, end="|", flush=True)
        elif line:
            print(line)
print()