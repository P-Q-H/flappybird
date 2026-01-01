import pygame

class Bird:
    def __init__(self, x, y, bird_type="red"):
        self.x = x
        self.y = y
        self.velocity = 0
        self.gravity = 0.5
        self.angle = 0
        self.animation_time = 0
        self.bird_type = bird_type

        # load base images (red)
        base_images = [
            pygame.image.load("../assets/images/redbird-upflap.png").convert_alpha(),
            pygame.image.load("../assets/images/redbird-midflap.png").convert_alpha(),
            pygame.image.load("../assets/images/redbird-downflap.png").convert_alpha()
        ]

        # tint colors
        colors = {
            "red": (255, 0, 0),
            "blue": (0, 0, 255),
            "yellow": (255, 255, 0)
        }

        tint_color = colors.get(bird_type, (255, 0, 0))

        self.images = []
        for img in base_images:
            if bird_type == "red":
                self.images.append(img)
            else:
                tinted = img.copy()
                tinted.fill(tint_color, special_flags=pygame.BLEND_MULT)
                self.images.append(tinted)

        self.image_index = 0
        self.image = self.images[self.image_index]

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.flap()

    def flap(self):
        self.velocity = -8
        self.angle = 25  # góc nghiêng khi bay lên

    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity

        # cập nhật góc nghiêng
        if self.velocity < 0:
            self.angle = 25
        elif self.velocity > 0:
            self.angle = max(-90, self.angle - 3)  # nghiêng xuống dần

        # animation chim
        self.animation_time += 1
        if self.animation_time % 5 == 0:  # thay đổi hình mỗi 5 frame
            self.image_index = (self.image_index + 1) % 3
            self.image = self.images[self.image_index]

    def draw(self, screen):
        rotated_image = pygame.transform.rotate(self.image, self.angle)
        rect = rotated_image.get_rect(center=(self.x + self.image.get_width() // 2, self.y + self.image.get_height() // 2))
        screen.blit(rotated_image, rect)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())
