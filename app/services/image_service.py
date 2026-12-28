
import asyncio
import json
import random
from pathlib import Path

import httpx

from app.core.config import settings


PROJECT_ROOT = Path(__file__).resolve().parents[2]

WORKFLOW_PATH = (
    PROJECT_ROOT / "app" / "workflows" / "coloring_book_workflow.json"
)


async def generate_image(
    positive_prompt: str,
    output_path: Path,
    negative_prompt: str = (
        "color, colored, grayscale, shading, shadows, gradients, "
        "photorealistic, blurry, text, watermark, signature, "
        "complex background, filled black areas"
    ),
    width: int = 512,
    height: int = 512,
    timeout: int = 600,
) -> Path:

    # Load the ComfyUI workflow
    with open(WORKFLOW_PATH, "r", encoding="utf-8") as file:
        workflow = json.load(file)

    # Insert positive and negative prompts
    workflow["3"]["inputs"]["text"] = positive_prompt
    workflow["5"]["inputs"]["text"] = negative_prompt

    # Configure image dimensions
    workflow["6"]["inputs"]["width"] = width
    workflow["6"]["inputs"]["height"] = height
    workflow["6"]["inputs"]["batch_size"] = 1

    # Generate a random seed
    workflow["7"]["inputs"]["seed"] = random.randint(1, 2**32 - 1)

    # Configure output filename
    workflow["9"]["inputs"]["filename_prefix"] = "ColorCraft"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    comfyui_url = settings.COMFYUI_URL.rstrip("/")

    async with httpx.AsyncClient(timeout=30.0) as client:

        # Submit workflow to ComfyUI
        response = await client.post(
            f"{comfyui_url}/prompt",
            json={"prompt": workflow},
        )
        response.raise_for_status()

        prompt_id = response.json()["prompt_id"]

        # Wait for image generation
        elapsed = 0
        image_info = None

        while elapsed < timeout:

            await asyncio.sleep(2)
            elapsed += 2

            history_response = await client.get(
                f"{comfyui_url}/history/{prompt_id}"
            )
            history_response.raise_for_status()

            history = history_response.json()

            if prompt_id not in history:
                continue

            result = history[prompt_id]
            status_info = result.get("status", {})

            if status_info.get("status_str") == "error":
                raise RuntimeError(
                    f"ComfyUI generation failed: {status_info}"
                )

            outputs = result.get("outputs", {})
            images = outputs.get("9", {}).get("images", [])

            if images:
                image_info = images[0]
                break

        if image_info is None:
            raise TimeoutError(
                f"ComfyUI did not finish within {timeout} seconds."
            )

        # Retrieve generated image
        image_response = await client.get(
            f"{comfyui_url}/view",
            params={
                "filename": image_info["filename"],
                "subfolder": image_info.get("subfolder", ""),
                "type": image_info.get("type", "output"),
            },
            timeout=60.0,
        )
        image_response.raise_for_status()

        # Save image inside Color-Craft
        output_path.write_bytes(image_response.content)

    return output_path
