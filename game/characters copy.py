import json
from json.decoder import JSONDecodeError
from pathlib import Path
from typing import Any, Dict, List

import pygame
from pygame.event import Event
from pygame.surface import Surface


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
        self.state = "idle"
        self.animation = Animation(sheets["idle"], 0.3)

    def set_animation(self, new_state: str) -> None:
        if new_state != self.state:
            self.animation = Animation(self.sheets[new_state], 0.3)

    def update(self, dt: float) -> None:
        self.animation.update(dt)

    def draw(self, screen: Surface, x: float, y: float) -> None:
        self.animation.draw(screen, x, y)


class Controller:
    def __init__(self) -> None:
        pass

    def get_command(self):
        keys = pygame.key.get_pressed()
        return {
            "rwalk": keys[pygame.K_RIGHT],
            "lwalk": keys[pygame.K_LEFT],
            "jump": keys[pygame.K_UP],
        }


class Character:
    FLOOR_Y = 360

    def __init__(self, name: str, portrait: Surface, animator: Animator) -> None:
        self.name = name
        self.x = 0
        self.y = self.FLOOR_Y
        self.portrait = portrait
        self.state = "idle"
        self.animator = animator

        self.gravity = 0.8
        self.x_velocity = 0
        self.y_velocity = 0

    def handle_events(self, events: List[Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                pass

    def set_state(self, new_state) -> None:
        self.animator.set_animation(new_state)

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        on_floor = self.y >= self.FLOOR_Y

        if keys[pygame.K_RIGHT]:
            self.x += dt * 200
            if on_floor:
                self.set_state("walk")

        if keys[pygame.K_LEFT]:
            self.x -= dt * 200
            if on_floor:
                self.set_state("walk")

        if keys[pygame.K_UP] and on_floor:
            if keys[pygame.K_RIGHT]:
                self.x_velocity = 5
            elif keys[pygame.K_LEFT]:
                self.x_velocity = -5
            else:
                self.x_velocity = 0

            self.y_velocity = -18
            self.set_state("jump")

        self.x += self.x_velocity
        self.y_velocity += self.gravity
        self.y += self.y_velocity

        if self.y >= self.FLOOR_Y:
            self.y = self.FLOOR_Y
            self.x_velocity = 0
            self.y_velocity = 0

            if not (keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]):
                self.set_state("idle")

        self.animator.update(dt)

    def draw(self, screen: Surface) -> None:
        self.animator.draw(screen, self.x, self.y)


class CharacterFactory:
    FRAME_WIDTH = 200
    FRAME_HEIGHT = 200
    SCALAR = 2.5
    SPRITESHEETS = [
        "idle",
        "walk",
        "jump",
        "attack1",
        "attack2",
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
            sheetpath = dirpath / f"{sheet}.png"
            sheets[sheet] = self._load_frames(
                sheetpath, self.FRAME_WIDTH, self.FRAME_HEIGHT, self.SCALAR
            )

        return sheets

    def get_char(self, name: str):
        name = name.strip().lower().replace(" ", "_")
        path = self.dir_path / name

        settings = self._load_settings(path)
        sheets = self._load_sheets(path)
        animator = Animator(sheets)

        return Character(
            settings.get("name", "NO NAME"), self._load_portrait(path), animator
        )
