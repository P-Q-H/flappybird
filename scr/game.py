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
        self.font = pygame.font.SysFont("Arial", 30)
        self.large_font = pygame.font.SysFont("Arial", 50)
        
        # Sửa lỗi AttributeError: Khai báo đầy đủ các biến điều khiển hiệu ứng
        self.is_shaking = False   
        self.shake_timer = 0      
        self.is_invincible = False 
        self.invincible_timer = 0  

        # Trạng thái game
        self.state = "MENU"  # MENU, PLAYING, GAME_OVER

        # Load assets
        self.load_assets()
        
        # High score & Achievements
        self.high_score = self.load_high_score()
        self.achievements = self.load_achievements()
        self.new_achievement = None

        # Bird types & Difficulty
        self.bird_types = ["red", "blue", "yellow"]
        self.selected_bird = 0
        self.difficulties = ["Easy", "Medium", "Hard"]
        self.selected_difficulty = 1  # Medium
        self.menu_option = 0  # 0: start, 1: select bird, 2: difficulty

        self.reset_game()
        self.particles = []

    def load_assets(self):
        # Background
        try:
            self.background = pygame.image.load("../assets/images/background-black.png").convert()
            self.background = pygame.transform.scale(self.background, (self.width, self.height))
        except:
            self.background = pygame.Surface((self.width, self.height))
            self.background.fill((0, 0, 0))

        # Số cho điểm
        self.numbers = []
        for i in range(10):
            try:
                img = pygame.image.load(f"../assets/images/{i}.png").convert_alpha()
                self.numbers.append(img)
            except:
                # Nếu thiếu ảnh số thì tạo Surface tạm
                temp_surf = self.font.render(str(i), True, (255, 255, 255))
                self.numbers.append(temp_surf)

        # Âm thanh
        pygame.mixer.init()
        try:
            self.sounds = {
                'wing': pygame.mixer.Sound("../assets/sound/wing.wav"),
                'point': pygame.mixer.Sound("../assets/sound/point.wav"),
                'hit': pygame.mixer.Sound("../assets/sound/hit.wav"),
                'die': pygame.mixer.Sound("../assets/sound/die.wav"),
                'swoosh': pygame.mixer.Sound("../assets/sound/swoosh.wav")
            }
        except:
            print("Cảnh báo: Không tìm thấy một số file âm thanh.")
            self.sounds = {}

    def load_high_score(self):
        if not os.path.exists("highscore.txt"): return 0
        try:
            with open("highscore.txt", "r") as f:
                return int(f.read())
        except: return 0

    def save_high_score(self):
        with open("highscore.txt", "w") as f:
            f.write(str(self.high_score))

    def load_achievements(self):
        if not os.path.exists("achievements.txt"): return set()
        try:
            with open("achievements.txt", "r") as f:
                return set(line.strip() for line in f)
        except: return set()

    def save_achievements(self):
        with open("achievements.txt", "w") as f:
            for ach in self.achievements:
                f.write(ach + "\n")

    def check_achievements(self):
        changed = False
        checks = [(1, "First Pipe"), (10, "Score 10"), (50, "Score 50")]
        for score_req, name in checks:
            if self.score >= score_req and name not in self.achievements:
                self.achievements.add(name)
                self.new_achievement = name
                changed = True
        if changed: self.save_achievements()

    def set_difficulty(self):
        diff_settings = {0: (2, 0.4), 1: (3, 0.5), 2: (4, 0.6)}
        self.pipe_speed, self.gravity = diff_settings[self.selected_difficulty]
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
        self.is_invincible = False
        self.is_shaking = False

    def handle_event(self, event):
        if self.state == "MENU":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.menu_option == 0:
                        self.state = "PLAYING"
                        if 'swoosh' in self.sounds: self.sounds['swoosh'].play()
                        self.set_difficulty()
                    elif self.menu_option == 1:
                        self.selected_bird = (self.selected_bird + 1) % len(self.bird_types)
                        self.bird = Bird(100, 300, self.bird_types[self.selected_bird])
                    elif self.menu_option == 2:
                        self.selected_difficulty = (self.selected_difficulty + 1) % len(self.difficulties)
                elif event.key in [pygame.K_UP, pygame.K_DOWN]:
                    move = -1 if event.key == pygame.K_UP else 1
                    self.menu_option = (self.menu_option + move) % 3
                elif event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    move = -1 if event.key == pygame.K_LEFT else 1
                    if self.menu_option == 1:
                        self.selected_bird = (self.selected_bird + move) % len(self.bird_types)
                        self.bird = Bird(100, 300, self.bird_types[self.selected_bird])
                    elif self.menu_option == 2:
                        self.selected_difficulty = (self.selected_difficulty + move) % len(self.difficulties)

        elif self.state == "PLAYING":
            self.bird.handle_event(event)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if 'wing' in self.sounds: self.sounds['wing'].play()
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

            # Tăng tốc độ theo thời gian
            if self.frame_count % 600 == 0: self.pipe_speed += 0.2

            # Cập nhật Ground
            self.ground.speed = self.pipe_speed
            self.ground.update()

            # Cập nhật Pipes
            for pipe in self.pipes[:]:
                pipe.speed = self.pipe_speed
                pipe.update()
                
                # Tính điểm khi vượt qua ống
                if not pipe.passed and pipe.x < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    if 'point' in self.sounds: self.sounds['point'].play()
                    self.check_achievements()

                if pipe.off_screen(): self.pipes.remove(pipe)

            # Tạo ống mới
            if len(self.pipes) == 0 or self.pipes[-1].x < self.width - 250:
                gap_y = random.randint(150, 450)
                self.pipes.append(Pipe(self.width, gap_y))
                if random.random() < 0.15: # 15% ra powerup
                    self.powerups.append(PowerUp(self.width, random.randint(200, 400)))

            # Cập nhật Powerups & Va chạm Powerup
            for pu in self.powerups[:]:
                pu.update()
                if pu.rect.colliderect(self.bird.get_rect()):
                    self.powerups.remove(pu)
                    self.is_invincible = True
                    self.bird_power = "Shield"
                    self.power_timer = 300 # 5 giây
                    if 'point' in self.sounds: self.sounds['point'].play()
                    self.bird.image.set_alpha(150) # Làm mờ chim khi bất tử
                elif pu.off_screen():
                    self.powerups.remove(pu)

            # Xử lý thời gian Bất tử
            if self.is_invincible:
                self.power_timer -= 1
                if self.power_timer <= 0:
                    self.is_invincible = False
                    self.bird_power = None
                    self.bird.image.set_alpha(255)

            # Kiểm tra va chạm Pipe (Chỉ khi không bất tử)
            if not self.is_invincible:
                for pipe in self.pipes:
                    if pipe.collides_with(self.bird):
                        self.trigger_death()

            # Kiểm tra va chạm mặt đất
            if self.bird.y + self.bird.image.get_height() >= self.ground.y:
                self.trigger_death()

            # Update particles
            for p in self.particles[:]:
                p.update()
                if p.alpha <= 0: self.particles.remove(p)

    def trigger_death(self):
        self.is_shaking = True
        self.shake_timer = 15
        self.game_over()

    def game_over(self):
        if 'hit' in self.sounds: self.sounds['hit'].play()
        pygame.time.wait(400)
        if 'die' in self.sounds: self.sounds['die'].play()
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.state = "GAME_OVER"

    def draw_score(self, score, x, y):
        score_str = str(score)
        total_width = sum(self.numbers[int(d)].get_width() for d in score_str)
        curr_x = x - total_width // 2
        for digit in score_str:
            img = self.numbers[int(digit)]
            self.screen.blit(img, (curr_x, y))
            curr_x += img.get_width()

    def draw(self):
        # Màu nền theo điểm
        if self.score < 10: bg_color = (135, 206, 235)
        elif self.score < 20: bg_color = (70, 130, 180)
        else: bg_color = (25, 25, 112)
        self.screen.fill(bg_color)

        if self.state == "MENU":
            # 1. Vẽ tiêu đề Game
            title = self.large_font.render("FLAPPY BIRD DAY", True, (255, 255, 255))
            self.screen.blit(title, (self.width//2 - title.get_width()//2, 80))
            
            # 2. Danh sách các dòng Menu
            # Dùng menu_option để biết đang chọn dòng nào để tô màu vàng
            opts = ["START GAME", "SELECT BIRD", "DIFFICULTY"]
            
            for i, opt in enumerate(opts):
                # Nếu đang chọn dòng này thì tô màu Vàng, không thì màu Trắng
                color = (255, 255, 0) if i == self.menu_option else (255, 255, 255)
                
                # Hiển thị thêm giá trị cụ thể bên cạnh tiêu đề Menu
                display_text = opt
                if i == 1: # Dòng Select Bird
                    display_text += f": < {self.bird_types[self.selected_bird].upper()} >"
                elif i == 2: # Dòng Difficulty
                    display_text += f": < {self.difficulties[self.selected_difficulty].upper()} >"
                
                # Thêm dấu mũi tên chỉ vào dòng đang chọn
                prefix = "> " if i == self.menu_option else "  "
                menu_render = self.font.render(f"{prefix}{display_text}", True, color)
                
                # Vẽ ra màn hình (tọa độ y tăng dần theo i)
                self.screen.blit(menu_render, (self.width//2 - menu_render.get_width()//2, 220 + i * 50))

            # 3. Vẽ con chim đang chọn ở giữa để xem trước (Preview)
            # Điều này giúp Menu sinh động hơn
            self.bird.x = self.width // 2 - 20
            self.bird.y = 420
            self.bird.draw(self.screen)

            # 4. Hướng dẫn sử dụng
            hint = self.font.render("Use Arrow Keys to Navigate & Space to Select", True, (200, 200, 200))
            self.screen.blit(hint, (self.width//2 - hint.get_width()//2, 530))
        elif self.state == "PLAYING":
            for pipe in self.pipes: pipe.draw(self.screen)
            self.ground.draw(self.screen)
            for pu in self.powerups: pu.draw(self.screen)
            self.bird.draw(self.screen)
            for p in self.particles: p.draw(self.screen)
            self.draw_score(self.score, self.width // 2, 50)
            
            if self.bird_power:
                p_text = self.font.render(f"{self.bird_power}: {self.power_timer//60}s", True, (0, 255, 0))
                self.screen.blit(p_text, (20, 20))
            
            if self.new_achievement:
                ach_text = self.font.render(f"Unlocked: {self.new_achievement}!", True, (255, 215, 0))
                self.screen.blit(ach_text, (self.width//2 - ach_text.get_width()//2, 120))
                if self.frame_count % 180 == 0: self.new_achievement = None

        elif self.state == "GAME_OVER":
            over_text = self.large_font.render("GAME OVER", True, (255, 0, 0))
            self.screen.blit(over_text, (self.width//2 - over_text.get_width()//2, 180))
            self.draw_score(self.score, self.width//2, 250)
            hs_text = self.font.render(f"Best: {self.high_score}", True, (255, 255, 255))
            self.screen.blit(hs_text, (self.width//2 - hs_text.get_width()//2, 320))
            res_text = self.font.render("Press SPACE to Menu", True, (200, 200, 200))
            self.screen.blit(res_text, (self.width//2 - res_text.get_width()//2, 400))