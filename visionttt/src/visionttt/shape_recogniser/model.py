from typing import Union
from PIL import Image

import torch
import torch.nn as nn

from pathlib import Path

from visionttt.shape_recogniser.transforms import TensorTransform, CenterTransform
from visionttt.shape_recogniser.dataset import ShapeEnum


class ShapeCNN(nn.Module):
    def __init__(self, num_classes=3):
        super().__init__()

        # Convolutional feature extractor
        self.features = nn.Sequential(
            # Input: (B, 1, 14, 14)
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),  # (B, 16, 7, 7)
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),  # (B, 32, 3, 3)
        )

        # Classifier head
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d((3, 3)),
            nn.Flatten(),
            nn.Linear(32 * 3 * 3, 128),
            nn.ReLU(),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        x = self.features(x)
        x = self.classifier(x)
        return x


def classify_image(
    input_image: Union[Path, Image.Image],
    model_path: Path = "model/shape_cnn.pth",
    device: str = None,
) -> ShapeEnum:
    """
    Classifies an image of a shape. Returns an integer from ShapeEnum regarding the shape. Currently it is
    0 -> circle
    1 -> square
    2 -> triangle

    Args:
        input_image (Union[Path, Image.Image]): Path to the image or Image.Image file
        model_path (Path, optional): Path to the model. Defaults to "models/shape_cnn.pth".
        device (str, optional): Name of the device (e.g. "cuda"). If not set it will be set automatically between "cuda" and "cpu".

    Returns:
        ShapeEnum: _description_
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    elif isinstance(device, str):
        device = torch.device(device)

    # 2. Load Model
    model = ShapeCNN(num_classes=3)
    # Ensure model_path is handled correctly relative to project root
    state_dict = torch.load(model_path, map_location=device)
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    # 3. Load and Preprocess Image
    # Standardize image to Grayscale (L) as expected by ShapeCNN
    if isinstance(input_image, (str, Path)):
        image = Image.open(input_image).convert("L")
    else:
        image = input_image.convert("L")
    data = {"image": image}

    transforms = [
        TensorTransform(),
        # RobustPreprocessingTransform(),
        CenterTransform(),
    ]

    for t in transforms:
        data = t(data)

    # Add batch dimension (B, C, H, W)
    x = data["image"].unsqueeze(0).to(device)

    # 4. Inference
    with torch.no_grad():
        logits = model(x)
        pred = logits.argmax(dim=1).item()

    return pred
