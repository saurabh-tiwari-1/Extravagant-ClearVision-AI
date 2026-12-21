
import cv2
import numpy as np
import os


def dark_channel(image, size=15):
    minimum = np.min(image, axis=2)

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT, (size, size)
    )

    return cv2.erode(minimum, kernel)


def estimate_atmospheric_light(image, dark):
    h, w = dark.shape
    count = max(int(h * w * 0.001), 1)

    flat_dark = dark.reshape(-1)
    flat_image = image.reshape(-1, 3)

    indices = np.argpartition(
        flat_dark, -count
    )[-count:]

    candidates = flat_image[indices]
    brightness = np.sum(candidates, axis=1)

    return candidates[np.argmax(brightness)]


def guided_filter(guide, source, radius=40, eps=1e-3):
    size = (2 * radius + 1, 2 * radius + 1)

    mean_guide = cv2.boxFilter(
        guide, -1, size, normalize=True
    )
    mean_source = cv2.boxFilter(
        source, -1, size, normalize=True
    )

    mean_product = cv2.boxFilter(
        guide * source, -1, size, normalize=True
    )

    covariance = mean_product - mean_guide * mean_source

    mean_squared = cv2.boxFilter(
        guide * guide, -1, size, normalize=True
    )

    variance = mean_squared - mean_guide * mean_guide

    a = covariance / (variance + eps)
    b = mean_source - a * mean_guide

    mean_a = cv2.boxFilter(
        a, -1, size, normalize=True
    )
    mean_b = cv2.boxFilter(
        b, -1, size, normalize=True
    )

    return mean_a * guide + mean_b


def dehaze_image(image_path, output_path):
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Cannot read input image.")

    original_h, original_w = image.shape[:2]

    # Resize large input for efficient processing
    max_dimension = 1600

    if max(original_h, original_w) > max_dimension:
        scale = max_dimension / max(original_h, original_w)

        image = cv2.resize(
            image,
            (
                int(original_w * scale),
                int(original_h * scale)
            ),
            interpolation=cv2.INTER_AREA
        )

    # Convert to float
    img = image.astype(np.float32) / 255.0

    # 1. Dark channel
    dark = dark_channel(img, 15)

    # 2. Atmospheric light
    atmosphere = estimate_atmospheric_light(img, dark)
    atmosphere = np.maximum(atmosphere, 0.1)

    # 3. Transmission estimation
    normalized = img / atmosphere

    transmission = 1 - 0.95 * dark_channel(
        normalized, 15
    )

    # 4. Guided filter refinement
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    transmission = guided_filter(
        gray,
        transmission,
        radius=30,
        eps=1e-3
    )

    transmission = np.clip(transmission, 0.15, 1.0)

    # 5. Recover image
    recovered = (
        img - atmosphere
    ) / transmission[:, :, None] + atmosphere

    recovered = np.clip(recovered, 0, 1)

    result = (recovered * 255).astype(np.uint8)

    # 6. Edge-preserving denoising
    result = cv2.bilateralFilter(
        result,
        d=5,
        sigmaColor=35,
        sigmaSpace=35
    )

    # 7. CLAHE contrast enhancement
    lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)

    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=1.8,
        tileGridSize=(8, 8)
    )

    enhanced_l = clahe.apply(l_channel)

    enhanced = cv2.merge((
        enhanced_l,
        a_channel,
        b_channel
    ))

    result = cv2.cvtColor(
        enhanced, cv2.COLOR_LAB2BGR
    )

    # 8. Sharpening using unsharp mask
    blurred = cv2.GaussianBlur(
        result, (0, 0), 1.2
    )

    result = cv2.addWeighted(
        result, 1.5,
        blurred, -0.5,
        0
    )

    # 9. Upscale longest edge to 2560 pixels
    h, w = result.shape[:2]

    scale = 2560 / max(h, w)

    new_w = int(round(w * scale))
    new_h = int(round(h * scale))

    result = cv2.resize(
        result,
        (new_w, new_h),
        interpolation=cv2.INTER_LANCZOS4
    )

    # 10. Save high-quality JPEG
    os.makedirs(
        os.path.dirname(output_path) or ".",
        exist_ok=True
    )

    success = cv2.imwrite(
        output_path,
        result,
        [cv2.IMWRITE_JPEG_QUALITY, 95]
    )

    if not success:
        raise ValueError("Could not save enhanced image.")

    return {
        "path": output_path,
        "width": new_w,
        "height": new_h,
        "upscale_method": "Lanczos4",
        "enhancement": "DCP + CLAHE + Sharpening"
    }


if __name__ == "__main__":

    input_path = input(
        "Enter foggy image path: "
    ).strip().strip('"')

    output_path = "uploads/clear_road_2k.jpg"

    try:
        result = dehaze_image(input_path, output_path)

        print("\nImage enhancement successful!")
        print("Output:", result["path"])
        print("Resolution:",
              result["width"], "x", result["height"])
        print("Upscaling:", result["upscale_method"])
        print("Enhancement:", result["enhancement"])

    except Exception as error:
        print("Error:", error)
