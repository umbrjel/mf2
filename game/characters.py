import json
from enum import Enum, StrEnum, auto
from json.decoder import JSONDecodeError
from pathlib import Path
from typing import Any, Dict, List

import pygame
from pygame.event import Event
from pygame.surface import Surface


class State(StrEnum):
    IDLE = "idle"
    WALKING = "walk"
    JUMPING = "jump"
    ATTACK1 = "attack1"
    ATTACK2 = "attack2"


class Animation:
    """Representa uma animação feita com sprites.

    Em jogos D2 as animações consistem em várias imagens exibidas em sequência.
    Cada uma destas imagens é chamada de sprite, elas são exibidas em frames,
    que são a posição destas imagens na linha do tempo da animação.

    Esta classe contém uma sequência de sprites e controla a exibição
    da animação exibindo cada frame por um determinado tempo.

    Atributos:
        frames: A lista de sprites que compõem a animação.
        duration: Tempo de duração de cada frame.
        timer: Quanto tempo passou desde o último frame.
        frame: Índice do frame atual da animação.
    """

    def __init__(self, frames: List[Surface], duration: float) -> None:
        self.frames = frames
        self.duration = duration
        self.timer = 0
        self.frame = 0

    def update(self, dt: float) -> None:
        """Atualiza a animação com base no tempo.

        O 'timer' acumula o tempo, e quando este tempo for maior do que o tempo
        de duração definido do frame, a animação pula para o próximo frame.
        """
        self.timer += dt
        if self.timer >= self.duration:
            self.timer = 0
            self.frame = (self.frame + 1) % len(self.frames)

    def draw(self, screen: Surface, x: float, y: float) -> None:
        screen.blit(self.frames[self.frame], (x, y))


class Animator:
    def __init__(self, sheets: Dict[str, List[Surface]]) -> None:
        self.sheets = sheets
        self.state = State.IDLE
        self.animation = Animation(sheets[State.IDLE], 0.3)

    def set_animation(self, new_state: State) -> None:
        speed = 0.075 if new_state in [State.ATTACK1, State.ATTACK2] else 0.3

        if new_state != self.state:
            self.state = new_state
            self.animation = Animation(self.sheets[new_state], speed)

    def finished(self) -> bool:
        return self.animation.frame == len(self.animation.frames) - 1

    def update(self, dt: float, state: State) -> None:
        self.set_animation(state)
        self.animation.update(dt)

    def draw(self, screen: Surface, x: float, y: float) -> None:
        x -= 220
        y -= 175
        self.animation.draw(screen, x, y)


class Command(Enum):
    LWALK = auto()
    RWALK = auto()
    JUMP = auto()
    ATTACK1 = auto()
    ATTACK2 = auto()


class InputController:

    LAYOUT1 = {
        Command.ATTACK1: pygame.K_a,
        Command.ATTACK2: pygame.K_s,
        Command.RWALK: pygame.K_RIGHT,
        Command.LWALK: pygame.K_LEFT,
        Command.JUMP: pygame.K_UP,
    }

    LAYOUT2 = {
        Command.ATTACK1: pygame.K_e,
        Command.ATTACK2: pygame.K_r,
        Command.RWALK: pygame.K_6,
        Command.LWALK: pygame.K_4,
        Command.JUMP: pygame.K_8,
    }

    def __init__(self, layout=1) -> None:
        self.layout = self.LAYOUT1
        if layout != 1:
            self.layout = self.LAYOUT2

    def get_event_commands(self, events: List[Event]) -> Dict[Command, bool]:
        commands = {Command.ATTACK1: False, Command.ATTACK2: False}
        for e in events:
            if e.type == pygame.KEYDOWN:
                commands[Command.ATTACK1] = e.key == self.layout[Command.ATTACK1]
                commands[Command.ATTACK2] = e.key == self.layout[Command.ATTACK2]

        return commands

    def get_pressed_commands(self) -> Dict[Command, bool]:
        keys = pygame.key.get_pressed()
        return {
            Command.RWALK: keys[self.layout[Command.RWALK]],
            Command.LWALK: keys[self.layout[Command.LWALK]],
            Command.JUMP: keys[self.layout[Command.JUMP]],
        }


class Body:
    JUMP_HEIGHT = -20
    JUMP_LENGTH = 3
    FLOOR_Y = 545

    def __init__(self, x: float, w: int, h: int) -> None:
        self.rect = pygame.Rect(x, self.FLOOR_Y, w, h)
        self.gravity = 1
        self.floor = self.FLOOR_Y
        self.vx = 0
        self.vy = 0

    def walk(self, dt: float, direction: int) -> None:
        if self.rect.x < 0:
            self.rect.x = 0
        elif self.rect.x > 1220:
            self.rect.x = 1220
        else:
            self.rect.x += int(230 * dt) * direction

    def jump(self, direction=0) -> None:
        self.vx = self.JUMP_LENGTH * direction
        self.vy = self.JUMP_HEIGHT

    def on_floor(self) -> bool:
        return self.rect.y >= self.floor

    def update(self, dt: float) -> None:
        self.vy += self.gravity
        self.rect.x += self.vx
        self.rect.y += self.vy

        if self.rect.y >= self.floor:
            self.rect.y = int(self.floor)
            self.vy = 0
            self.vx = 0

    def draw(self, screen: Surface) -> None:
        pygame.draw.rect(screen, (255, 76, 87), self.rect)


