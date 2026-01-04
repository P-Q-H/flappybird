import pygame

class GameObject:
    """
    Class cha chung cho tất cả game objects
    Chứa các thuộc tính và phương thức cơ bản
    """
    def __init__(self, x, y, width=0, height=0):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    
    def update(self):
        """
        Phương thức cập nhật - sẽ được override bởi class con
        """
        pass
    
    def draw(self, screen):
        """
        Phương thức vẽ - sẽ được override bởi class con
        """
        pass
    
    def get_rect(self):
        """
        Trả về pygame.Rect cho collision detection
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)