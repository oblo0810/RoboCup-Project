import torch
from torch.utils.data import Dataset
from PIL import Image
from visionttt.shape_recogniser.utils import get_shape_png_paths, download_data
from enum import Enum


# Enum for encoding shapes into ints
class ShapeEnum(Enum):
    circles = 0
    squares = 1
    triangles = 2


class ShapeDataset(Dataset):
    def __init__(self, data_path, transforms=None):
        self.data_path = data_path
        self.transforms = transforms or []
        download_data(self.data_path)
        self.image_paths, self.labels = get_shape_png_paths(self.data_path)

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, item):
        img_path = self.image_paths[item]
        label = self.labels[item]
        image = Image.open(img_path)

        data_dict = {"image": image, "label": label}

        for transform in self.transforms:
            data_dict = transform(data_dict)

        return data_dict


def dict_collate_fn(batch):
    keys = batch[0].keys()
    collated_batch = {}
    for key in keys:
        values = [sample[key] for sample in batch]
        collated_batch[key] = torch.stack(values, dim=0)
    return collated_batch
