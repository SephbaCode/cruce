import pygame
import time
import random
from config import *

class Vehicle:
    def __init__(self, x, y, direction, turn_intention='STRAIGHT'):
        self.x = x
        self.y = y
        self.direction = direction  # 'N', 'S', 'E', 'W'
        self.turn_intention = turn_intention # 'STRAIGHT', 'LEFT', 'RIGHT'
        self.speed = VEHICLE_SPEED
        self.stopped = False
        self.rect = pygame.Rect(x, y, VEHICLE_WIDTH, VEHICLE_HEIGHT)
        self.update_rect_size()
        self.has_turned = False

    def update_rect_size(self):
        if self.direction in ['E', 'W']:
             self.rect = pygame.Rect(self.x, self.y, VEHICLE_HEIGHT, VEHICLE_WIDTH)
        else:
             self.rect = pygame.Rect(self.x, self.y, VEHICLE_WIDTH, VEHICLE_HEIGHT)

    def check_safe_distance(self, vehicles):
        # Simple lookahead
        safe_distance = 40
        for v in vehicles:
            if v is self: continue
            
            dist = 10000
            if self.direction == 'N':
                if v.direction == 'N' and v.y < self.y and abs(v.x - self.x) < 20:
                    dist = self.y - (v.y + v.rect.height)
            elif self.direction == 'S':
                if v.direction == 'S' and v.y > self.y and abs(v.x - self.x) < 20:
                    dist = v.y - (self.y + self.rect.height)
            elif self.direction == 'E':
                if v.direction == 'E' and v.x > self.x and abs(v.y - self.y) < 20:
                    dist = v.x - (self.x + self.rect.width)
            elif self.direction == 'W':
                if v.direction == 'W' and v.x < self.x and abs(v.y - self.y) < 20:
                    dist = self.x - (v.x + v.rect.width)
            
            if dist < safe_distance:
                return False # Not safe
        return True

    def move(self):
        if not self.stopped:
            # Turning Logic (RHT)
            if not self.has_turned:
                # South to North (Right Lane)
                if self.direction == 'N':
                    if self.turn_intention == 'LEFT' and self.y < CENTER_Y - LANE_WIDTH//2:
                        self.direction = 'W'
                        self.x = CENTER_X + LANE_WIDTH//2 
                        self.y = CENTER_Y - LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()
                    elif self.turn_intention == 'RIGHT' and self.y < CENTER_Y + ROAD_WIDTH//2 - 10:
                        self.direction = 'E'
                        self.x = CENTER_X + LANE_WIDTH//2 
                        self.y = CENTER_Y + LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()

                # North to South (Left Lane)
                elif self.direction == 'S':
                    if self.turn_intention == 'LEFT' and self.y > CENTER_Y + LANE_WIDTH//2:
                        self.direction = 'E'
                        self.x = CENTER_X - LANE_WIDTH//2 
                        self.y = CENTER_Y + LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()
                    elif self.turn_intention == 'RIGHT' and self.y > CENTER_Y - ROAD_WIDTH//2 + 10:
                        self.direction = 'W'
                        self.x = CENTER_X - LANE_WIDTH//2 
                        self.y = CENTER_Y - LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()

                # West to East (Bottom Lane)
                elif self.direction == 'E':
                    if self.turn_intention == 'LEFT' and self.x > CENTER_X + LANE_WIDTH//2:
                        self.direction = 'N'
                        self.x = CENTER_X + LANE_WIDTH//2 
                        self.y = CENTER_Y + LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()
                    elif self.turn_intention == 'RIGHT' and self.x > CENTER_X - ROAD_WIDTH//2 + 10:
                        self.direction = 'S'
                        self.x = CENTER_X - LANE_WIDTH//2 
                        self.y = CENTER_Y + LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()

                # East to West (Top Lane)
                elif self.direction == 'W':
                    if self.turn_intention == 'LEFT' and self.x < CENTER_X - LANE_WIDTH//2:
                        self.direction = 'S'
                        self.x = CENTER_X - LANE_WIDTH//2 
                        self.y = CENTER_Y - LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()
                    elif self.turn_intention == 'RIGHT' and self.x < CENTER_X + ROAD_WIDTH//2 - 10:
                        self.direction = 'N'
                        self.x = CENTER_X + LANE_WIDTH//2 
                        self.y = CENTER_Y - LANE_WIDTH//2 
                        self.has_turned = True
                        self.update_rect_size()

            # Movement
            if self.direction == 'N':
                self.y -= self.speed
            elif self.direction == 'S':
                self.y += self.speed
            elif self.direction == 'E':
                self.x += self.speed
            elif self.direction == 'W':
                self.x -= self.speed
            
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)

    def draw(self, screen):
        color = BLUE
        if self.turn_intention == 'LEFT': color = (100, 100, 255) 
        if self.turn_intention == 'RIGHT': color = (0, 0, 150) 
        pygame.draw.rect(screen, color, self.rect)

class TrafficLightAgent:
    def __init__(self, x, y, orientation):
        self.x = x
        self.y = y
        self.orientation = orientation # 'Vertical' or 'Horizontal'
        self.state = RED
        self.rect = pygame.Rect(x, y, 20, 60) if orientation == 'Vertical' else pygame.Rect(x, y, 60, 20)

    def set_state(self, state):
        self.state = state

    def draw(self, screen):
        # Draw housing
        pygame.draw.rect(screen, BLACK, self.rect) # Black housing
        
        # Draw lights
        colors = [RED, YELLOW, GREEN]
        positions = []
        if self.orientation == 'Vertical':
            positions = [(self.x + 10, self.y + 10), (self.x + 10, self.y + 30), (self.x + 10, self.y + 50)]
        else:
            positions = [(self.x + 10, self.y + 10), (self.x + 30, self.y + 10), (self.x + 50, self.y + 10)]
            
        for i, color in enumerate(colors):
            active = (self.state == color)
            draw_color = color if active else (50, 50, 50) # Dim if inactive
            pygame.draw.circle(screen, draw_color, positions[i], 8)

