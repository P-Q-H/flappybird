import pygame
import random
import os
from bird import Bird
from pipe import Pipe
from ground import Ground
from particle import Particle
from powerup import PowerUp

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("microsoftsansserif", 30)
        self.large_font = pygame.font.SysFont("microsoftsansserif", 50)

        # trạng thái game
        self.state = "MENU"  # MENU, PLAYING, GAME_OVER

        # load assets
        self.bg_day = pygame.image.load("../assets/images/banngay.png").convert()
        self.bg_evening = pygame.image.load("../assets/images/bandem.png").convert()
        self.bg_night = pygame.image.load("../assets/images/bandem.png").convert()

        self.bg_day = pygame.transform.scale(self.bg_day, (self.width, self.height))
        self.bg_evening = pygame.transform.scale(self.bg_evening, (self.width, self.height))
        self.bg_night = pygame.transform.scale(self.bg_night, (self.width, self.height))

        # load số cho điểm
        self.numbers = []
        for i in range(10):
            img = pygame.image.load(f"../assets/images/{i}.png").convert_alpha()
            self.numbers.append(img)

        # load âm thanh
        pygame.mixer.init()
        self.sounds = {
            'wing': pygame.mixer.Sound("../assets/sound/wing.wav"),
            'point': pygame.mixer.Sound("../assets/sound/point.wav"),
            'hit': pygame.mixer.Sound("../assets/sound/hit.wav"),
            'die': pygame.mixer.Sound("../assets/sound/die.wav"),
            'swoosh': pygame.mixer.Sound("../assets/sound/swoosh.wav")
        }

        # high score
        self.high_score = self.load_high_score()

        # bird skins theo ảnh động
        self.bird_types = [    
            [  #chim đầu đen
                "../assets/images/denduoi.png",
                "../assets/images/dengiua.png",
                "../assets/images/dentren.png"
            ],

            [  # chim trắng lực yếu
                "../assets/images/trangduoi.png",
                "../assets/images/tranggiua.png",
                "../assets/images/trangtren.png"
            ],

            [  # chim xanh nước
                "../assets/images/nuoctren.png",
                "../assets/images/nuocgiua.png",
                "../assets/images/nuocduoi.png"
            ],

            [  # chim nón đỏ lửa
                "../assets/images/luatren.png",
                "../assets/images/luagiua.png",
                "../assets/images/luaduoi.png"
            ],

            [  # chim tím
                "../assets/images/timtren.png",
                "../assets/images/timgiua.png",
                "../assets/images/timduoi.png"
            ],  
            
            [  # chim nấm
                "../assets/images/namtren.png",
                "../assets/images/namgiua.png",
                "../assets/images/namduoi.png"
            ],

            [  # chim xanh lá
                "../assets/images/latren.png",
                "../assets/images/lagiua.png",
                "../assets/images/laduoi.png"
            ]

        ]

        # đặt tên cho các skin chim
        self.bird_names = [
            "Phoenix Đen",      # index 0
            "Thiên Nga Trắng",  # index 1
            "Chim H2O",    # index 2
            "Chim Lửa", # index 3
            "Chim Tím",      # index 4
            "Chim đầu Nấm của Bá Tuấn",         # index 5
            "Lá"      # index 6
        ]
        self.selected_bird = 0

        # difficulty
        self.difficulties = ["Easy", "Medium", "Hard"]
        self.selected_difficulty = 1  # Medium

        # menu state
        self.menu_option = 0  # 0: start, 1: select bird, 2: difficulty

        self.reset_game()

        # particles
        self.particles = []

        # achievements
        self.achievements = self.load_achievements()
        self.new_achievement = None

    def load_high_score(self):
        try:
            with open("highscore.txt", "r") as f:
                return int(f.read())
        except:
            return 0

    def save_high_score(self):
        with open("highscore.txt", "w") as f:
            f.write(str(self.high_score))

    def load_achievements(self):
        try:
            with open("achievements.txt", "r") as f:
                return set(line.strip() for line in f)
        except:
            return set()

    def save_achievements(self):
        with open("achievements.txt", "w") as f:
            for ach in self.achievements:
                f.write(ach + "\n")

    def check_achievements(self):
        if self.score >= 1 and "First Pipe" not in self.achievements:
            self.achievements.add("First Pipe")
            self.new_achievement = "First Pipe"
        if self.score >= 10 and "Score 10" not in self.achievements:
            self.achievements.add("Score 10")
            self.new_achievement = "Score 10"
        if self.score >= 50 and "Score 50" not in self.achievements:
            self.achievements.add("Score 50")
            self.new_achievement = "Score 50"
        self.save_achievements()

    def set_difficulty(self):
        if self.selected_difficulty == 0:  # Easy
            self.pipe_speed = 2
            self.gravity = 0.4
        elif self.selected_difficulty == 1:  # Medium
            self.pipe_speed = 3
            self.gravity = 0.5
        elif self.selected_difficulty == 2:  # Hard
            self.pipe_speed = 4
            self.gravity = 0.6
        self.bird.gravity = self.gravity

    def reset_game(self):
        self.bird = Bird(100, 300, self.bird_types[self.selected_bird])
        self.pipes = []
        self.score = 0
        self.ground = Ground(self.height - 100, self.width)
        self.pipe_speed = 3
        self.frame_count = 0
        self.powerups = []
        self.bird_power = None
        self.power_timer = 0

    def handle_event(self, event):
        if self.state == "MENU":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.menu_option == 0:
                        # Start Game
                        self.state = "PLAYING"
                        self.sounds['swoosh'].play()
                        self.bird = Bird(100, 300, self.bird_types[self.selected_bird])
                        self.set_difficulty()
                    elif self.menu_option == 1:
                        # Setup
                        self.state = "SETUP"
                    elif self.menu_option == 2:
                        # Exit game
                        pygame.quit()
                        exit()
                elif event.key == pygame.K_UP:
                    self.menu_option = (self.menu_option - 1) % 3
                elif event.key == pygame.K_DOWN:
                    self.menu_option = (self.menu_option + 1) % 3

        elif self.state == "SETUP":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.selected_bird = (self.selected_bird - 1) % len(self.bird_types)
                elif event.key == pygame.K_RIGHT:
                    self.selected_bird = (self.selected_bird + 1) % len(self.bird_types)
                elif event.key == pygame.K_UP:
                    self.selected_difficulty = (self.selected_difficulty - 1) % len(self.difficulties)
                elif event.key == pygame.K_DOWN:
                    self.selected_difficulty = (self.selected_difficulty + 1) % len(self.difficulties)
                elif event.key == pygame.K_SPACE:
                    # Quay lại menu chính sau khi setup xong
                    self.state = "MENU"

        elif self.state == "PLAYING":
            self.bird.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.sounds['wing'].play()
                for _ in range(5):
                    self.particles.append(Particle(self.bird.x, self.bird.y, (255, 255, 0)))

        elif self.state == "GAME_OVER":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.state = "MENU"
                self.reset_game()

    def update(self):
        if self.state == "PLAYING":
            self.bird.update()
            self.frame_count += 1

            # tăng tốc độ theo thời gian
            if self.frame_count % 600 == 0:  # mỗi 10 giây
                self.pipe_speed += 0.5

            for pipe in self.pipes[:]:
                pipe.speed = self.pipe_speed
                pipe.update()
                if pipe.off_screen():
                    self.pipes.remove(pipe)
                    self.score += 1
                    self.sounds['point'].play()
                    self.check_achievements()

            if len(self.pipes) == 0 or self.pipes[-1].x < 200:
                gap_y = random.randint(150, 450)
                self.pipes.append(Pipe(self.width, gap_y))
                # add powerup randomly
                if random.random() < 0.1:  # 10% chance
                    self.powerups.append(PowerUp(self.width, random.randint(200, 400)))

            # update powerups
            for pu in self.powerups[:]:
                pu.update()
                if pu.off_screen():
                    self.powerups.remove(pu)
                elif pu.rect.colliderect(self.bird.get_rect()):
                    self.powerups.remove(pu)
                    self.bird_power = "speed"
                    self.power_timer = 300  # 5 seconds
                    self.sounds['point'].play()

            # kiểm tra va chạm với ống
            for pipe in self.pipes:
                if pipe.collides_with(self.bird):
                    self.game_over()

            # kiểm tra va chạm với mặt đất
            if self.bird.y + self.bird.image.get_height() >= self.ground.y:
                self.game_over()

            self.ground.speed = self.pipe_speed
            self.ground.update()

            # update power
            if self.power_timer > 0:
                self.power_timer -= 1
                if self.bird_power == "speed":
                    self.bird.velocity -= 0.1
            else:
                self.bird_power = None

    def game_over(self):
        self.sounds['hit'].play()
        pygame.time.wait(500)
        self.sounds['die'].play()
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.state = "GAME_OVER"

    def draw_score(self, score, x, y):
        score_str = str(score)
        total_width = sum(self.numbers[int(d)].get_width() for d in score_str)
        start_x = x - total_width // 2
        for digit in score_str:
            img = self.numbers[int(digit)]
            self.screen.blit(img, (start_x, y))
            start_x += img.get_width()

    def draw(self):
        # change background based on score
        if self.score < 10:
            self.screen.blit(self.bg_day, (0, 0))
        elif self.score < 20:
            self.screen.blit(self.bg_evening, (0, 0))
        else:
            self.screen.blit(self.bg_night, (0, 0))

        if self.state == "MENU":
            title_text = self.large_font.render("Flappy Bird", True, (255, 255, 255))
            self.screen.blit(title_text, (self.width // 2 - title_text.get_width() // 2, 150))

            options = ["Start Game", "Setup", "Exit"]
            for i, opt in enumerate(options):
                color = (255, 255, 0) if i == self.menu_option else (255, 255, 255)
                text = self.font.render(f"{'> ' if i == self.menu_option else '  '}{opt}", True, color)
                self.screen.blit(text, (self.width // 2 - text.get_width() // 2, 250 + i * 30))

        elif self.state == "PLAYING":
            self.bird.draw(self.screen)
            for pipe in self.pipes:
                pipe.draw(self.screen)
            for pu in self.powerups:
                pu.draw(self.screen)
            self.draw_score(self.score, self.width // 2, 50)
            self.ground.draw(self.screen)
            # draw particles
            for p in self.particles:
                p.draw(self.screen)
            # show power
            if self.bird_power:
                power_text = self.font.render(f"Power: {self.bird_power}", True, (0, 255, 0))
                self.screen.blit(power_text, (10, 80))
            # show new achievement
            if self.new_achievement:
                ach_text = self.font.render(f"Achievement: {self.new_achievement}!", True, (255, 215, 0))
                self.screen.blit(ach_text, (self.width // 2 - ach_text.get_width() // 2, 100))
                # reset after a few frames
                if self.frame_count % 120 == 0:  # 2 seconds
                    self.new_achievement = None

        elif self.state == "GAME_OVER":
            game_over_text = self.large_font.render("Game Over", True, (255, 0, 0))
            score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
            high_score_text = self.font.render(f"High Score: {self.high_score}", True, (255, 255, 255))
            restart_text = self.font.render("Press SPACE to Restart", True, (255, 255, 255))

            self.screen.blit(game_over_text, (self.width // 2 - game_over_text.get_width() // 2, 200))
            self.screen.blit(score_text, (self.width // 2 - score_text.get_width() // 2, 250))
            self.screen.blit(high_score_text, (self.width // 2 - high_score_text.get_width() // 2, 280))
            self.screen.blit(restart_text, (self.width // 2 - restart_text.get_width() // 2, 330))

        elif self.state == "SETUP":
            setup_text = self.large_font.render("Setup", True, (255, 255, 255))
            self.screen.blit(setup_text, (self.width // 2 - setup_text.get_width() // 2, 150))

            # HIỂN THỊ TÊN CHIM - Lấy từ bird_names
            bird_name = self.bird_names[self.selected_bird]
            bird_text = self.font.render(f"Bird: {bird_name}", True, (255, 255, 255))
            self.screen.blit(bird_text, (self.width // 2 - bird_text.get_width() // 2, 250))
            current_bird_type = self.bird_types[self.selected_bird]
            
         

            # HIỂN THỊ PREVIEW BIRD - HỖ TRỢ CẢ LIST VÀ STRING
            try:
                if isinstance(current_bird_type, list):
                    # Hiển thị frame đầu tiên cho animation birds
                    preview_img = pygame.image.load(current_bird_type[0]).convert_alpha()
                else:
                    # Hiển thị ảnh cho single frame birds
                    preview_img = pygame.image.load(current_bird_type).convert_alpha()
                
                # Scale lớn hơn để preview
                preview_scaled = pygame.transform.scale(preview_img, (68, 48))
                self.screen.blit(preview_scaled, (self.width // 2 - preview_scaled.get_width() // 2, 275))
            except Exception as e:
                print(f"Error loading preview: {e}")

            diff_text = self.font.render(f"Difficulty: {self.difficulties[self.selected_difficulty]}", True, (255, 255, 255))
            self.screen.blit(diff_text, (self.width // 2 - diff_text.get_width() // 2, 380))

            hints = [
                "Use ← → to change bird",
                "Use ↑ ↓ to change difficulty",
                "Press SPACE to return to menu"
            ]

            for i, line in enumerate(hints):
                hint_text = self.font.render(line, True, (255, 255, 0))
                self.screen.blit(hint_text, (self.width // 2 - hint_text.get_width() // 2, 450 + i * 30))