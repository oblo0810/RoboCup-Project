import os
import shutil

import matplotlib.pyplot as plt
from PIL import Image
from pathlib import Path

import kagglehub


def print_folder_structure(data_path, indent="", max_files=3, include_files=True):
    """
    Recursively print all folders and subfolders in data_path
    Shows only first 3 files per folder, then "..." if more exist

    Args:
        data_path (str): Path to the directory to explore
        indent (str): Indentation for nested levels
        max_files (int): Maximum number of files to show per folder
        include_files (bool): Whether to include files in the output
    """
    if not os.path.exists(data_path):
        print(f"Path {data_path} does not exist!")
        return

    if not os.path.isdir(data_path):
        print(f"{data_path} is not a directory!")
        return

    print(f"{indent}📁 {os.path.basename(data_path)}/")

    try:
        # Get all items in the directory
        items = os.listdir(data_path)

        # Separate folders and files
        folders = []
        files = []

        for item in items:
            item_path = os.path.join(data_path, item)
            if os.path.isdir(item_path):
                folders.append(item)
            else:
                files.append(item)

        # Print folders first (recursively)
        for folder in sorted(folders):
            folder_path = os.path.join(data_path, folder)
            print_folder_structure(folder_path, indent + "  ", max_files, include_files)

        # Print files (limited to max_files) only if include_files is True
        if include_files:
            files.sort()
            for i, file in enumerate(files):
                if i < max_files:
                    print(f"{indent}  📄 {file}")
                else:
                    print(f"{indent}  ...")
                    break

    except PermissionError:
        print(f"{indent}  ❌ Permission denied")
    except Exception as e:
        print(f"{indent}  ❌ Error: {e}")


def plot_shape_images(data_path, shape, num_images=10, figsize=(20, 2)):
    """
    Plot MNIST images in a 1xN grid

    Args:
        data_path (str): Path to the data directory
        shape (str): The shapes to plot ("circles", "squares", "triangles")
        num_images (int): Number of images to display (default: 10)
        figsize (tuple): Figure size (width, height)
    """
    # Path to the digit training set
    shape_training_path = os.path.join(data_path, f"1/shapes/{shape}")
    print(shape_training_path)

    # Check if path exists
    if not os.path.exists(shape_training_path):
        print(f"Path {shape_training_path} does not exist!")
        return

    # Get a list of all images for this shape
    shape_images = [f for f in os.listdir(shape_training_path) if f.endswith(".png")]

    if len(shape_images) == 0:
        print(f'No images found for shape "{shape}"')
        return

    # Select images to display
    selected_images = shape_images[:num_images]

    # Create a 1xN subplot grid
    fig, axes = plt.subplots(1, num_images, figsize=figsize)

    # Handle case where there's only one image
    if num_images == 1:
        axes = [axes]

    for i, img_name in enumerate(selected_images):
        image_path = os.path.join(shape_training_path, img_name)
        image = Image.open(image_path)

        axes[i].imshow(image, cmap="gray")
        axes[i].set_title(f"{shape}: {img_name}")
        axes[i].axis("off")

    plt.tight_layout()
    plt.show()

    print(f"Displayed {len(selected_images)} {shape} images")


def get_shape_png_paths(data_path: str) -> tuple[list[Path], list[str]]:
    """
    Returns all data samples at a given relative path
    :param data_path: Relative Path to the data directory
    :return: all image paths and labels
    """
    base_path = Path(data_path) / "1" / "shapes"
    image_paths = []
    labels = []

    for shape in ["circles", "squares", "triangles"]:
        shape_path = base_path / shape
        if not Path.exists(shape_path):
            continue
        for img_name in os.listdir(shape_path):
            if img_name.endswith(".png"):
                image_paths.append(shape_path / img_name)
                labels.append(shape)

    return image_paths, labels

    # load dataset. This data is just triangles, squares and circles. We need our own dataset (probably)


def download_data(data_path):
    # Check if data already exists
    if os.path.exists(data_path):
        print(f"Data already exists in {os.path.abspath(data_path)}")
        return

    # Download jpg version of mnist from kaggle
    cache_path = kagglehub.dataset_download("cactus3/basicshapes")

    # Create data directory if it doesn't exist
    os.makedirs(data_path, exist_ok=True)

    # Move downloaded data to our data path
    shutil.move(cache_path, data_path)

    print("Path to dataset files:", os.path.abspath(data_path))
