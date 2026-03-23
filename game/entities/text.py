import pygame


class Text:
    def __init__(self, text, size, color, font_path) -> None:
        self.font = pygame.font.Font(font_path, size)
        self.surface = self.font.render(text, True, color)
        self.rect = self.surface.get_rect()

    def draw(self, screen):
        screen.blit(self.surface, self.rect)
