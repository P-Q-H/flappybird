import pygame
from gameobject import GameObject  # thêm kế thừa từ GameObject

class Ground(GameObject):  #  kế thừa từ GameObject
    def __init__(self, y, width, height=100, speed=3):
        super().__init__(0, y, width, height)  # THÊM
        
        # GIỮ NGUYÊN CODE CŨ
        self.speed = speed
        self.image = pygame.image.load("../assets/images/base.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.width, self.height))

    # GIỮ NGUYÊN TẤT CẢ METHODS
    def update(self):
        self.x -= self.speed
        if self.x <= -self.width:
            self.x = 0

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))
        screen.blit(self.image, (self.x + self.width, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)