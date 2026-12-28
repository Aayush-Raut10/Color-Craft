
from pathlib import Path
import uuid

from fastapi import APIRouter, status, HTTPException
from fastapi.responses import FileResponse

from app.schemas.coloring_book import ColoringBookRequest
from app.services.prompt_service import generate_prompts
from app.services.image_service import generate_image
from app.services.pdf_service import images_to_pdf


router = APIRouter(
    prefix="/api/v1",
    tags=["Coloring Books"]
)

IMAGE_DIR = Path("output/images")
PDF_DIR = Path("output/pdf")

IMAGE_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/colorbook", status_code=status.HTTP_200_OK)
async def generate_coloring_book(
    request: ColoringBookRequest
) -> FileResponse:

    # Create a unique folder for this coloring book
    folder = IMAGE_DIR / str(uuid.uuid4())
    folder.mkdir(parents=True, exist_ok=True)

    # Step 1: Generate all page prompts using Ollama
    try:
        prompts = await generate_prompts(
            theme=request.theme,
            age=request.age,
            pages=request.pages,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Local prompt generation failed: {str(e)}",
        ) from e

    print(prompts)
    # Step 2: Generate illustrations using ComfyUI
    images = []

    try:
        for page_number, prompt in enumerate(prompts, start=1):

            image_path = folder / f"page_{page_number}.png"

            image = await generate_image(
                positive_prompt=prompt,
                output_path=image_path,
            )

            images.append(image)

    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Local image generation failed: {str(e)}",
        ) from e

    # Step 3: Convert illustrations into a PDF
    pdf_path = PDF_DIR / f"{uuid.uuid4()}.pdf"

    try:
        images_to_pdf(images, pdf_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PDF generation failed: {str(e)}",
        ) from e

    # Step 4: Return the PDF to the frontend
    return FileResponse(
        path=pdf_path,
        filename="coloring_book.pdf",
        media_type="application/pdf",
    )
