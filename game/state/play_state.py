from pygame.event import Event

from game.characters import CharacterFactory
from game.entities.background import Background
from game.state.state import State


class PlayState(State):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.background = Background(manager, "stage_bg01.png", True)
        self.factory = CharacterFactory(manager.assets)
        self.char = self.factory.get_char("kenshi", 100)
        self.pc = self.factory.get_char("kenshi", 600, 2)

    def setup(self) -> None:
        pass

    def handle_events(self, events: list[Event]) -> None:
        self.char.handle_events(events)
        self.pc.handle_events(events)

    def update(self, dt: float) -> None:
        self.char.update(dt)
        self.pc.update(dt)
        if self.char.attack1.rect.colliderect(self.pc.body.rect):
            print("DAMAGE")

    def draw(self, screen) -> None:
        self.background.draw(screen)
        self.char.draw(screen)
        self.pc.draw(screen)
