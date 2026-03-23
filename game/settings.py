class Settings:
    def __init__(self) -> None:
        self.width = 1280
        self.height = 720
        self.title = "Mortal Fight"
        self.fps = 60
        self.bg_fill = (0, 0, 0)

    def get_wh(self):
        return (self.width, self.height)
