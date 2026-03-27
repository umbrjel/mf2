import pygame
from pygame.surface import Surface

from game.entities.background import Background
from game.entities.text import Text
from game.state.state import State


class SelectionBox:
    def __init__(self, name, img: Surface) -> None:
        self.name = name
        self.img = img

    def draw(self, screen, x, y):
        screen.blit(self.img, (x, y))


class SelectionBoxes:
    BOX_WIDTH = 150
    BOX_Y = 200
    BOX_SPACING = 20
    CHARACTERS = [
        ("Sub Zero", "avatar01.png"),
        ("Scorpion", "avatar02.png"),
        ("Reptile", "avatar03.png"),
    ]

    def __init__(self, manager) -> None:
        self.manager = manager
        self.boxes = self._build_boxes()
        self.box_count = len(self.boxes)
        self.boxes_w = (self.BOX_SPACING * (self.box_count - 1)) + (
            self.box_count * self.BOX_WIDTH
        )
        self.boxes_h = self.boxes[0].img.get_rect().h
        self.boxes_initial_x = (self.manager.settings.width / 2) - (self.boxes_w / 2)

    def _build_boxes(self):
        boxes: list[SelectionBox] = []
        img_path = self.manager.assets / "imgs"
        for name, img_name in self.CHARACTERS:
            img = pygame.image.load(img_path / img_name).convert_alpha()
            boxes.append(SelectionBox(name, img))
        return boxes

    def draw(self, screen):
        for i, box in enumerate(self.boxes):
            box_x = i * (self.BOX_WIDTH + self.BOX_SPACING)
            box.draw(screen, self.boxes_initial_x + box_x, self.BOX_Y)


class SelectionCursor:
    def __init__(self, x, y, w, h) -> None:
        self.rect = pygame.Rect((x, y), (w, h))

    def draw(self, screen, x):
        self.rect.x = x
        pygame.draw.rect(screen, (95, 255, 19), self.rect, 3)


class SelectionLabel:
    SIZE = 60
    COLOR = (255, 255, 255)

    def __init__(self, manager) -> None:
        self.manager = manager
        self.font_path = self.manager.assets / "fonts" / "Medicinal Compound.otf"
        self.current_text = ""
        self.center = (self.manager.settings.width / 2, 500)
        self.text = Text(self.current_text, self.SIZE, self.COLOR, self.font_path)
        self.text.rect.center = self.center

    def _update_text(self, new_text):
        if self.current_text != new_text:
            self.text = Text(new_text, self.SIZE, self.COLOR, self.font_path)
            self.text.rect.center = self.center

    def draw(self, screen, text):
        self._update_text(text)
        self.text.draw(screen)


class SelectionState(State):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.background = Background(manager, "select_bg.jpg", True)
        self.selection_boxes = SelectionBoxes(self.manager)
        self.cursor = SelectionCursor(
            self.selection_boxes.boxes_initial_x,
            self.selection_boxes.BOX_Y,
            self.selection_boxes.BOX_WIDTH,
            self.selection_boxes.boxes_h,
        )
        self.selected = 0
        self.label = SelectionLabel(self.manager)

    def _move_right(self):
        self.selected = (self.selected + 1) % self.selection_boxes.box_count

    def _move_left(self):
        self.selected = (self.selected - 1) % self.selection_boxes.box_count

    def _choose(self, context):
        self.manager.change_state("play", context)

    def handle_events(self, events) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self._move_left()
                if event.key == pygame.K_RIGHT:
                    self._move_right()
                if event.key == pygame.K_RETURN:
                    self._choose(self.selection_boxes.boxes[self.selected].name)

    def update(self, dt: float) -> None:
        self.cursor.rect.x = self.selection_boxes.boxes_initial_x + self.selected * (
            self.selection_boxes.BOX_WIDTH + self.selection_boxes.BOX_SPACING
        )

    def draw(self, screen: Surface) -> None:
        self.background.draw(screen)
        self.selection_boxes.draw(screen)
        self.cursor.draw(screen, self.cursor.rect.x)
        self.label.draw(screen, self.selection_boxes.boxes[self.selected].name)
