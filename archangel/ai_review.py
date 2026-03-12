import json
import requests
from openai import OpenAI
from archangel.config import config

def perform_review(system_prompt: str, user_prompt: str):
    """
    Sends the prompt to the configured LLM provider and returns parsed JSON.
    """
    if config.PROVIDER == "openai":
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=config.MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        # OpenAI "json_object" might return a single object, but we want a list.
        # However, our prompt says "valid JSON list of objects".
        # Let's see what it returns. If it returns {"issues": [...]}, we might need to adjust.
        # For now, I'll just try to parse the content.
        content = response.choices[0].message.content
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
