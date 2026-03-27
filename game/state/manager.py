from __future__ import annotations

from pathlib import Path

from game.state.menu_state import MenuState
from game.state.play_state import PlayState
from game.state.selection_state import SelectionState


class StateManager:
    def __init__(self, settings) -> None:
        self.assets = Path(__file__).parent.parent / "assets"
        self.settings = settings
        self.states = {
            "menu": MenuState(self),
            "selection": SelectionState(self),
            "play": PlayState(self),
        }
        self.current = self.states["menu"]
        self.running = True

    def change_state(self, new_state, context=None):
        self.current.clean()
        self.current = self.states[new_state]
        if context:
            pass
        self.current.setup()

    def handle_events(self, events):
        self.current.handle_events(events)

    def update(self, dt):
        self.current.update(dt)

    def draw(self, screen):
        self.current.draw(screen)
