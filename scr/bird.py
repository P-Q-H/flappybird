import pygame
import os

class Bird:
    def __init__(self, x, y, bird_type="red"):
        self.x = x
        self.y = y
        self.velocity = 0
        self.gravity = 0.5
        self.angle = 0
        self.animation_time = 0
        self.bird_type = bird_type

        # load images based on bird_type
        self.images = []

        # Check if bird_type is a list of file paths (for multi-frame animation)
        if isinstance(bird_type, list):
            try:
                for frame_path in bird_type:
                    frame_img = pygame.image.load(frame_path).convert_alpha()
                    # Scale down to reasonable bird size (around 34x24 pixels like red bird)
                    frame_img = pygame.transform.scale(frame_img, (34, 24))
                    self.images.append(frame_img)
            except Exception as e:
                print(f"Error loading animation frames: {e}")
                print(f"Current directory: {os.getcwd()}")
                # Fallback to red bird
                self.load_default_bird()
        # Check if bird_type is a single file path
        elif isinstance(bird_type, str) and bird_type.endswith('.png'):
            try:
                # Load single skin image and create animation frames
                skin_img = pygame.image.load(bird_type).convert_alpha()
                # Scale down to reasonable bird size (around 34x24 pixels like red bird)
                skin_img = pygame.transform.scale(skin_img, (34, 24))
                # Create 3 animation frames from the same image
                self.images = [skin_img, skin_img, skin_img]
            except Exception as e:
                print(f"Error loading skin {bird_type}: {e}")
                print(f"Current directory: {os.getcwd()}")
                # Fallback to red bird
                self.load_default_bird()
        else:
            # Load base images (red animation frames)
            self.load_default_bird()

        self.image_index = 0
        self.image = self.images[self.image_index]

    def load_default_bird(self):
        """Load the default red bird animation frames"""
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

        tint_color = colors.get(self.bird_type, (255, 0, 0))

        for img in base_images:
            if self.bird_type == "red":
                self.images.append(img)
            else:
                tinted = img.copy()
                tinted.fill(tint_color, special_flags=pygame.BLEND_MULT)
                self.images.append(tinted)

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
            self.image_index = (self.image_index + 1) % len(self.images)
            self.image = self.images[self.image_index]

    def draw(self, screen):
        rotated_image = pygame.transform.rotate(self.image, self.angle)
        rect = rotated_image.get_rect(center=(self.x + self.image.get_width() // 2, self.y + self.image.get_height() // 2))
        screen.blit(rotated_image, rect)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())