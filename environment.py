import pygame
from config import *

class Environment:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 24)

    def draw_roads(self):
        self.screen.fill(GRASS_GREEN) # Background

        # Vertical Road
        pygame.draw.rect(self.screen, GRAY, (CENTER_X - ROAD_WIDTH//2, 0, ROAD_WIDTH, SCREEN_HEIGHT))
        
        # Horizontal Road
        pygame.draw.rect(self.screen, GRAY, (0, CENTER_Y - ROAD_WIDTH//2, SCREEN_WIDTH, ROAD_WIDTH))
        
        # Lane Markings (Dashed lines)
        # Vertical
        for y in range(0, SCREEN_HEIGHT, 40):
            if not (CENTER_Y - ROAD_WIDTH//2 < y < CENTER_Y + ROAD_WIDTH//2):
                 pygame.draw.line(self.screen, WHITE, (CENTER_X, y), (CENTER_X, y + 20), 2)
        
        # Horizontal
        for x in range(0, SCREEN_WIDTH, 40):
            if not (CENTER_X - ROAD_WIDTH//2 < x < CENTER_X + ROAD_WIDTH//2):
                pygame.draw.line(self.screen, WHITE, (x, CENTER_Y), (x + 20, CENTER_Y), 2)

        # Stop lines
        # North
        pygame.draw.line(self.screen, WHITE, (CENTER_X - ROAD_WIDTH//2, CENTER_Y - ROAD_WIDTH//2), (CENTER_X, CENTER_Y - ROAD_WIDTH//2), 4)
        # South
        pygame.draw.line(self.screen, WHITE, (CENTER_X, CENTER_Y + ROAD_WIDTH//2), (CENTER_X + ROAD_WIDTH//2, CENTER_Y + ROAD_WIDTH//2), 4)
        # West
        pygame.draw.line(self.screen, WHITE, (CENTER_X - ROAD_WIDTH//2, CENTER_Y), (CENTER_X - ROAD_WIDTH//2, CENTER_Y + ROAD_WIDTH//2), 4)
        # East
        pygame.draw.line(self.screen, WHITE, (CENTER_X + ROAD_WIDTH//2, CENTER_Y - ROAD_WIDTH//2), (CENTER_X + ROAD_WIDTH//2, CENTER_Y), 4)

    def draw_agents(self, agents):
        for agent in agents:
            agent.draw(self.screen)

    def draw_status(self, mode, state):
        text = self.font.render(f"Mode: {mode} | State: {state}", True, WHITE) # White text on Green
        self.screen.blit(text, (10, 10))
        
        help_text = self.font.render("Press SPACE for Pedestrian Request (MAS Mode)", True, WHITE)
        self.screen.blit(help_text, (10, 40))
