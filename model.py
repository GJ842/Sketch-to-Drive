import torch
import torch.nn as nn

class DriveNet(nn.Module):
    def __init__(self, input_size=5, hidden_size=32, output_size=1):
        super(DriveNet, self).__init__()
        
        # 3-layer Feedforward Neural Network
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu1 = nn.ReLU()
        
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.relu2 = nn.ReLU()
        
        # Output is a single continuous value for steering (-1.0 to 1.0)
        self.fc3 = nn.Linear(hidden_size, output_size)
        self.tanh = nn.Tanh() # squash output to [-1, 1] range

    def forward(self, x):
        x = self.fc1(x)
        x = self.relu1(x)
        
        x = self.fc2(x)
        x = self.relu2(x)
        
        x = self.fc3(x)
        x = self.tanh(x)
        
        return x
