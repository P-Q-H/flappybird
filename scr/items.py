import pygame
import random
import os

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, type):
        super().__init__()
        self.type = type # 'shield', 'boost', v.v.
        current_path = os.path.dirname(__file__)
        
        # Nạp ảnh vật phẩm (Em nhớ thêm ảnh shield.png vào thư mục assets nhé)
        image_path = os.path.join(current_path, 'assets', 'shield.png')
        try:
            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (30, 30))
        except:
            self.image = pygame.Surface((30, 30))
            self.image.fill((0, 0, 255)) # Màu xanh dương tạm thời
            
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.rect.x -= 3 # Vật phẩm di chuyển cùng tốc độ với ống cống
        if self.rect.right < 0:
            self.kill()