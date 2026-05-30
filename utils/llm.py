import os
import json
from typing import Optional, get_args
from openai import OpenAI


def _get_client(base_url: str, api_key: str) -> OpenAI:
    return OpenAI(api_key=api_key, base_url=base_url)


def _resolve_config(
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
):
    return (
        base_url or os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1"),
        api_key or os.environ.get("OPENAI_API_KEY") or "ollama",
        model or os.environ.get("OPENAI_MODEL", "llama3.2:3b"),
    )


def _build_json_instructions(response_model) -> str:
    schema = response_model.model_json_schema()
    properties = schema.get("properties", {})
    lines = ["Respond with valid JSON only, using these fields:"]
    for name, prop in properties.items():
        ptype = prop.get("type", "string")
        desc = prop.get("description", "")
        if ptype == "array":
            items_type = prop.get("items", {}).get("type", "string")
            lines.append(f'  - "{name}": array of {items_type}s')
            if desc:
                lines[-1] += f" — {desc}"
        elif ptype == "string" and prop.get("enum"):
            allowed = ", ".join(prop["enum"])
            lines.append(f'  - "{name}": one of [{allowed}]')
            if desc:
                lines[-1] += f" — {desc}"
        else:
            lines.append(f'  - "{name}": {ptype}')
            if desc:
                lines[-1] += f" — {desc}"
    return "\n".join(lines)


def chat_completion(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.7,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
) -> str:
    base_url, api_key, model = _resolve_config(base_url, api_key, model)
    client = _get_client(base_url, api_key)
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content.strip()


def structured_completion(
    system_prompt: str,
    user_prompt: str,
    response_model,
    temperature: float = 0.2,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
):
    base_url, api_key, model = _resolve_config(base_url, api_key, model)
    client = _get_client(base_url, api_key)
    instructions = _build_json_instructions(response_model)

    enhanced = f"{user_prompt}\n\n{instructions}"

    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": enhanced},
        ],
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content.strip()
    return response_model(**json.loads(content))