class PedestrianLightAgent:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = RED 
    
    def set_state(self, state):
        self.state = state
        
    def draw(self, screen):
        # Draw housing
        pygame.draw.rect(screen, BLACK, (self.x - 10, self.y - 20, 20, 40))
        
        # Draw lights
        red_color = RED if self.state == RED else (50, 0, 0)
        green_color = GREEN if self.state == GREEN else (0, 50, 0)
        
        pygame.draw.circle(screen, red_color, (self.x, self.y - 10), 6)
        pygame.draw.circle(screen, green_color, (self.x, self.y + 10), 6)

class CentralControlAgent:
    def __init__(self, vertical_lights, horizontal_lights, pedestrian_lights):
        self.vertical_lights = vertical_lights
        self.horizontal_lights = horizontal_lights
        self.pedestrian_lights = pedestrian_lights
        
        self.mode = "ROTARY" 
        self.state = "V_GREEN"
        self.timer = 0
        self.last_switch_time = time.time()
        self.pedestrian_request = False

    def request_pedestrian_crossing(self):
        if self.mode == "MAS":
            self.pedestrian_request = True
            print("Pedestrian Request Received!")

    def update(self):
        current_time = time.time()
        elapsed = current_time - self.last_switch_time

        if self.state == "V_GREEN":
            for l in self.vertical_lights: l.set_state(GREEN)
            for l in self.horizontal_lights: l.set_state(RED)
            for l in self.pedestrian_lights: l.set_state(RED)
            
            if self.pedestrian_request and elapsed > 2: 
                 self.state = "V_YELLOW"
                 self.last_switch_time = current_time
            elif elapsed > GREEN_DURATION:
                self.state = "V_YELLOW"
                self.last_switch_time = current_time

        elif self.state == "V_YELLOW":
            for l in self.vertical_lights: l.set_state(YELLOW)
            if elapsed > YELLOW_DURATION:
                self.state = "ALL_RED_1"
                self.last_switch_time = current_time

        elif self.state == "ALL_RED_1":
            for l in self.vertical_lights: l.set_state(RED)
            for l in self.horizontal_lights: l.set_state(RED)
            
            if elapsed > ALL_RED_DURATION:
                if self.pedestrian_request:
                    self.state = "PED_GREEN"
                else:
                    self.state = "H_GREEN"
                self.last_switch_time = current_time

        elif self.state == "H_GREEN":
            for l in self.horizontal_lights: l.set_state(GREEN)
            for l in self.vertical_lights: l.set_state(RED)
            
            if self.pedestrian_request and elapsed > 2:
                 self.state = "H_YELLOW"
                 self.last_switch_time = current_time
            elif elapsed > GREEN_DURATION:
                self.state = "H_YELLOW"
                self.last_switch_time = current_time

        elif self.state == "H_YELLOW":
            for l in self.horizontal_lights: l.set_state(YELLOW)
            if elapsed > YELLOW_DURATION:
                self.state = "ALL_RED_2"
                self.last_switch_time = current_time
        
        elif self.state == "ALL_RED_2":
            for l in self.horizontal_lights: l.set_state(RED)
            for l in self.vertical_lights: l.set_state(RED)
            
            if elapsed > ALL_RED_DURATION:
                if self.pedestrian_request:
                    self.state = "PED_GREEN"
                else:
                    self.state = "V_GREEN"
                self.last_switch_time = current_time

        elif self.state == "PED_GREEN":
            for l in self.pedestrian_lights: l.set_state(GREEN)
            for l in self.vertical_lights: l.set_state(RED)
            for l in self.horizontal_lights: l.set_state(RED)
            
            if elapsed > PEDESTRIAN_GREEN_DURATION:
                self.state = "PED_CLEAR" 
                self.last_switch_time = current_time
                self.pedestrian_request = False 

        elif self.state == "PED_CLEAR":
             for l in self.pedestrian_lights: l.set_state(RED)
             if elapsed > ALL_RED_DURATION:
                 self.state = "V_GREEN" 
                 self.last_switch_time = current_time

class Pedestrian:
    def __init__(self, start_pos, end_pos, light_pair):
        self.x, self.y = start_pos
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.target_pos = end_pos
        self.light_pair = light_pair # List of 2 lights controlling this crossing
        self.waiting = True
        self.crossing = False
        self.speed = PEDESTRIAN_SPEED
        self.radius = PEDESTRIAN_RADIUS
        self.color = MAGENTA

    def update(self):
        # Check lights
        can_cross = False
        for light in self.light_pair:
            if light.state == GREEN:
                can_cross = True
                break
        
        if can_cross and self.waiting:
            self.waiting = False
            self.crossing = True
        
        if self.crossing:
            # Move towards target
            dx = self.target_pos[0] - self.x
            dy = self.target_pos[1] - self.y
            dist = (dx**2 + dy**2)**0.5
            
            if dist > self.speed:
                self.x += (dx/dist) * self.speed
                self.y += (dy/dist) * self.speed
            else:
                self.x, self.y = self.target_pos
                self.crossing = False
                self.waiting = True
                # Swap start/end to cross back next time
                self.start_pos, self.end_pos = self.end_pos, self.start_pos
                self.target_pos = self.end_pos

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
