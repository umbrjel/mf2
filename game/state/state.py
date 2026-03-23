from pygame.event import Event
from pygame.surface import Surface


class State:
    def __init__(self, manager) -> None:
        self.manager = manager

    def setup(self) -> None:
        pass

    def clean(self) -> None:
        pass

    def handle_events(self, events: list[Event]) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: Surface) -> None:
        pass
