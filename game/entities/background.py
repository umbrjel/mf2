import pygame


class Background:
    def __init__(self, manager, img_name, overlay=False) -> None:
        self.manager = manager
        self.img_name = img_name
        self.overlay = overlay
        self.size = (self.manager.settings.width, self.manager.settings.height)
        self.background = self._load_background()
        self.bg_overlay = self._build_overlay()

    def _load_background(self):
        path = self.manager.assets / "imgs" / self.img_name
        img = pygame.image.load(path).convert()
        img = pygame.transform.scale(img, self.size)
        return img

    def _build_overlay(self):
        overlay = pygame.Surface(self.size, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        return overlay

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        if self.overlay:
            screen.blit(self.bg_overlay, (0, 0))
