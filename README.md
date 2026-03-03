# Sketch-to-Drive (AI Navigator)

An interactive Machine Learning application where users can draw "unseen" custom track environments, and an AI agent learns to navigate them in real-time. This project bridges Computer Vision and Autonomous Control Systems using Pygame and PyTorch.

## Features
- **Interactive Canvas**: Use your mouse to draw a complete track loop. Press `C` to clear the canvas and redraw.
- **Virtual Sensor Array**: A top-down car model emits 5 ray-casting "proximity sensors" that detect track boundaries.
- **Behavioral Cloning**: Drive the car manually to train the AI! A data collection script logs sensor readings vs. human steering inputs.
- **Neural Network Control**: A 3-layer Feedforward Neural Network learns from the collected data to autonomously drive on any drawn track.

## Installation

This project requires **Python 3.10+**. 

1. Clone or download the repository.
2. Navigate to the project directory:
   ```bash
   cd Sketch_to_Drive
   ```
3. Create a virtual environment and install the dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## How to Use

### 1. The Real-Time Simulation
Launch the Pygame interface:
```bash
python main.py
```
- **Mouse**: Click and drag to draw a continuous track.
- **Arrow Keys**: Manually drive the car (Up to accelerate, Left/Right to steer).
- **C**: Clear the canvas.

### 2. Training the AI
You must gather driving data before the AI can take over.

1. In the simulation, build a track.
2. Press **`R`** to toggle **Data Recording ON** (check the top-left HUD).
3. Drive the car carefully around the track. Try to gather 1,000+ frames (about 1-2 minutes of smooth driving).
4. Press **`R`** again to toggle **Data Recording OFF**. This saves a `training_data.csv` file.

### 3. Build the Brain
There are two ways to train the model:
**Method A (In-App)**: Press **`T`** while in the simulation to freeze the viewport and train the model for 15 epochs.
**Method B (Terminal)**: In a new terminal (with the virtual environment activated), run the training script:
```bash
python train.py --epochs 15
```
Both methods use PyTorch to learn your driving behavior and output a `drive_net.pth` model weights file.

### 4. Engage Auto Mode
Return to the running simulation (`python main.py`). 
Press **`A`** to engage **AUTO Mode**. The PyTorch model will now read the live 5-sensor array and assume control of the steering wheel! To truly test the AI, clear the canvas (`C`) and draw a shape it has never seen before! 

*Note: You can press **`D`** at any time to delete the loaded model and reset.*

## Tech Stack
- **Python** (Core language)
- **Pygame** (2D Visualization, Kinematics, and GUI)
- **PyTorch** (Deep Learning framework for Behavioral Cloning)
- **Pandas / NumPy** (Data processing and vector math)
