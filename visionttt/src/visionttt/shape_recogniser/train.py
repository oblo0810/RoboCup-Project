import argparse
from pathlib import Path
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from tqdm import tqdm

from visionttt.shape_recogniser.model import ShapeCNN
from visionttt.shape_recogniser.dataset import ShapeDataset, dict_collate_fn
from visionttt.shape_recogniser.transforms import (
    TensorTransform,
    RobustPreprocessingTransform,
    CenterTransform,
)


def train(args):
    # 1. Setup Paths
    data_path = Path(args.data_dir).resolve()
    model_dir = Path(args.model_dir).resolve()
    model_dir.mkdir(exist_ok=True)

    # 2. Data Preparation
    transforms = [
        TensorTransform(),
        RobustPreprocessingTransform(),
        CenterTransform(),
    ]
    dataset = ShapeDataset(data_path=data_path, transforms=transforms)

    dataloader = DataLoader(
        dataset=dataset,
        batch_size=args.batch_size,
        shuffle=True,
        collate_fn=dict_collate_fn,
    )

    # 3. Model, Optimizer, Loss
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = ShapeCNN(num_classes=3).to(device)
    optimizer = optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.CrossEntropyLoss()

    # 4. Training Loop
    print(f"Starting training on {device} for {args.epochs} epochs...")
    for epoch in range(args.epochs):
        model.train()
        epoch_loss = 0.0

        progress_bar = tqdm(dataloader, desc=f"Epoch {epoch + 1}/{args.epochs}")
        for batch in progress_bar:
            images = batch["image"].to(device)
            labels = batch["label"].to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = loss_fn(outputs, labels)

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()

            epoch_loss += loss.item()
            progress_bar.set_postfix(loss=loss.item())

        avg_loss = epoch_loss / len(dataloader)
        print(f"Average Loss: {avg_loss:.4f}")

    # 5. Save Model
    save_path = model_dir / "shape_cnn.pth"
    torch.save(model.state_dict(), save_path)
    print(f"Model saved to {save_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Shape Recognizer CNN")
    parser.add_argument(
        "--data_dir", type=str, default="data", help="Path to data directory"
    )
    parser.add_argument(
        "--model_dir", type=str, default="model", help="Path to model directory"
    )
    parser.add_argument(
        "--batch_size", type=int, default=128, help="Training batch size"
    )
    parser.add_argument(
        "--epochs", type=int, default=10, help="Number of training epochs"
    )
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")

    args = parser.parse_args()
    train(args)
