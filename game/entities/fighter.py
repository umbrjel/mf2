from pygame.surface import Surface


class Fighter:
    def __init__(self, name, frames: list[Surface]) -> None:
        self.hp = 100
        self.name = name
        self.idle_frames = frames
        self.animation = self.idle_frames
        self.state = "idle"

        self.index = 0
        self.timer = 0
        self.speed = 0.2

    def handle_events(self, events):
        pass

    def update(self, dt: float):
        if self.state == "idle":
            self.animation = self.idle_frames

        self.timer += dt
        if self.timer >= self.speed:
            self.timer = 0
            self.index = (self.index + 1) % len(self.animation)

    def draw(self, screen):
        screen.blit(self.animation[self.index], (0, 360))


class Martial(Fighter):
    def __init__(self, name, frames) -> None:
        super().__init__(name, frames)
