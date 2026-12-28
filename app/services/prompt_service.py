
import json
import httpx

from app.core.config import settings


async def generate_prompts(
    theme: str,
    age: int,
    pages: int,
) -> list[str]:

    system_prompt = f"""
You generate prompts for children's coloring book illustrations in black and white.

Create exactly {pages} unique illustration prompts.

Theme: {theme}
Child age: {age}

Requirements for every illustration:
- Suitable for a child aged {age}
- Black and white coloring book illustration
- Bold, clean black outlines
- Plain white background
- Large areas suitable for coloring
- Simple shapes and age-appropriate details
- No shading, grayscale, colors or gradients
- One clear main subject
- Each page must have a different subject or composition

Return ONLY valid JSON in this format:
{{
    "prompts": [
        "First illustration prompt",
        "Second illustration prompt"
    ]
}}

Do not include Markdown or explanations.
"""

    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": system_prompt,
        "stream": False,
        "format": "json",
        "keep_alive": 0,
        "options": {
            "temperature": 0.8
        }
    }

    ollama_endpoint = f"{settings.OLLAMA_URL.rstrip('/')}/api/generate"

    async with httpx.AsyncClient(timeout=300.0) as client:

        response = await client.post(
            ollama_endpoint,
            json=payload
        )

        response.raise_for_status()

    result = response.json()

    try:
        data = json.loads(result["response"])
        prompts = data["prompts"]

    except (KeyError, json.JSONDecodeError, TypeError) as exc:
        raise RuntimeError(
            "Ollama returned an invalid prompt response."
        ) from exc

    if not isinstance(prompts, list) or len(prompts) != pages:
        raise RuntimeError(
            f"Expected {pages} prompts, received "
            f"{len(prompts) if isinstance(prompts, list) else 'invalid data'}."
        )

    if not all(
        isinstance(prompt, str) and prompt.strip()
        for prompt in prompts
    ):
        raise RuntimeError(
            "Ollama returned an empty or invalid prompt."
        )

    return prompts
