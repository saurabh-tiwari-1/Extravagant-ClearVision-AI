
import argparse
import cv2
import torch
import torch.nn.functional as F
import numpy as np

from pathlib import Path
from collections import OrderedDict
from models import dehazeformer_s


def load_model(checkpoint_path, device):
    print("Loading DehazeFormer-S Outdoor...")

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

    print("Model loaded successfully!")
    return model


def enhance_image(model, input_path, output_path, device):

    image = cv2.imread(str(input_path))

    if image is None:
        raise ValueError(f"Cannot read image: {input_path}")

    original_height, original_width = image.shape[:2]

    print("Original dimensions:", original_width, "x", original_height)

    # BGR to RGB
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Normalize to [-1, 1]
    image = image.astype(np.float32) / 255.0
    image = image * 2.0 - 1.0

    tensor = torch.from_numpy(
        np.ascontiguousarray(image.transpose(2, 0, 1))
    ).unsqueeze(0).to(device)

    # Pad to multiples of 32
    _, _, height, width = tensor.shape

    pad_height = (32 - height % 32) % 32
    pad_width = (32 - width % 32) % 32

    if pad_height or pad_width:
        tensor = F.pad(
            tensor,
            (0, pad_width, 0, pad_height),
            mode="reflect"
        )

    print("Padded dimensions:", tensor.shape[3], "x", tensor.shape[2])

    print("Running DehazeFormer inference...")

    with torch.inference_mode():
        output = model(tensor)

    # Remove padded regions
    output = output[:, :, :height, :width]

    # Convert [-1, 1] to [0, 1]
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

    # Save output
    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    success = cv2.imwrite(str(output_path), result)

    if not success:
        raise RuntimeError("Failed to save enhanced image.")

    print("Dehazing completed!")
    print("Output dimensions:", result.shape[1], "x", result.shape[0])
    print("Saved:", output_path)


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

    print("Device:", device)

    model = load_model(checkpoint, device)

    enhance_image(
        model,
        input_path,
        output_path,
        device
    )


if __name__ == "__main__":
    main()
