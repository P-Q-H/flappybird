import pygame

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.gravity = 0.5

        # load ảnh chim
        self.image_up = pygame.image.load("../assets/images/redbird-upflap.png").convert_alpha()
        self.image_down = pygame.image.load("../assets/images/redbird-downflap.png").convert_alpha()

        # mặc định chim đang rơi
        self.image = self.image_down

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.flap()

    def flap(self):
        self.velocity = -8
        self.image = self.image_up   # đổi ảnh khi bay lên

    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity

        # nếu chim đang rơi thì đổi ảnh xuống
        if self.velocity > 0:
            self.image = self.image_down

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())
