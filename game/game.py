import sys

import pygame

from game.settings import Settings
from game.state.manager import StateManager


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.settings = Settings()
        self.screen = pygame.display.set_mode(self.settings.get_wh())
        self.clock = pygame.time.Clock()
        self.manager = StateManager(self.settings)
        pygame.display.set_caption(self.settings.title)

    def run(self) -> None:
        while self.manager.running:
            dt = self.clock.tick(self.settings.fps) / 1000

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.manager.running = False

            self.manager.handle_events(events)
            self.manager.update(dt)
            self.screen.fill(self.settings.bg_fill)
            self.manager.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()
