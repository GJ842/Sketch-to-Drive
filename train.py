import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import os
from model import DriveNet

class DrivingDataset(Dataset):
    def __init__(self, csv_file):
        """
        Features (X): 5 sensor readings
        Labels (y): 1 steering value
        """
        self.data_frame = pd.read_csv(csv_file)
        
        # Columns: timestamp,s1,s2,s3,s4,s5,steering,speed
        # Extract features (s1 to s5)
        self.X = self.data_frame.iloc[:, 1:6].values.astype(np.float32)
        
        # Extract label (steering)
        self.y = self.data_frame.iloc[:, 6].values.astype(np.float32).reshape(-1, 1)

    def __len__(self):
        return len(self.data_frame)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

def train_model(data_file="training_data.csv", epochs=10, batch_size=32, learning_rate=0.001):
    if not os.path.exists(data_file):
        print(f"Error: Training file '{data_file}' not found.")
        print("Please run the app and press 'R' to record some driving data first.")
        return

    print(f"Loading data from {data_file}...")
    dataset = DrivingDataset(data_file)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    print(f"Loaded {len(dataset)} samples.")
    
    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    model = DriveNet().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    print(f"Starting training for {epochs} epochs...")
    
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        
        for inputs, targets in dataloader:
            inputs, targets = inputs.to(device), targets.to(device)
            
            # Zero the parameter gradients
            optimizer.zero_grad()
            
            # Forward pass
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            
            # Backward and optimize
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            
        print(f'Epoch [{epoch+1}/{epochs}], Loss: {running_loss/len(dataloader):.4f}')
        
    # Save the model
    model_path = "drive_net.pth"
    torch.save(model.state_dict(), model_path)
    print(f"Training complete. Model saved to {model_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Train the Autonomous Driving Model')
    parser.add_argument('--epochs', type=int, default=10, help='number of epochs to train')
    parser.add_argument('--data', type=str, default='training_data.csv', help='path to training data csv')
    args = parser.parse_args()
    
    train_model(data_file=args.data, epochs=args.epochs)
