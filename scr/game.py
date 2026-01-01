import pygame
import random
from bird import Bird
from pipe import Pipe
from ground import Ground

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.bird = Bird(100, 300)
        self.pipes = []
        self.score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        self.ground = Ground(550, 400)  # y=500, rộng bằng màn hình

    def handle_event(self, event):
        self.bird.handle_event(event)

    def update(self):
        self.bird.update()
        for pipe in self.pipes:
            pipe.update()
            if pipe.off_screen():
                self.pipes.remove(pipe)
                self.score += 1

        if len(self.pipes) == 0 or self.pipes[-1].x < 200:
            gap_y = random.randint(150, 450)
            self.pipes.append(Pipe(400, gap_y))

        # kiểm tra va chạm với pipe
        for pipe in self.pipes:
            if pipe.collides_with(self.bird):
                self.reset()

        # kiểm tra va chạm với mặt đất bằng mask
        bird_rect = self.bird.get_rect()
        ground_rect = self.ground.get_rect()

        # tạo mask từ ảnh
        bird_mask = pygame.mask.from_surface(self.bird.image)
        ground_mask = pygame.mask.from_surface(self.ground.image)

        # offset là khoảng cách giữa ground và bird
        offset = (ground_rect.x - bird_rect.x, ground_rect.y - bird_rect.y)

        if bird_mask.overlap(ground_mask, offset):
            self.reset()

        self.ground.update()

    def draw(self):
        self.screen.fill((135, 206, 235))  # nền trời
        self.bird.draw(self.screen)
        for pipe in self.pipes:
            pipe.draw(self.screen)

        score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))

        self.ground.draw(self.screen)

    def reset(self):
        self.bird = Bird(100, 300)
        self.pipes = []
        self.score = 0
