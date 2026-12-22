
import argparse
import os
import cv2
import torch
import torch.nn.functional as F
import numpy as np

from pathlib import Path
from collections import OrderedDict
from models import dehazeformer_s


# Keep CPU usage controlled on Render
CPU_THREADS = min(os.cpu_count() or 1, 4)
torch.set_num_threads(CPU_THREADS)
torch.set_num_interop_threads(1)
cv2.setNumThreads(2)

# Maximum image dimension during model inference
MAX_SIDE = 1280


def load_model(checkpoint_path, device):
    print("Loading DehazeFormer-S Outdoor...", flush=True)

    model = dehazeformer_s()

    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=True
    )

    state_dict = checkpoint["state_dict"]

    new_state_dict = OrderedDict()

    for key, value in state_dict.items():
        new_key = key.replace("module.", "", 1)
        new_state_dict[new_key] = value

    model.load_state_dict(new_state_dict, strict=True)
    model.to(device)
    model.eval()

    print("Model loaded successfully!", flush=True)
    return model


def enhance_image(model, input_path, output_path, device):

    image = cv2.imread(str(input_path))

    if image is None:
        raise ValueError(f"Cannot read image: {input_path}")

    original_height, original_width = image.shape[:2]

    print(
        f"Original dimensions: {original_width} x {original_height}",
        flush=True
    )

    # Reduce processing resolution when image is very large.
    scale = min(1.0, MAX_SIDE / max(original_width, original_height))

    if scale < 1.0:
        new_width = max(32, int(original_width * scale))
        new_height = max(32, int(original_height * scale))

        image = cv2.resize(
            image,
            (new_width, new_height),
            interpolation=cv2.INTER_AREA
        )

    print(
        f"Processing dimensions: {image.shape[1]} x {image.shape[0]}",
        flush=True
    )

    # BGR to RGB
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Normalize to [-1, 1]
    image = image.astype(np.float32) / 255.0
    image = image * 2.0 - 1.0

    tensor = torch.from_numpy(
        np.ascontiguousarray(image.transpose(2, 0, 1))
    ).unsqueeze(0).to(device)

    # Pad dimensions to multiples of 32
    _, _, height, width = tensor.shape

    pad_height = (32 - height % 32) % 32
    pad_width = (32 - width % 32) % 32

    if pad_height or pad_width:
        tensor = F.pad(
            tensor,
            (0, pad_width, 0, pad_height),
            mode="reflect"
        )

    print("Running DehazeFormer inference...", flush=True)

    with torch.inference_mode():
        output = model(tensor)

    output = output[:, :, :height, :width]
    output = output.clamp(-1.0, 1.0)
    output = (output + 1.0) / 2.0

    result = output.squeeze(0).cpu().numpy()
    result = np.transpose(result, (1, 2, 0))

    result = np.clip(
        np.round(result * 255.0),
        0,
        255
    ).astype(np.uint8)

    # RGB to BGR
    result = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)

    # Restore original image dimensions
    if result.shape[:2] != (original_height, original_width):
        result = cv2.resize(
            result,
            (original_width, original_height),
            interpolation=cv2.INTER_CUBIC
        )

    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not cv2.imwrite(str(output_path), result):
        raise RuntimeError("Failed to save enhanced image.")

    print("Dehazing completed!", flush=True)
    print("Saved:", output_path, flush=True)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent

    checkpoint = (
        base_dir
        / "save_models"
        / "outdoor"
        / "dehazeformer-s.pth"
    )

    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve()

    if not input_path.exists():
        raise FileNotFoundError(input_path)

    if not checkpoint.exists():
        raise FileNotFoundError(checkpoint)

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    print("Device:", device, flush=True)
    print("CPU threads:", CPU_THREADS, flush=True)

    model = load_model(checkpoint, device)

    enhance_image(
        model,
        input_path,
        output_path,
        device
    )


if __name__ == "__main__":
    main()
