import torch
import torchvision
import timm

print("PyTorch:", torch.__version__)
print("TorchVision:", torchvision.__version__)
print("timm:", timm.__version__)
print("CUDA:", torch.cuda.is_available())