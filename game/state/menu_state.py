import pygame

from game.entities.text import Text
from game.state.state import State


class MenuScreenBackground:
    def __init__(self, manager) -> None:
        self.manager = manager
        self.size = (self.manager.settings.width, self.manager.settings.height)
        self.background = self._load_background()
        self.bg_overlay = self._build_overlay()

    def _load_background(self):
        path = self.manager.assets / "imgs" / "menu_wp.jpg"
        img = pygame.image.load(path).convert()
        img = pygame.transform.scale(img, self.size)
        return img

    def _build_overlay(self):
        overlay = pygame.Surface(self.size, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        return overlay

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        screen.blit(self.bg_overlay, (0, 0))


class MenuOption:
    def __init__(self, text, action) -> None:
        self.text = text
        self.action = action


class MenuCursor:
    def __init__(self, window_width) -> None:
        x = (window_width / 2) - 100
        self.rect = pygame.Rect((x, 0), (200, 50))

    def draw(self, screen, y):
        self.rect.y = y
        pygame.draw.rect(screen, (95, 255, 19), self.rect, 3)


class Menu:
    FONT_NAME = "Medicinal Compound.otf"
    FONT_SIZE = 40
    FONT_COLOR = (255, 255, 255)

    OPTION_STARTING_Y = 420
    OPTION_SPACING = 80

    def __init__(self, manager) -> None:
        self.manager = manager
        self.cursor = MenuCursor(manager.settings.width)
        self.options = [
            MenuOption(self._build_menu_text("iniciar", 0), self.action_start),
            MenuOption(self._build_menu_text("sair", 0), self.action_exit),
        ]
        self.selected = 0

    def draw(self, screen):
        for i, option in enumerate(self.options):
            option.text.rect.y = self.OPTION_STARTING_Y + (i * self.OPTION_SPACING)
            option.text.draw(screen)
        cursor_y = self.OPTION_STARTING_Y - 5 + (self.selected * self.OPTION_SPACING)
        self.cursor.draw(screen, cursor_y)

    def move_cursor(self):
        self.selected = (self.selected + 1) % len(self.options)

    def select(self):
        self.options[self.selected].action()

    def action_start(self):
        self.manager.change_state("selection")

    def action_exit(self):
        self.manager.running = False

    def _build_menu_text(self, text, y):
        path = self.manager.assets / "fonts" / self.FONT_NAME
        text = Text(text, self.FONT_SIZE, self.FONT_COLOR, path)
        text.rect.center = (self.manager.settings.width / 2, y)
        return text


class MenuScreenTitle:
    def __init__(self, manager) -> None:
        self.manager = manager
        self.text = self._build_title()

    def _build_title(self):
        path = self.manager.assets / "fonts" / "Storm Gust.ttf"
        text = Text("Mortal Fight", 90, (255, 255, 255), path)
        text.rect.center = (self.manager.settings.width / 2, 100)
        return text

    def draw(self, screen):
        self.text.draw(screen)


class MenuState(State):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.background = MenuScreenBackground(manager)
        self.menu = Menu(manager)
        self.title = MenuScreenTitle(manager)

    def handle_events(self, events) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_DOWN, pygame.K_UP]:
                    self.menu.move_cursor()
                if event.key == pygame.K_RETURN:
                    self.menu.select()

    def draw(self, screen) -> None:
        self.background.draw(screen)
        self.title.draw(screen)
        self.menu.draw(screen)
