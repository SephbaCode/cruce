import pygame
import sys
import random
from config import *
from environment import Environment
from agents import Vehicle, TrafficLightAgent, PedestrianLightAgent, CentralControlAgent, Pedestrian

class Simulation:
    def __init__(self, mode="ROTARY"):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("MAS Traffic Light Simulation")
        self.clock = pygame.time.Clock()
        self.mode = mode
        
        self.environment = Environment(self.screen)
        
        # Initialize Agents
        self.init_agents()

    def init_agents(self):
        # Traffic Lights (4 Corners)
        # Top-Left Corner (Facing South) - Controls Southbound (Left Lane)
        self.tl_nw = TrafficLightAgent(CENTER_X - ROAD_WIDTH//2 - 30, CENTER_Y - ROAD_WIDTH//2 - 70, 'Vertical')
        # Bottom-Right Corner (Facing North) - Controls Northbound (Right Lane)
        self.tl_se = TrafficLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y + ROAD_WIDTH//2 + 10, 'Vertical')
        
        # Top-Right Corner (Facing West) - Controls Westbound (Top Lane)
        self.tl_ne = TrafficLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y - ROAD_WIDTH//2 - 30, 'Horizontal')
        # Bottom-Left Corner (Facing East) - Controls Eastbound (Bottom Lane)
        self.tl_sw = TrafficLightAgent(CENTER_X - ROAD_WIDTH//2 - 70, CENTER_Y + ROAD_WIDTH//2 + 10, 'Horizontal')
        
        self.vertical_lights = [self.tl_nw, self.tl_se]
        self.horizontal_lights = [self.tl_ne, self.tl_sw]
        
        # Pedestrian Lights (2 per crossing -> 8 total)
        # North Crossing (NW - NE)
        self.pl_n_1 = PedestrianLightAgent(CENTER_X - ROAD_WIDTH//2 - 10, CENTER_Y - ROAD_WIDTH//2 - 10)
        self.pl_n_2 = PedestrianLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y - ROAD_WIDTH//2 - 10)
        
        # South Crossing (SW - SE)
        self.pl_s_1 = PedestrianLightAgent(CENTER_X - ROAD_WIDTH//2 - 10, CENTER_Y + ROAD_WIDTH//2 + 10)
        self.pl_s_2 = PedestrianLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y + ROAD_WIDTH//2 + 10)
        
        # West Crossing (NW - SW)
        self.pl_w_1 = PedestrianLightAgent(CENTER_X - ROAD_WIDTH//2 - 10, CENTER_Y - ROAD_WIDTH//2 - 10)
        self.pl_w_2 = PedestrianLightAgent(CENTER_X - ROAD_WIDTH//2 - 10, CENTER_Y + ROAD_WIDTH//2 + 10)
        
        # East Crossing (NE - SE)
        self.pl_e_1 = PedestrianLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y - ROAD_WIDTH//2 - 10)
        self.pl_e_2 = PedestrianLightAgent(CENTER_X + ROAD_WIDTH//2 + 10, CENTER_Y + ROAD_WIDTH//2 + 10)
        
        self.pedestrian_lights = [self.pl_n_1, self.pl_n_2, self.pl_s_1, self.pl_s_2, 
                                  self.pl_w_1, self.pl_w_2, self.pl_e_1, self.pl_e_2]
        
        # Central Control
        self.central_control = CentralControlAgent(self.vertical_lights, self.horizontal_lights, self.pedestrian_lights)
        self.central_control.mode = self.mode
        
        # Vehicles
        self.vehicles = []
        self.spawn_vehicle('N')
        self.spawn_vehicle('E')
        
        # Pedestrians
        self.pedestrians = []
        # Add a pedestrian at North Crossing (Left side)
        self.pedestrians.append(Pedestrian(
            (CENTER_X - ROAD_WIDTH//2 - 20, CENTER_Y - ROAD_WIDTH//2 - 30), # Start
            (CENTER_X + ROAD_WIDTH//2 + 20, CENTER_Y - ROAD_WIDTH//2 - 30), # End
            [self.pl_n_1, self.pl_n_2] # Lights
        ))

    def spawn_vehicle(self, direction):
        r = random.random()
        turn = 'STRAIGHT'
        if r < 0.2: turn = 'LEFT'
        elif r < 0.4: turn = 'RIGHT'
        
        if direction == 'N': # South to North (Right Lane)
            self.vehicles.append(Vehicle(CENTER_X + LANE_WIDTH//2, SCREEN_HEIGHT, 'N', turn))
        elif direction == 'S': # North to South (Left Lane)
            self.vehicles.append(Vehicle(CENTER_X - LANE_WIDTH//2, 0, 'S', turn))
        elif direction == 'E': # West to East (Bottom Lane)
            self.vehicles.append(Vehicle(0, CENTER_Y + LANE_WIDTH//2, 'E', turn))
        elif direction == 'W': # East to West (Top Lane)
            self.vehicles.append(Vehicle(SCREEN_WIDTH, CENTER_Y - LANE_WIDTH//2, 'W', turn))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.mode == "MAS":
                        self.central_control.request_pedestrian_crossing()
                if event.key == pygame.K_r:
                    self.init_agents() 

    def update(self):
        self.central_control.update()
        
        # Spawn vehicles
        if pygame.time.get_ticks() % 1500 < 20: 
             if len(self.vehicles) < 15:
                 r = random.randint(0, 3)
                 dirs = ['N', 'S', 'E', 'W']
                 self.spawn_vehicle(dirs[r])

        for v in self.vehicles:
            v.stopped = False
            
            stop_y_n = CENTER_Y + ROAD_WIDTH//2 + 10
            stop_y_s = CENTER_Y - ROAD_WIDTH//2 - 10
            stop_x_e = CENTER_X - ROAD_WIDTH//2 - 10
            stop_x_w = CENTER_X + ROAD_WIDTH//2 + 10
            
            in_intersection = False
            if CENTER_X - ROAD_WIDTH//2 < v.x < CENTER_X + ROAD_WIDTH//2 and \
               CENTER_Y - ROAD_WIDTH//2 < v.y < CENTER_Y + ROAD_WIDTH//2:
                in_intersection = True

            if not in_intersection:
                if v.direction == 'N':
                    if self.tl_se.state != GREEN: # Controlled by SE light
                        if 0 < v.y - stop_y_n < 60:
                            v.stopped = True
                elif v.direction == 'S':
                    if self.tl_nw.state != GREEN: # Controlled by NW light
                        if 0 < stop_y_s - v.y < 60:
                            v.stopped = True
                elif v.direction == 'E':
                    if self.tl_sw.state != GREEN: # Controlled by SW light
                         if 0 < stop_x_e - v.x < 60:
                            v.stopped = True
                elif v.direction == 'W':
                    if self.tl_ne.state != GREEN: # Controlled by NE light
                        if 0 < v.x - stop_x_w < 60:
                            v.stopped = True
            
            if not v.check_safe_distance(self.vehicles):
                v.stopped = True

            v.move()
            
            if v.x < -100 or v.x > SCREEN_WIDTH + 100 or v.y < -100 or v.y > SCREEN_HEIGHT + 100:
                self.vehicles.remove(v)
        
        # Update Pedestrians
        for p in self.pedestrians:
            p.update()

    def draw(self):
        self.environment.draw_roads()
        
        self.environment.draw_agents(self.vertical_lights)
        self.environment.draw_agents(self.horizontal_lights)
        self.environment.draw_agents(self.pedestrian_lights)
        self.environment.draw_agents(self.vehicles)
        self.environment.draw_agents(self.pedestrians)
        
        self.environment.draw_status(self.mode, self.central_control.state)
        
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
