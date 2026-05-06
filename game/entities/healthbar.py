import pygame

class HealthBar:
    WIDTH = 400
    HEIGHT = 30

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self, screen, hp, max_hp):
       
        bg_rect = pygame.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)
        pygame.draw.rect(screen, (80, 80, 80), bg_rect)

       
        ratio = hp / max_hp
        current_width = int(self.WIDTH * ratio)
        hp_rect = pygame.Rect(self.x, self.y, current_width, self.HEIGHT)
        pygame.draw.rect(screen, (0, 200, 0), hp_rect)

     
        pygame.draw.rect(screen, (255, 255, 255), bg_rect, 2)