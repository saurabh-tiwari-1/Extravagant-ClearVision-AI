# Extravagant ClearVision AI

An experimental road-image enhancement and visual-analysis web application built with Flask, OpenCV, and optional AI-assisted recommendations.

> **Safety notice:** This project analyses uploaded images. Its heuristic scores are not calibrated atmospheric visibility measurements and must not be used to make safety-critical driving decisions.

## Features

- Upload JPG, JPEG, PNG, or WebP road images (up to 10 MB).
- Calculate brightness, contrast, saturation, and a heuristic haze indicator.
- Generate an enhanced image using DehazeFormer when its inference code and runtime are available.
- Fall back to a portable OpenCV dehazing pipeline when DehazeFormer is unavailable or fails.
- Optionally generate plain-language recommendations through the Adaption API.
- Display image-analysis metrics, recommendations, and the enhanced result in the web interface.

## Technology

- Python and Flask
- OpenCV and NumPy
- DehazeFormer (optional model-based path)
- Adaption API (optional recommendation service)
- HTML, CSS, and JavaScript

## Project workflow

1. The Flask app validates and stores the uploaded image temporarily.
2. OpenCV computes heuristic image indicators.
3. The enhancement module attempts DehazeFormer if its inference script is present.
4. If the model path is unavailable, the app uses the included OpenCV-based dehazing implementation.
5. Adaption recommendations are requested when an API key is configured. If that service is unavailable, image analysis and enhancement continue.
6. The browser displays the metrics and generated image.

## Setup

### 1. Clone the repository

```bash
git clone --recurse-submodules https://github.com/saurabh-tiwari-1/Extravagant-ClearVision-AI.git
cd Extravagant-ClearVision-AI
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`. Add an Adaption API key only when AI-generated recommendations are needed.

```env
ADAPTION_API_KEY=your_adaption_api_key
```

The application can still perform image analysis and image enhancement when this optional key is absent.

### 5. Run locally

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## DehazeFormer integration status

The repository pins the DehazeFormer and FFA-Net source repositories as Git submodules. Clone with `--recurse-submodules` to fetch them.

The pinned DehazeFormer code provides a dataset-evaluation script (`test.py`), not a single-image command-line inference interface. The web app therefore uses the included OpenCV dehazing fallback by default. Do not point the web app at DehazeFormer's `test.py`, because that script expects a dataset and ground-truth images.

A compatible single-image runner can be supplied through `DEHAZE_INFERENCE_SCRIPT`. It must accept `--input` and `--output` arguments and write the processed image to the requested output path. Set `DEHAZE_PYTHON` to an interpreter that has that runner's dependencies installed. The model checkpoint must be present separately; model weights are intentionally not committed to Git.

The FFA-Net source is retained as a research reference and is not currently called by the web application.

## Deployment

For a basic Flask deployment, use:

**Build command**

```bash
pip install -r requirements.txt
```

**Start command**

```bash
gunicorn app:app
```

Configure `ADAPTION_API_KEY` in the hosting provider's environment settings when recommendations are required. Confirm the host has enough memory and processing time for image enhancement before using it with real users.

## API

`POST /analyze`

Send multipart form data with an `image` field. A successful response contains:

- `analysis`: heuristic image metrics and an explicit limitations warning.
- `recommendation`: AI-generated guidance or an availability message.
- `enhanced_image`: URL of the generated image, when enhancement succeeds.
- `enhancement_error`: an error message when image enhancement could not be completed.

## Showcase imagery

![ClearVision road showcase](static/images/showcase/hero-road.png)

## Security and privacy

- Keep `.env` and API credentials out of Git.
- Uploaded source images are deleted after request processing.
- Generated result images are stored under the ignored `uploads/` directory.
- Do not upload private, sensitive, or personally identifying images.
- Review hosting storage and retention settings before deploying publicly.

## Developer

**Saurabh Tiwari**  
B.Tech Computer Science & Engineering

[GitHub profile](https://github.com/saurabh-tiwari-1) · [Repository](https://github.com/saurabh-tiwari-1/Extravagant-ClearVision-AI)
