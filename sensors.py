import pygame
import math

class Sensors:
    def __init__(self):
        # 5 sensors at different angles relative to car's forward direction
        # -60, -30, 0, 30, 60 degrees
        self.angles = [-60, -30, 0, 30, 60]
        self.max_distance = 200
        self.readings = [0.0] * 5  # Normalized from 0.0 (wall) to 1.0 (clear)
        self.endpoints = [(0, 0)] * 5
        self.WHITE = (255, 255, 255)

    def update(self, car_x, car_y, car_angle, track_surface):
        self.readings = []
        self.endpoints = []
        
        for angle_offset in self.angles:
            # Calculate absolute angle for this sensor beam
            ray_angle = math.radians(car_angle + angle_offset)
            
            # Start position from center of car (in a full app, maybe front of car)
            start_x, start_y = car_x, car_y
            
            distance = 0
            hit_wall = False
            
            end_x, end_y = start_x, start_y
            
            # Step out along the ray until we hit 'white' or max distance
            step_size = 5
            
            while not hit_wall and distance < self.max_distance:
                distance += step_size
                
                check_x = int(start_x + math.cos(ray_angle) * distance)
                check_y = int(start_y + math.sin(ray_angle) * distance)
                
                # Check bounds
                if check_x < 0 or check_x >= track_surface.get_width() or \
                   check_y < 0 or check_y >= track_surface.get_height():
                    hit_wall = True
                    break
                    
                # Read pixel color
                color = track_surface.get_at((check_x, check_y))
                
                # If color is close to white, it's a boundary
                if color[0] > 240 and color[1] > 240 and color[2] > 240:
                    hit_wall = True
                else:
                    end_x, end_y = check_x, check_y
            
            # Record endpoint for drawing
            self.endpoints.append((end_x, end_y))
            
            # Calculate final distance safely inside bounds
            actual_distance = math.sqrt((end_x - start_x)**2 + (end_y - start_y)**2)
            
            # Store normalized reading (1.0 = clear, 0.0 = collision)
            normalized_dist = max(0.0, min(1.0, actual_distance / self.max_distance))
            self.readings.append(normalized_dist)

    def draw(self, surface, car_x, car_y):
        start_pos = (int(car_x), int(car_y))
        
        for i, end_pos in enumerate(self.endpoints):
            # Color lines based on distance (red when close, green when far)
            reading = self.readings[i]
            r = int(255 * (1 - reading))
            g = int(255 * reading)
            color = (r, g, 0)
            
            # Draw the ray
            pygame.draw.line(surface, color, start_pos, end_pos, 2)
            
            # Draw a small circle at the intersection point
            pygame.draw.circle(surface, color, (int(end_pos[0]), int(end_pos[1])), 4)
