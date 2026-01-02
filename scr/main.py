import pygame
import os
from game import Game
import random

def main():
    os.chdir(os.path.dirname(__file__))
    pygame.init()
    # Tạo một Surface gốc để vẽ mọi thứ lên đó trước khi dán vào screen (giúp rung màn hình dễ hơn)
    display_surface = pygame.Surface((400, 600)) 
    screen = pygame.display.set_mode((400, 600))
    pygame.display.set_caption("Flappy Bird Day - Power Up Edition")

    clock = pygame.time.Clock()
    game = Game(display_surface) # Vẽ lên display_surface

    running = True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game.handle_event(event)

        game.update()
        game.draw()

        # Hiệu ứng rung màn hình: lấy độ rung từ trạng thái game
        offset_x, offset_y = (0, 0)
        if game.is_shaking: # Thuộc tính này sẽ thêm vào class Game
            offset_x = random.randint(-4, 4)
            offset_y = random.randint(-4, 4)
            game.shake_timer -= 1
            if game.shake_timer <= 0: game.is_shaking = False

        screen.fill((0, 0, 0)) # Xóa nền thật
        screen.blit(display_surface, (offset_x, offset_y)) # Dán màn hình game đã vẽ với tọa độ lệch
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()  
