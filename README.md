# Color-Craft

**Generate printable, AI-powered children's coloring books locally.**

Color-Craft is a FastAPI application that creates a multi-page coloring-book PDF from a theme, a child's age, and a requested page count. It uses a locally running language model to write illustration prompts, Stable Diffusion 1.5 through ComfyUI to generate the artwork, and ReportLab to assemble the images into a PDF.

The generated PDF can be previewed in the browser and downloaded.

> **Local-first:** Prompt generation and image generation run on your own computer. Color-Craft does not call a paid hosted image-generation API.

## Features

- Generate coloring-book illustrations from a user-provided theme.
- Tailor prompt instructions to a child's age.
- Request multiple pages in one generation.
- Generate black-and-white illustrations with clean outlines and white backgrounds.
- Use a different prompt and random image-generation seed for each page.
- Combine generated images into an A4 PDF.
- Preview the PDF in the web interface and download it.
- Expose the generator through a REST API.

## How it works

Color-Craft uses separate local models for language generation and image generation:

- **Ollama + Qwen 3 1.7B** generates the page-specific illustration prompts.
- **ComfyUI + Stable Diffusion 1.5** generates the actual images. Ollama does not generate the images.
- **Pillow** handles image processing where needed.
- **ReportLab** creates the final PDF.
- **FastAPI** validates requests, coordinates the generation pipeline, and returns the PDF.

### Generation pipeline

```mermaid
flowchart TD
    A[User enters theme, age and page count] --> B[Frontend sends JSON request]
    B --> C[FastAPI validates request]
    C --> D[Ollama generates all page prompts]
    D --> E[ComfyUI runs Stable Diffusion 1.5]
    E --> F[Generate illustrations sequentially]
    F --> G[ReportLab combines images into an A4 PDF]
    G --> H[FastAPI returns the PDF]
    H --> I[Browser preview and download]
```

Prompts are generated first. Image generation then runs one page at a time. This sequential workflow helps reduce peak memory usage on computers with limited RAM and GPU memory.

## Technology stack

| Component | Technology | Responsibility |
|---|---|---|
| Backend API | FastAPI | Request validation and generation orchestration |
| Language model runtime | Ollama | Local prompt generation |
| Prompt model | Qwen 3 1.7B | Creates page-specific prompts |
| Image workflow | ComfyUI | Runs the image-generation workflow |
| Image model | Stable Diffusion 1.5 | Generates coloring illustrations |
| Image library | Pillow | Image handling |
| PDF generation | ReportLab | Builds the final PDF |
| Frontend | HTML, CSS, JavaScript | Form, PDF preview and download |

## Requirements

You need the following software installed on the computer that runs Color-Craft:

