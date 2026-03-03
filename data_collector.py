import csv
import time
import os

class DataCollector:
    def __init__(self, filename="training_data.csv"):
        self.filename = filename
        self.is_recording = False
        self.data = []
        
        # Create file if it doesn't exist and write headers
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["timestamp", "s1", "s2", "s3", "s4", "s5", "steering", "speed"])

    def start_recording(self):
        self.is_recording = True
        print("Started recording data...")

    def stop_recording(self):
        self.is_recording = False
        print("Stopped recording data.")
        self.save_data()

    def record_frame(self, readings, steering, speed):
        """
        readings: List of 5 floats (sensor values 0.0 to 1.0)
        steering: Float representing the applied steering (-1.0 to 1.0 or similar)
        speed: Float representing the current car speed
        """
        if self.is_recording:
            # Only record if we're actually moving and have readings
            if len(readings) == 5 and abs(speed) > 0.1:
                row = [time.time()] + readings + [steering, speed]
                self.data.append(row)

    def save_data(self):
        if len(self.data) > 0:
            with open(self.filename, mode='a', newline='') as file:
                writer = csv.writer(file)
                writer.writerows(self.data)
            print(f"Saved {len(self.data)} rows to {self.filename}.")
            self.data = [] # Clear buffer after saving
