import pygame
import math

class Car:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0  # 0 is pointing right; measured in degrees
        self.speed = 0
        self.max_speed = 5
        self.acceleration = 0.2
        self.friction = 0.05
        self.turn_speed = 4
        
        # Car dimensions
        self.width = 40
        self.length = 20
        
        # Color
        self.color = (200, 50, 50)

    def draw(self, surface):
        # Create a rectangle representing the car
        car_rect = pygame.Surface((self.width, self.length), pygame.SRCALPHA)
        car_rect.fill(self.color)
        
        # Rotate the car image
        # Note: Pygame rotates counter-clockwise for positive angles, but our math expects 
        # standard 2D rotation. We rotate by -self.angle.
        rotated_car = pygame.transform.rotate(car_rect, -self.angle)
        
        # Get the new rect to draw at the correct center point
        rect = rotated_car.get_rect(center=(self.x, self.y))
        
        surface.blit(rotated_car, rect.topleft)
        
        # Draw a small indicator for the front of the car
        front_x = self.x + math.cos(math.radians(self.angle)) * (self.width / 2)
        front_y = self.y + math.sin(math.radians(self.angle)) * (self.width / 2)
        pygame.draw.circle(surface, (0, 0, 0), (int(front_x), int(front_y)), 3)

    def update(self, keys):
        # Movement logic
        if keys[pygame.K_UP]:
            self.speed += self.acceleration
        elif keys[pygame.K_DOWN]:
            self.speed -= self.acceleration
        else:
            # Apply friction
            if self.speed > 0:
                self.speed -= self.friction
            elif self.speed < 0:
                self.speed += self.friction
                
            # Stop completely if near zero
            if abs(self.speed) < self.friction:
                self.speed = 0

        # Cap speed
        self.speed = max(min(self.speed, self.max_speed), -self.max_speed / 2)
        
        # Rotation logic (only allow turning when moving)
        if self.speed != 0:
            turn_mod = 1 if self.speed > 0 else -1
            if keys[pygame.K_LEFT]:
                self.angle -= self.turn_speed * turn_mod
            if keys[pygame.K_RIGHT]:
                self.angle += self.turn_speed * turn_mod

        # Update position based on angle and speed
        rad = math.radians(self.angle)
        self.x += math.cos(rad) * self.speed
        self.y += math.sin(rad) * self.speed