1. Python and pip.
2. [Ollama](https://ollama.com/) with the Qwen 3 1.7B model downloaded.
3. [ComfyUI](https://www.comfy.org/) running locally with its API enabled.
4. A Stable Diffusion 1.5 checkpoint installed in ComfyUI.
5. The Color-Craft ComfyUI API workflow saved at `app/workflows/coloring_book_workflow.json`.

Image generation is computationally intensive. A compatible NVIDIA GPU is helpful, but available memory and generation speed depend on your hardware and ComfyUI configuration. Low-memory systems may need CPU offloading and can take considerably longer.

## Installation and local setup

The following commands use PowerShell on Windows.

### 1. Clone the repository

```powershell
git clone https://github.com/Aayush-Raut10/Color-Craft.git
cd Color-Craft
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, use a Command Prompt terminal and run:

```cmd
.venv\Scripts\activate.bat
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Download the Ollama model

Make sure Ollama is installed and running, then execute:

```powershell
ollama pull qwen3:1.7b
```

You can verify the model is available with:

```powershell
ollama list
```

### 5. Configure ComfyUI

- Install and start ComfyUI.
- Install the Stable Diffusion 1.5 checkpoint in ComfyUI's `models/checkpoints` directory.
- Confirm that the checkpoint filename matches the value in the workflow's `CheckpointLoaderSimple` node.
- Open the coloring-book workflow in ComfyUI and save/export it in API format as:

```text
app/workflows/coloring_book_workflow.json
```

The current image service expects these workflow node IDs:

| Node ID | Purpose |
|---|---|
| `2` | Checkpoint loader |
| `3` | Positive prompt |
| `5` | Negative prompt |
| `6` | Image dimensions and batch size |
| `7` | Sampler and random seed |
| `9` | Save generated image |

If you use a different workflow, update the node IDs and input names in `app/services/image_service.py` to match it.

By default, the application expects ComfyUI at `http://127.0.0.1:8188`.

### 6. Create the environment file

Create a `.env` file in the repository root:

```env
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3:1.7b
COMFYUI_URL=http://127.0.0.1:8188
```

Do not commit local secrets or machine-specific credentials to the repository.

### 7. Start the services

Keep Ollama and ComfyUI running. Their default local addresses are:

- Ollama: `http://127.0.0.1:11434`
- ComfyUI: `http://127.0.0.1:8188`

Then, from the Color-Craft project directory with the virtual environment activated, start FastAPI:

```powershell
uvicorn app.main:app --reload
```

Open the frontend:

```text
http://127.0.0.1:8000/
```

The API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Using the web interface

1. Open `http://127.0.0.1:8000/`.
2. Enter a theme, such as `Dinosaurs`.
3. Enter the child's age.
4. Choose the number of pages.
5. Select **Generate Coloring Book**.
6. Wait while prompts and illustrations are generated and the PDF is assembled.
7. Preview the PDF in the page or select **Download Coloring Book**.

Generation time depends on the number of pages and your computer's hardware. Keep Ollama and ComfyUI running until the request finishes.

## API usage

### Generate a coloring book

**Endpoint**

```http
POST /api/v1/colorbook
Content-Type: application/json
```

**Request body**

```json
{
  "theme": "Dinosaurs",
  "age": 5,
  "pages": 3
}
```

**Example using curl**

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/colorbook" \
  -H "Content-Type: application/json" \
  -d '{"theme":"Dinosaurs","age":5,"pages":3}' \
  --output coloring_book.pdf
```

A successful request returns a PDF file with the media type `application/pdf`.

### Request validation

The backend currently validates these limits:

| Field | Validation |
|---|---|
| `theme` | Required, 1–100 characters; whitespace-only values are rejected |
| `age` | Integer from 2 to 10 |
| `pages` | Integer from 1 to 15 |

Invalid requests receive a validation error from FastAPI.

## Project structure

```text
Color-Craft/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints.py
│   ├── core/
│   │   └── config.py
│   ├── schemas/
│   │   └── coloring_book.py
│   ├── services/
│   │   ├── prompt_service.py
│   │   ├── image_service.py
│   │   └── pdf_service.py
│   ├── workflows/
│   │   └── coloring_book_workflow.json
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── output/
│   ├── images/
│   └── pdf/
├── .env
├── requirements.txt
└── README.md
```

- `app/api/v1/endpoints.py`: API endpoint and orchestration of the generation process.
- `app/core/config.py`: local service configuration.
- `app/schemas/coloring_book.py`: request validation.
- `app/services/prompt_service.py`: communicates with Ollama to generate prompts.
- `app/services/image_service.py`: submits the workflow to ComfyUI and retrieves generated images.
- `app/services/pdf_service.py`: combines generated images into a PDF.
- `app/workflows/`: ComfyUI API workflow.
- `frontend/`: browser interface and PDF preview.
- `output/`: generated images and PDF files.

## Configuration

The application reads these settings from the root `.env` file:

| Variable | Description | Default / example |
|---|---|---|
| `OLLAMA_URL` | Ollama server URL | `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | Model used to generate prompts | `qwen3:1.7b` |
| `COMFYUI_URL` | ComfyUI server URL | `http://127.0.0.1:8188` |

Make sure the selected Ollama model is already downloaded and the ComfyUI checkpoint referenced by the workflow is installed.

## Current limitations

- Both Ollama and ComfyUI must be running locally when a coloring book is generated.
- Image generation can be slow, especially when generating multiple pages on hardware with limited VRAM or system memory.
- The current pipeline generates illustrations sequentially; it is not designed for multiple simultaneous generation requests on a low-memory machine.
- AI-generated images may vary in visual quality and may not always follow every prompt instruction exactly.
- The current API supports themes up to 100 characters, ages 2–10, and 1–15 pages.
- The application currently saves generated images and PDFs in its local `output/` directory.

## Contributing

Contributions, bug reports, and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes and test them locally.
4. Open a pull request with a clear description of the change.

For bugs or feature requests, please open an issue in the [GitHub repository](https://github.com/Aayush-Raut10/Color-Craft).

## License

No license information has been confirmed in this repository. Until a license is added, do not assume that the code is available for unrestricted reuse, modification, or redistribution.
