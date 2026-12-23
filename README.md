# 🚗 Extravagant ClearVision AI

### AI-Powered Road Visibility Enhancement & Intelligent Safety Analysis

Extravagant ClearVision AI is an AI-powered road visibility enhancement platform designed to improve foggy road images, analyze visibility conditions, and generate intelligent road-safety insights.

## 🌟 Features

- **AI Image Dehazing:** Removes fog and haze from road images.
- **Image Enhancement:** Improves image clarity, contrast and visibility.
- **Visibility Analysis:** Evaluates image brightness, contrast, saturation and haze indicators.
- **AI-Powered Safety Report:** Uses Adaption API to interpret computer-vision metrics and generate understandable safety insights.
- **Risk Assessment:** Provides visibility-based risk explanations.
- **Web Interface:** Upload images and view enhanced results.
- **Live Deployment:** Access the application online.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| PyTorch | Deep learning |
| DehazeFormer | Image dehazing |
| OpenCV | Image processing |
| HTML, CSS, JavaScript | Frontend |
| Adaption API | AI-powered analysis |
| Render | Cloud deployment |
| Git & GitHub | Version control |

## 🏗️ System Architecture

1. User uploads a foggy road image.
2. Flask receives and validates the image.
3. Computer vision engine processes the image.
4. Image enhancement and visibility metrics are generated.
5. Relevant metrics are sent to Adaption API.
6. Adaption generates an AI-powered explanation and safety report.
7. The dashboard displays the original image, enhanced image and analysis.

## 📸 Screenshots

### Homepage
![Homepage](screenshots/homepage.png)

### Image Upload
![Image Upload](screenshots/image-upload.png)

### Enhanced Image
![Enhanced Image](screenshots/enhanced-result.png)

### AI Analysis
![AI Analysis](screenshots/ai-analysis.png)

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Extravagant-ClearVision-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
ADAPTION_API_KEY=your_adaption_api_key
```

Add any other environment variables required by your application.

### 5. Run the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## 🤖 Adaption API Integration

Adaption is integrated into Extravagant ClearVision AI to provide AI-powered interpretation of computer-vision analysis.

**How Adaption is used:**

- Receives visibility and image-analysis metrics.
- Interprets the generated metrics.
- Produces natural-language road visibility insights.
- Generates safety recommendations based on the analysis.

The API key is stored securely using environment variables.

## 🌐 Live Demo

**Application:** YOUR_RENDER_DEPLOYMENT_URL

**GitHub Repository:** YOUR_GITHUB_REPOSITORY_URL

**Demo Video:** ADD_YOUR_VIDEO_LINK

## 🔐 Security

- API credentials are stored in environment variables.
- Sensitive files are excluded using `.gitignore`.
- `.env.example` is provided for configuration reference.

## 🚀 Future Scope

- Real-time road visibility monitoring.
- Video-based fog detection.
- Weather data integration.
- Advanced road hazard detection.
- Mobile application integration.
- Improved image enhancement and super-resolution.

## 👨‍💻 Developer

**Saurabh Tiwari**

B.Tech Computer Science & Engineering

GitHub: https://github.com/saurabh-tiwari-1

## 🏆 Hackathon

Built for **Build with Adaption Hack Sprint**, organized by Adaption in collaboration with Google Student Ambassador India and GDG On Campus IIMT, Meerut.

---

*Making road visibility smarter through AI and computer vision.*
