
import cv2
import numpy as np


def analyze_image(image_path):
    """
    Analyze road image using OpenCV.

    Returns visual indicators and heuristic
    haze/risk estimates.
    """

    # Step 1: Read image
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Unable to read image. Please upload a valid image.")

    # Step 2: Resize large images for faster processing
    height, width = image.shape[:2]

    max_dimension = 1200

    if max(height, width) > max_dimension:
        scale = max_dimension / max(height, width)

        image = cv2.resize(
            image,
            (int(width * scale), int(height * scale))
        )

    # Step 3: Convert image into grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Step 4: Calculate average brightness
    brightness = float(np.mean(gray))

    # Step 5: Calculate contrast using standard deviation
    contrast = float(np.std(gray))

    # Step 6: Convert image into HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    saturation = float(np.mean(hsv[:, :, 1]))

    # Step 7: Calculate heuristic haze indicators
    contrast_score = np.clip(
        (80 - contrast) / 80 * 100,
        0,
        100
    )

    saturation_score = np.clip(
        (100 - saturation) / 100 * 100,
        0,
        100
    )

    haze_indicator = float(
        0.7 * contrast_score +
        0.3 * saturation_score
    )

    # Step 8: Classify visual conditions
    if haze_indicator >= 70:
        visibility = "Low"
        risk = "High"

    elif haze_indicator >= 40:
        visibility = "Moderate"
        risk = "Moderate"

    else:
        visibility = "Relatively Clear"
        risk = "Low"

    # Step 9: Return analysis
    return {
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
        "saturation": round(saturation, 2),
        "haze_indicator": round(haze_indicator, 2),
        "visibility": visibility,
        "risk": risk,
        "image_width": int(image.shape[1]),
        "image_height": int(image.shape[0]),
        "analysis_type": "Heuristic visual analysis",
        "warning": (
            "This score is not a calibrated measurement "
            "of atmospheric visibility or road safety."
        )
    }


if __name__ == "__main__":

    print("FogGuard AI - Computer Vision Engine")

    image_path = input(
        "Enter road image path: "
    ).strip().strip('"')

    try:
        result = analyze_image(image_path)

        print("\n===== FOGGUARD ANALYSIS =====")

        for key, value in result.items():
            print(f"{key}: {value}")

    except Exception as error:
        print("Analysis Error:", error)