class Attack:
    def __init__(self, body: Body) -> None:
        self.body = body
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.ready = True

    def update(self, frame: int) -> None:
        if frame == 3 and self.ready:
            self.rect.x = self.body.rect.x + self.body.rect.w
            self.rect.y = self.body.rect.y - 40
            self.rect.size = (80, 110)
            self.ready = False
        else:
            self.rect.size = (0, 0)

    def draw(self, screen: Surface) -> None:
        pygame.draw.rect(screen, (22, 76, 0), self.rect)


class Character:
    FLOOR_Y = 360

    def __init__(
        self, name: str, initial_x: float, animator: Animator, key_layout=1
    ) -> None:
        self.name = name
        self.state = State.IDLE
        self.input = InputController(key_layout)
        self.body = Body(initial_x, 60, 130)
        self.animator = animator
        self.attack1 = Attack(self.body)
        self.hp = 100       
        self.max_hp = 200   

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def handle_events(self, events: List[Event]):
        cmd = self.input.get_event_commands(events)

        if cmd[Command.ATTACK1]:
            self.attack1.ready = True
            self.state = State.ATTACK1

        if cmd[Command.ATTACK2]:
            self.state = State.ATTACK2

    def update(self, dt: float) -> None:
        if self.state in (State.ATTACK1, State.ATTACK2):
            self.body.update(dt)
            self.attack1.update(self.animator.animation.frame)
            self.animator.update(dt, self.state)

            if self.animator.finished():
                self.state = State.IDLE

            return

        cmd = self.input.get_pressed_commands()

        if self.body.on_floor():
            self.state = State.IDLE

        if cmd[Command.RWALK]:
            self.body.walk(dt, 1)
            if self.body.on_floor():
                self.state = State.WALKING

        if cmd[Command.LWALK]:
            self.body.walk(dt, -1)
            if self.body.on_floor():
                self.state = State.WALKING

        if cmd[Command.JUMP] and self.body.on_floor():
            direction = 0
            if cmd[Command.RWALK]:
                direction = 1
            if cmd[Command.LWALK]:
                direction = -1

            self.body.jump(direction)
            self.state = State.JUMPING

        self.body.update(dt)
        self.animator.update(dt, self.state)

    def draw(self, screen: Surface) -> None:
        self.body.draw(screen)
        self.attack1.draw(screen)
        self.animator.draw(screen, self.body.rect.x, self.body.rect.y)


class CharacterFactory:
    FRAME_WIDTH = 200
    FRAME_HEIGHT = 200
    SCALAR = 2.5
    SPRITESHEETS = [
        State.IDLE,
        State.WALKING,
        State.JUMPING,
        State.ATTACK1,
        State.ATTACK2,
    ]

    def __init__(self, dir_path: Path) -> None:
        self.dir_path = dir_path / "imgs" / "chars"

    def _load_settings(self, filepath: Path) -> Dict[str, Any]:
        filepath = filepath / "settings.json"
        try:
            return json.loads(filepath.read_text())
        except FileNotFoundError as e:
            raise RuntimeError(f"'{filepath.name}' não foi encontrado.") from e
        except JSONDecodeError as e:
            raise RuntimeError(f"JSON inválido: '{filepath.name}'.") from e

    def _load_image(self, filepath: Path) -> Surface:
        try:
            return pygame.image.load(filepath).convert_alpha()
        except pygame.error as e:
            raise RuntimeError(f"Erro ao carregar '{filepath.name}'") from e

    def _load_portrait(self, filepath: Path) -> Surface:
        return self._load_image(filepath / "portrait.png")

    def _load_frames(
        self, filepath: Path, frame_width: int, frame_height: int, scalar: float
    ) -> List[Surface]:
        spritesheet = self._load_image(filepath)
        frames: list[Surface] = []

        sheet_width = spritesheet.get_width()

        for x in range(0, sheet_width, frame_width):
            rect = pygame.Rect(x, 0, frame_width, frame_height)
            frame = spritesheet.subsurface(rect).copy()

            if scalar != 1:
                new_size = (int(rect.w * scalar), int(rect.h * scalar))
                frame = pygame.transform.scale(frame, new_size)

            frames.append(frame)

        return frames

    def _load_sheets(self, dirpath: Path) -> Dict[str, List[Surface]]:
        sheets: Dict[str, List[Surface]] = {}
        for sheet in self.SPRITESHEETS:
            sheetpath = dirpath / f"{sheet.value}.png"
            sheets[sheet] = self._load_frames(
                sheetpath, self.FRAME_WIDTH, self.FRAME_HEIGHT, self.SCALAR
            )

        return sheets

    def get_char(self, name: str, initial_x, key_layout=1):
        name = name.strip().lower().replace(" ", "_")
        path = self.dir_path / name

        settings = self._load_settings(path)
        sheets = self._load_sheets(path)
        animator = Animator(sheets)

        return Character(
            settings.get("name", "NO NAME"), initial_x, animator, key_layout
        )
