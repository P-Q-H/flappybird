import pygame
from gameobject import GameObject  # kế thừa từ GameObject

class PowerUp(GameObject):  # kế thừa từ GameObject
    def __init__(self, x, y, type="speed"):
        # Tạm thời set width/height = 0, sẽ cập nhật sau khi load image
        super().__init__(x, y, 0, 0)  # THÊM
        
       
        self.type = type
        self.speed = 3
        self.image = pygame.image.load("../assets/images/0.png").convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        
        # Cập nhật width/height sau khi load image
        self.width = self.image.get_width()
        self.height = self.image.get_height()

    
    def update(self):
        self.x -= self.speed
        self.rect.center = (self.x, self.y)

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def off_screen(self):
        return self.x + self.image.get_width() < 0