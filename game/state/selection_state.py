from __future__ import annotations

import pygame
from pygame.surface import Surface

from game.state.state import State


class SelectionState(State):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.option = 0
        self.cursor_y = 25

    def handle_events(self, events) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    self.option = 1 if self.option == 0 else self.option
                    self.cursor_y = 75
                if event.key == pygame.K_UP:
                    self.option = 0 if self.option == 1 else self.option
                    self.cursor_y = 25

    def draw(self, screen: Surface) -> None:
        pygame.draw.rect(screen, (95, 255, 19), (25, self.cursor_y, 50, 50))
