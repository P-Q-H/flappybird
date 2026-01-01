import pygame

class Pipe:
    def __init__(self, x, gap_y, gap_height=150):
        self.x = x
        self.gap_y = gap_y
        self.gap_height = gap_height
        self.width = 52
        self.speed = 3

        # chỉ có ảnh ống dưới
        self.image_bottom = pygame.image.load("../assets/images/pipe-green.png").convert_alpha()
        self.image_bottom = pygame.transform.scale(self.image_bottom, (self.width, self.image_bottom.get_height()))

        # tạo ảnh ống trên bằng cách lật ngược ảnh dưới
        self.image_top = pygame.transform.flip(self.image_bottom, False, True)

    def update(self):
        self.x -= self.speed

    def off_screen(self):
        return self.x + self.width < 0

    def draw(self, screen):
        # vẽ ống trên
        top_rect = self.image_top.get_rect(midbottom=(self.x, self.gap_y - self.gap_height // 2))
        screen.blit(self.image_top, top_rect)

        # vẽ ống dưới
        bottom_rect = self.image_bottom.get_rect(midtop=(self.x, self.gap_y + self.gap_height // 2))
        screen.blit(self.image_bottom, bottom_rect)

    def collides_with(self, bird):
        bird_rect = bird.get_rect()

        # tạo rect cho ống trên và dưới
        top_rect = self.image_top.get_rect(midbottom=(self.x, self.gap_y - self.gap_height // 2))
        bottom_rect = self.image_bottom.get_rect(midtop=(self.x, self.gap_y + self.gap_height // 2))

        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)
