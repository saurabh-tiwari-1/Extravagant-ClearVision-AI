import logging
import os
import subprocess
import sys

import cv2
import numpy as np

from dehazing import dehaze_image as classical_dehaze_image


logger = logging.getLogger(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# The pinned research repository provides dataset evaluation, not a
# single-image web inference CLI. A compatible custom runner can be supplied
# through DEHAZE_INFERENCE_SCRIPT; otherwise the OpenCV fallback is used.
DEHAZE_SCRIPT = os.getenv(
    "DEHAZE_INFERENCE_SCRIPT",
    os.path.join(BASE_DIR, "DehazeFormer", "infer_image.py")
)
# Use the current app interpreter by default. Set DEHAZE_PYTHON only when
# DehazeFormer needs a separate environment on the deployment machine.
DEHAZE_PYTHON = os.getenv("DEHAZE_PYTHON", sys.executable)


def dark_channel(image, radius=7):
    minimum = np.min(image, axis=2)
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (2 * radius + 1, 2 * radius + 1)
    )
    return cv2.erode(minimum, kernel)


def estimate_atmosphere(image, dark):
    height, width = dark.shape
    total = height * width
    count = max(int(total * 0.001), 1)

    flat_dark = dark.reshape(-1)
    flat_image = image.reshape(-1, 3)
    indices = np.argpartition(flat_dark, -count)[-count:]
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
    transmission_estimate = 1 - 0.85 * dark_channel(normalized)
    transmission = cv2.bilateralFilter(
        transmission_estimate.astype(np.float32),
        9,
        0.08,
        9
    )
    transmission = np.clip(transmission, 0.35, 1.0)

    recovered = np.empty_like(original)
    for channel in range(3):
        recovered[:, :, channel] = (
            original[:, :, channel] - atmosphere[channel]
        ) / transmission + atmosphere[channel]

    recovered = np.clip(recovered, 0, 1)

    # Controlled blending helps limit distortion in night scenes.
    result = original * (1 - strength) + recovered * strength
    return np.clip(result * 255, 0, 255).astype(np.uint8)


def enhance_contrast(image):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=1.5,
        tileGridSize=(8, 8)
    )
    enhanced_l = clahe.apply(l_channel)

    result = cv2.merge((enhanced_l, a_channel, b_channel))
    return cv2.cvtColor(result, cv2.COLOR_LAB2BGR)


def _try_dehazeformer(input_path, output_path):
    """Run DehazeFormer when its code and runtime are available.

    Returns the enhanced image array on success, otherwise None so the
    dependency-light OpenCV implementation can be used as a fallback.
    """
    if not os.path.isfile(DEHAZE_SCRIPT):
        logger.info(
            "DehazeFormer is not available; using the OpenCV fallback."
        )
        return None

    temp_path = output_path + ".dehaze_temp.png"

    try:
        command = [
            DEHAZE_PYTHON,
            DEHAZE_SCRIPT,
            "--input", os.path.abspath(input_path),
            "--output", os.path.abspath(temp_path),
        ]

        result = subprocess.run(
            command,
            cwd=os.path.dirname(DEHAZE_SCRIPT),
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )

        if result.returncode != 0:
            logger.warning(
                "DehazeFormer returned %s; using OpenCV fallback. Details: %s",
                result.returncode,
                result.stderr[-1500:],
            )
            return None

        image = cv2.imread(temp_path)
        if image is None:
            logger.warning(
                "DehazeFormer did not produce a readable image; "
                "using OpenCV fallback."
            )
            return None

        return image

    except (OSError, subprocess.SubprocessError) as error:
        logger.warning(
            "DehazeFormer could not run (%s); using OpenCV fallback.",
            error,
        )
        return None

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def enhance_road_image(input_path, output_path):
    """Enhance a road image using DehazeFormer or a portable OpenCV fallback."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError("Input image does not exist.")

    os.makedirs(
        os.path.dirname(os.path.abspath(output_path)),
        exist_ok=True
    )

    model_image = _try_dehazeformer(input_path, output_path)

    if model_image is None:
        # This path works on Windows, Linux and hosted environments without
        # requiring a separately created local virtual environment or weights.
        fallback_result = classical_dehaze_image(
            input_path,
            output_path
        )
        return fallback_result["path"]

    logger.info("Applying dark-channel refinement to DehazeFormer output.")
    refined = apply_dcp(model_image, strength=0.45)
    final_image = enhance_contrast(refined)

    if not cv2.imwrite(output_path, final_image):
        raise RuntimeError("Could not save the enhanced image.")

    return output_path
