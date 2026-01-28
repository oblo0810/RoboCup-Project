import numpy as np

from PIL import Image
import cv2


# torch
import torch
import torch.nn as nn
import torch.nn.functional as F

from visionttt.shape_recogniser.dataset import ShapeEnum


class TensorTransform(nn.Module):
    """
    Used to convert images to Torch Tensors and converting the string labels to ints
    """

    def __init__(self):
        super().__init__()

    def forward(self, data: dict):
        """
        Args:
            data (_type_): dict with arbitrary values
        Returns:
            dict with strings and PIL IMages convertet to torch tensors
        """
        new_data = {}
        for k, v in data.items():
            if isinstance(v, str):
                v_int = ShapeEnum[v].value
                new_data[k] = torch.tensor(v_int, dtype=torch.long)
            elif isinstance(v, Image.Image):
                arr = np.array(v)
                t = torch.from_numpy(arr).float() / 255.0
                # if grayscale image, add channel dimension
                if t.dim() == 3:
                    t = t.permute(2, 0, 1)
                elif t.dim() == 2:
                    t = t.unsqueeze(0)
                new_data[k] = t

            else:
                new_data[k] = v

        return new_data


class InvertAndGrayscaleTransform(nn.Module):
    """
    Inverts all colors of an image.
    """

    def __init__(self):
        super().__init__()

    def forward(self, data: dict):
        data["image"] = 1.0 - data["image"]
        data["image"] = data["image"].mean(dim=0, keepdim=True)
        return data


class RobustPreprocessingTransform(nn.Module):
    """
    Handles real-world noise by using adaptive thresholding.
    """

    def __init__(self):
        super().__init__()

    def forward(self, data: dict):
        # 1. Convert to grayscale numpy for CV2 processing
        img_np = (data["image"].mean(dim=0).numpy() * 255).astype(np.uint8)

        # 2. Apply Gaussian Blur to reduce high-frequency noise
        blurred = cv2.GaussianBlur(img_np, (5, 5), 0)

        # 3. Use Otsu's thresholding to separate shape from background
        # This is much stronger than 'image > 0.5'
        _, thresh = cv2.threshold(
            blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )

        # 4. Convert back to torch tensor
        data["image"] = torch.from_numpy(thresh).float().unsqueeze(0) / 255.0
        return data


class CenterTransform(nn.Module):
    """
    Centers the content of the image:
    1. Crops to the bounding box of non-zero pixels.
    2. Resizes the crop to fit within the target size (preserving aspect ratio).
    3. Pads the result to center it in the fixed canvas (e.g., 28x28).
    """

    def __init__(self, target_size=(28, 28), padding_factor=0.8):
        super().__init__()
        self.target_size = target_size
        self.padding_factor = (
            padding_factor  # Content will take up 80% of the image size
        )

    def forward(self, data):
        image = data["image"]
        # Use a small epsilon to catch the thresholded pixels
        mask = image > 0.1

        if not mask.any():
            return data

        spatial_mask = mask.any(dim=0)
        coords = torch.nonzero(spatial_mask)
        y_min, x_min = coords.min(dim=0).values
        y_max, x_max = coords.max(dim=0).values

        cropped = image[:, y_min : y_max + 1, x_min : x_max + 1]

        # --- 2. RESIZE ---
        # We need to resize the crop so it fits nicely in the center
        c, h, w = cropped.shape
        target_h, target_w = self.target_size

        # Define the inner box size (e.g. 20x20 inside 28x28)
        inner_h, inner_w = (
            int(target_h * self.padding_factor),
            int(target_w * self.padding_factor),
        )

        # Calculate scale to fit largest dimension
        scale = min(inner_h / h, inner_w / w)
        new_h, new_w = int(h * scale), int(w * scale)

        # Resize (interpolate expects 4D input: [Batch, Channel, H, W])
        resized = F.interpolate(
            cropped.unsqueeze(0),
            size=(new_h, new_w),
            mode="bilinear",
            align_corners=False,
        ).squeeze(0)

        # --- 3. PAD TO CENTER ---
        pad_h = target_h - new_h
        pad_w = target_w - new_w

        pad_top = pad_h // 2
        pad_bottom = pad_h - pad_top
        pad_left = pad_w // 2
        pad_right = pad_w - pad_left

        # Pad format is (left, right, top, bottom)
        final_image = F.pad(
            resized, (pad_left, pad_right, pad_top, pad_bottom), value=0
        )

        # --- 4. RETURN DICTIONARY ---
        data["image"] = final_image
        return data
