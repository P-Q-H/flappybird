import pygame
import random

class Particle:
    def __init__(self, x, y, color=(255, 255, 255), size=3, lifetime=20):
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        
        # THÊM DÒNG NÀY: Để game.py không báo lỗi AttributeError
        self.alpha = 255 

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        
        # CẬP NHẬT ALPHA: Tính toán lại độ mờ dựa trên tuổi thọ còn lại
        # Công thức: (thời gian sống còn lại / tổng thời gian sống) * 255
        self.alpha = int(255 * (self.lifetime / self.max_lifetime))
        
        # Thu nhỏ kích thước hạt dần theo thời gian
        self.size = max(1, int(self.size * (self.lifetime / self.max_lifetime)))

    def draw(self, screen):
        # Chỉ vẽ khi hạt còn sống (alpha > 0)
        if self.alpha > 0:
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            # Sử dụng self.alpha đã được tính toán ở hàm update
            pygame.draw.circle(surf, (*self.color, self.alpha), (self.size, self.size), self.size)
            screen.blit(surf, (self.x - self.size, self.y - self.size))

    def is_dead(self):
        return self.lifetime <= 0