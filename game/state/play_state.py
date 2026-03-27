from pygame.event import Event

from game.characters import CharacterFactory
from game.entities.background import Background
from game.state.state import State


class PlayState(State):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.background = Background(manager, "stage_bg01.png", True)
        self.factory = CharacterFactory(manager.assets)
        self.char = self.factory.get_char("kenshi")

    def setup(self) -> None:
        pass

    def handle_events(self, events: list[Event]) -> None:
        self.char.handle_events(events)

    def update(self, dt: float) -> None:
        self.char.update(dt)

    def draw(self, screen) -> None:
        self.background.draw(screen)
        self.char.draw(screen)
