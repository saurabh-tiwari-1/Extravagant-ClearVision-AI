import os
import sys
import subprocess
import cv2
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DEHAZE_SCRIPT = os.path.join(
    BASE_DIR, "DehazeFormer", "infer_image.py"
)

# Use the current Python interpreter on Windows and Linux
DEHAZE_PYTHON = sys.executable


def dark_channel(image, radius=7):
    minimum = np.min(image, axis=2)

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (2 * radius + 1, 2 * radius + 1)
    )

    return cv2.erode(minimum, kernel)


def estimate_atmosphere(image, dark):
    h, w = dark.shape
    total = h * w

    count = max(int(total * 0.001), 1)

    flat_dark = dark.reshape(-1)
    flat_image = image.reshape(-1, 3)

    indices = np.argpartition(
        flat_dark, -count
    )[-count:]

    candidates = flat_image[indices]

    # Avoid extremely bright saturated headlight pixels.
    brightness = np.max(candidates, axis=1)
    valid = candidates[brightness < 0.97]

    if len(valid) == 0:
        valid = candidates

    atmosphere = np.percentile(valid, 90, axis=0)

    return np.clip(atmosphere, 0.35, 0.95)


def apply_dcp(image, strength=0.45):
    original = image.astype(np.float32) / 255.0

    dark = dark_channel(original)

    atmosphere = estimate_atmosphere(original, dark)

    normalized = original / np.maximum(atmosphere, 0.1)

    transmission_estimate = 1 - 0.85 * dark_channel(
        normalized
    )

    transmission = cv2.bilateralFilter(
        transmission_estimate.astype(np.float32),
        9,
        0.08,
        9
    )

    transmission = np.clip(
        transmission, 0.35, 1.0
    )

    recovered = np.empty_like(original)

    for channel in range(3):
        recovered[:, :, channel] = (
            original[:, :, channel] - atmosphere[channel]
        ) / transmission + atmosphere[channel]

    recovered = np.clip(recovered, 0, 1)

    # Controlled blend prevents excessive night-scene distortion.
    result = (
        original * (1 - strength)
        + recovered * strength
    )

    return np.clip(result * 255, 0, 255).astype(np.uint8)


def enhance_contrast(image):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=1.5,
        tileGridSize=(8, 8)
    )

    enhanced_l = clahe.apply(l_channel)

    result = cv2.merge(
        (enhanced_l, a_channel, b_channel)
    )

    return cv2.cvtColor(
        result, cv2.COLOR_LAB2BGR
    )


def enhance_road_image(input_path, output_path):

    if not os.path.isfile(input_path):
        raise FileNotFoundError(
            f"Input image not found: {input_path}"
        )

    if not os.path.isfile(DEHAZE_PYTHON):
        raise FileNotFoundError(
            "DehazeFormer Python environment not found."
        )

    if not os.path.isfile(DEHAZE_SCRIPT):
        raise FileNotFoundError(
            "DehazeFormer inference script not found."
        )

    os.makedirs(
        os.path.dirname(os.path.abspath(output_path)),
        exist_ok=True
    )

    dehaze_output = output_path + ".dehaze_temp.png"

    try:
        command = [
            DEHAZE_PYTHON,
            DEHAZE_SCRIPT,
            "--input", os.path.abspath(input_path),
            "--output", os.path.abspath(dehaze_output)
        ]

        result = subprocess.run(
            command,
            cwd=os.path.join(BASE_DIR, "DehazeFormer"),
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                "DehazeFormer failed:\n" + result.stderr
            )

        image = cv2.imread(dehaze_output)

        if image is None:
            raise RuntimeError(
                "Could not read DehazeFormer output."
            )

        print("Applying Dark Channel Prior...")
        dcp_result = apply_dcp(image, strength=0.45)

        print("Applying controlled CLAHE...")
        final_result = enhance_contrast(dcp_result)

        if not cv2.imwrite(output_path, final_result):
            raise RuntimeError(
                "Could not save enhanced image."
            )

        print("Enhanced image saved:", output_path)

        return output_path

    finally:
        if os.path.exists(dehaze_output):
            os.remove(dehaze_output)
