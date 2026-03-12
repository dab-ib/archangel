import json
import requests
from archangel.config import config

def perform_review(system_prompt: str, user_prompt: str):
    """
    Sends the prompt to the configured LLM provider and returns parsed JSON.
    """
    if config.PROVIDER == "openai":
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config.OPENAI_API_KEY}"
        }
        payload = {
            "model": config.MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"}
        }
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return json.loads(content)
    
    elif config.PROVIDER == "ollama":
        url = f"{config.OLLAMA_BASE_URL}/api/chat"
        payload = {
            "model": config.MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "format": "json"
        }
        response = requests.post(url, json=payload)
        response.raise_for_status()
        content = response.json()["message"]["content"]
        return json.loads(content)
    
    else:
        raise ValueError(f"Unsupported provider: {config.PROVIDER}")
