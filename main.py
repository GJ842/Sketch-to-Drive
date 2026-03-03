import pygame
import sys
import numpy as np

# --- Configuration & Constants ---
WIDTH, HEIGHT = 1000, 800
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Track drawing settings
BRUSH_SIZE = 40

from car import Car
from sensors import Sensors
from data_collector import DataCollector
from model import DriveNet
from train import train_model
import torch
import os

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sketch-to-Drive (AI Navigator)")
    clock = pygame.time.Clock()

    # Track surface to hold the drawn path
    track_surface = pygame.Surface((WIDTH, HEIGHT))
    track_surface.fill(WHITE)
    
    car = Car(WIDTH // 2, HEIGHT // 2)
    sensors = Sensors()
    collector = DataCollector()

    drawing = False
    last_pos = None
    font = pygame.font.SysFont(None, 24)
    
    # --- AI Setup ---
    auto_mode = False
    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    model = DriveNet().to(device)
    model.eval() # Set to evaluation mode
    model_loaded = False
    
    if os.path.exists("drive_net.pth"):
        try:
            model.load_state_dict(torch.load("drive_net.pth", map_location=device))
            model_loaded = True
            print("Successfully loaded trained model: drive_net.pth")
        except Exception as e:
            print(f"Failed to load model: {e}")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # --- Drawing Logic ---
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    drawing = True
                    last_pos = event.pos
                    pygame.draw.circle(track_surface, BLACK, event.pos, BRUSH_SIZE // 2)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    drawing = False
                    last_pos = None

            elif event.type == pygame.MOUSEMOTION:
                if drawing:
                    current_pos = event.pos
                    if last_pos:
                        # Draw a thick line between the last position and current to ensure continuous path
                        pygame.draw.line(track_surface, BLACK, last_pos, current_pos, BRUSH_SIZE)
                        # Draw circles at the joints to make it smooth
                        pygame.draw.circle(track_surface, BLACK, current_pos, BRUSH_SIZE // 2)
                    last_pos = current_pos

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:
                    # Clear canvas
                    track_surface.fill(WHITE)
                elif event.key == pygame.K_r:
                    # Toggle recording
                    if collector.is_recording:
                        collector.stop_recording()
                    else:
                        collector.start_recording()
                elif event.key == pygame.K_a:
                    # Toggle AI Mode
                    if model_loaded:
                        auto_mode = not auto_mode
                        if auto_mode:
                            # Automatically disable recording when AI takes over
                            if collector.is_recording:
                                collector.stop_recording()
                    else:
                        print("Cannot enable Auto Mode: No trained model loaded (drive_net.pth missing)")
                elif event.key == pygame.K_d:
                    # Delete model
                    if os.path.exists("drive_net.pth"):
                        os.remove("drive_net.pth")
                        model_loaded = False
                        auto_mode = False
                        print("Model drive_net.pth deleted.")
                    else:
                        print("No model to delete.")
                elif event.key == pygame.K_t:
                    # Train model from within the app
                    if not collector.is_recording and os.path.exists("training_data.csv"):
                        print("Starting training from Pygame...")
                        
                        # Provide visual feedback before freezing
                        training_text = font.render("Training in progress... Please wait (check terminal)", True, RED)
                        screen.blit(training_text, (WIDTH//2 - 200, HEIGHT//2))
                        pygame.display.flip()
                        
                        try:
                            # Train for 15 epochs (default)
                            train_model("training_data.csv", epochs=15)
                            
                            # Reload the freshly trained model
                            model.load_state_dict(torch.load("drive_net.pth", map_location=device))
                            model_loaded = True
                            print("Successfully trained and loaded new model: drive_net.pth")
                        except Exception as e:
                            print(f"Failed to train or load model: {e}")
                    elif collector.is_recording:
                        print("Cannot train while recording is active. Press 'R' to stop recording first.")
                    else:
                        print("Cannot train: 'training_data.csv' is missing. Record some data first.")

        # --- Logic updates ---
        keys = pygame.key.get_pressed()
        
        # Determine steering input
        steering_input = 0.0
        
        if auto_mode and len(sensors.readings) == 5:
            # AI takes control
            with torch.no_grad():
                # Convert readings to tensor
                input_tensor = torch.tensor([sensors.readings], dtype=torch.float32).to(device)
                # Predict steering
                prediction = model(input_tensor)
                # The output is between -1 and 1
                steering_input = prediction.item()
                
            # Apply AI steering to the car
            # For a simple approach, we'll manually set the car's angle based on the prediction
            # We assume constant forward speed
            car.speed = car.max_speed * 0.8 # Let AI drive at 80% max speed
            car.angle += car.turn_speed * steering_input
            empty_keys = {
                pygame.K_UP: False, 
                pygame.K_DOWN: False, 
                pygame.K_LEFT: False, 
                pygame.K_RIGHT: False
            }
            car.update(empty_keys)
            
        else:
            # Manual control
            if keys[pygame.K_LEFT]:
                steering_input = -1.0
            elif keys[pygame.K_RIGHT]:
                steering_input = 1.0
            car.update(keys)

        sensors.update(car.x, car.y, car.angle, track_surface)
        
        # Record frame if active (only during manual driving)
        if len(sensors.readings) == 5 and not auto_mode:
            collector.record_frame(sensors.readings, steering_input, car.speed)

        # --- Rendering ---
        screen.blit(track_surface, (0, 0))
        car.draw(screen)
        sensors.draw(screen, car.x, car.y)
        
        # --- HUD ---
        mode_str = "AUTO (AI Driving)" if auto_mode else f"MANUAL [Recording: {'ON' if collector.is_recording else 'OFF'}]"
        mode_color = (0, 150, 0) if auto_mode else (RED if collector.is_recording else BLACK)
        
        mode_text = font.render(f"Mode: {mode_str} (Press A/R to toggle)", True, mode_color)
        speed_text = font.render(f"Speed: {abs(car.speed):.1f}/{car.max_speed}", True, BLACK)
        sensor_text = font.render(f"Sensors: {[f'{r:.2f}' for r in sensors.readings]}", True, BLACK)
        
        screen.blit(mode_text, (10, 10))
        screen.blit(speed_text, (10, 35))
        screen.blit(sensor_text, (10, 60))
        
        if not model_loaded:
            warning_text = font.render("Warning: No model found. Train model first to enable Auto.", True, RED)
            screen.blit(warning_text, (10, 85))
        else:
            auto_avail_text = font.render("Auto Mode Ready (Model Loaded)", True, (0, 150, 0))
            screen.blit(auto_avail_text, (10, 85))
            
        controls_text1 = font.render("Controls: Arrows (Drive) | Mouse (Draw track) | C (Clear track)", True, BLACK)
        controls_text2 = font.render("R (Record Data) | T (Train) | A (Toggle Auto) | D (Delete Model)", True, BLACK)
        screen.blit(controls_text1, (10, HEIGHT - 60))
        screen.blit(controls_text2, (10, HEIGHT - 35))
        
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
