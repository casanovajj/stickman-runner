import pygame
import random
import sys
import math

# Initialize pygame modules
pygame.init()

# ---------------- Game Constants ----------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
FPS = 60 # Frames per second

# ---------------- Themes Dictionary ----------------
THEMES = {
    "Day": {
        "bg": (135, 206, 235),     
        "ground": (34, 139, 34),   
        "player": (0, 0, 0),       
        "obstacle": (200, 0, 0),   
        "text": (0, 0, 0)          
    },
    "Night": {
        "bg": (10, 10, 40),        
        "ground": (50, 50, 50),    
        "player": (255, 255, 255), 
        "obstacle": (255, 165, 0), 
        "text": (255, 255, 255)    
    },
    "Neon Retro": {
        "bg": (10, 10, 10),        
        "ground": (0, 255, 255),   
        "player": (57, 255, 20),   
        "obstacle": (255, 20, 147),
        "text": (255, 255, 0)      
    },
    "Cybercity": {
        "bg": (15, 5, 30),         
        "ground": (0, 255, 170),   
        "player": (255, 0, 128),   
        "obstacle": (0, 255, 255), 
        "text": (255, 0, 255)      
    }
}

# ---------------- Display Setup ----------------
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Endless Stickman Runner - Themes Edition")
clock = pygame.time.Clock()

font_large = pygame.font.SysFont("Arial", 40, bold=True)
font_small = pygame.font.SysFont("Arial", 28)

# ---------------- Classes ----------------
class Player(pygame.sprite.Sprite):
    def __init__(self, theme_colors):
        super().__init__()
        self.image = pygame.Surface((40, 80), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.midbottom = (100, SCREEN_HEIGHT - 50)
        self.theme_colors = theme_colors
        self.gravity = 0
        self.jump_power = -16
        self.is_jumping = False
        self.animation_timer = 0
        self.has_sword = False
        self.is_attacking = False
        self.attack_timer = 0

    def update(self, obstacles_group=None):
        self.gravity += 0.8  
        self.rect.y += int(self.gravity)

        if self.rect.bottom >= SCREEN_HEIGHT - 50:
            self.rect.bottom = SCREEN_HEIGHT - 50
            self.gravity = 0
            self.is_jumping = False

        if self.is_attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.is_attacking = False
            elif obstacles_group:
                attack_rect = pygame.Rect(self.rect.x + 35, self.rect.y + 10, 50, 60)
                for obs in obstacles_group:
                    if attack_rect.colliderect(obs.rect):
                        obs.kill()

        self.draw_stickman()
        
    def attack(self):
        if self.has_sword and not self.is_attacking:
            self.is_attacking = True
            self.attack_timer = 15

    def draw_sword(self, surface):
        if not self.has_sword:
            return
            
        if self.is_jumping:
            hand_x, hand_y = self.rect.x + 35, self.rect.y + 15
        else:
            hand_x, hand_y = self.rect.x + 35, self.rect.y + 45
            
        theme_is_cyber = (self.theme_colors['bg'] == (15, 5, 30))
        sword_color = (0, 255, 255) if theme_is_cyber else (255, 50, 50) 
        glow_color = (255, 255, 255) if theme_is_cyber else None
        
        if self.is_attacking:
            end_x, end_y = hand_x + 40, hand_y + 5
            hand_x += 5
            hand_y += 5
        else:
            end_x, end_y = hand_x + 15, hand_y - 30
            hand_x -= 5
            hand_y -= 5

        pygame.draw.line(surface, (139, 69, 19), (hand_x, hand_y), (hand_x - 5, hand_y - 5), 4)

        if glow_color:
            pygame.draw.line(surface, sword_color, (hand_x, hand_y), (end_x, end_y), 6)
            pygame.draw.line(surface, glow_color, (hand_x, hand_y), (end_x, end_y), 2)
        else:
            pygame.draw.line(surface, sword_color, (hand_x, hand_y), (end_x, end_y), 4)

    def draw_stickman(self):
        self.image.fill((0, 0, 0, 0)) 
        color = self.theme_colors['player']
        pygame.draw.circle(self.image, color, (20, 15), 10, 2)
        pygame.draw.line(self.image, color, (20, 25), (20, 50), 2)
        if self.is_jumping:
            pygame.draw.line(self.image, color, (20, 35), (5, 15), 2)
            pygame.draw.line(self.image, color, (20, 35), (35, 15), 2)
            pygame.draw.line(self.image, color, (20, 50), (10, 70), 2)
            pygame.draw.line(self.image, color, (20, 50), (30, 70), 2)
        else:
            pygame.draw.line(self.image, color, (20, 35), (5, 45), 2)
            pygame.draw.line(self.image, color, (20, 35), (35, 45), 2)
            self.animation_timer += 0.4
            leg_spread = math.sin(self.animation_timer) * 15 
            pygame.draw.line(self.image, color, (20, 50), (20 - int(leg_spread), 80), 2)
            pygame.draw.line(self.image, color, (20, 50), (20 + int(leg_spread), 80), 2)

    def jump(self):
        if not self.is_jumping:
            self.gravity = self.jump_power
            self.is_jumping = True

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, theme_colors, speed, time_elapsed=0):
        super().__init__()
        self.type = random.choice(["icecream", "bomb", "grenade"])
        self.theme_colors = theme_colors
        self.speed = speed
        
        self.width = 40
        self.height = 40
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        
        self.base_y = SCREEN_HEIGHT - 50
        self.rect.bottomleft = (SCREEN_WIDTH + random.randint(50, 200), self.base_y)
        
        self.time_offset = time_elapsed
        self.bounce_timer = random.uniform(0, math.pi)
        self.draw_shape()

    def draw_shape(self):
        self.image.fill((0, 0, 0, 0))
        color = self.theme_colors['obstacle']
        if self.type == "icecream":
            pygame.draw.polygon(self.image, (210, 180, 140), [(10, 15), (30, 15), (20, 40)])
            pygame.draw.circle(self.image, color, (20, 15), 10)
        elif self.type == "bomb":
            pygame.draw.circle(self.image, color, (20, 25), 15)
            pygame.draw.line(self.image, (150, 150, 150), (20, 10), (25, 0), 2)
            pygame.draw.circle(self.image, (255, 100, 0), (25, 0), 3)
        elif self.type == "grenade":
            pygame.draw.ellipse(self.image, color, (10, 10, 20, 30))
            pygame.draw.arc(self.image, (200, 200, 200), (15, 0, 10, 10), 0, math.pi, 2)

    def update(self):
        self.rect.x -= self.speed
        
        if self.type == "bomb":
            self.rect.y = self.base_y - self.height
        elif self.type == "grenade":
            self.bounce_timer += 0.15
            self.rect.y = self.base_y - self.height - abs(math.sin(self.bounce_timer) * 80)
        elif self.type == "icecream":
            self.time_offset += 0.1
            self.rect.y = self.base_y - self.height - 30 + math.sin(self.time_offset) * 40

        if self.rect.right < 0:
            self.kill()

class RetroBuilding:
    def __init__(self, x_pos, speed=2, layer=1):
        self.width = random.randint(50, 120)
        self.height = random.randint(100, 300)
        self.x = float(x_pos)
        self.y = SCREEN_HEIGHT - 50 - self.height
        self.layer = layer # 1 for background, 2 for foreground
        self.base_speed = speed * (0.3 if layer == 1 else 0.6)
        
        self.windows = []
        rows = self.height // 25
        cols = self.width // 25
        for r in range(rows):
            for c in range(cols):
                if random.random() > 0.6:
                    self.windows.append((c * 25 + 5, r * 25 + 5))

    def update(self, global_speed):
        self.x -= self.base_speed * (global_speed / 7)
        return self.x + self.width < 0

    def draw(self, screen, theme):
        if self.layer == 1:
            color = (30, 15, 45) 
            window_color = (150, 0, 150)
            outline_color = (0, 150, 150)
        else:
            color = (20, 5, 35) 
            window_color = theme['text']
            outline_color = theme['obstacle']
            
        rect = pygame.Rect(self.x, int(self.y), self.width, self.height)
        pygame.draw.rect(screen, color, rect)
        
        pygame.draw.rect(screen, outline_color, rect, 2)
        
        for wx, wy in self.windows:
            win_rect = pygame.Rect(self.x + wx, int(self.y) + wy, 15, 15)
            pygame.draw.rect(screen, window_color, win_rect)
            pygame.draw.rect(screen, (255, 255, 255), (self.x + wx + 2, int(self.y) + wy + 2, 4, 4))


class BackgroundManager:
    def __init__(self):
        self.buildings = []
        for i in range(12):
            self.buildings.append(RetroBuilding(i * 90, 7, 1))
            if i % 2 == 0:
                self.buildings.append(RetroBuilding(i * 140, 7, 2))

    def update_and_draw(self, screen, theme_name, theme_colors, global_speed, game_active):
        if theme_name != "Cybercity":
            return
            
        new_buildings = []
        for b in self.buildings:
            if game_active:
                if not b.update(global_speed):
                    new_buildings.append(b)
            else:
                new_buildings.append(b) 
            b.draw(screen, theme_colors)
            
        self.buildings = new_buildings
        
        if game_active:
            max_x_layer1 = max([b.x + b.width for b in self.buildings if b.layer == 1], default=0)
            max_x_layer2 = max([b.x + b.width for b in self.buildings if b.layer == 2], default=0)

            if max_x_layer1 < SCREEN_WIDTH + 100:
                self.buildings.append(RetroBuilding(max_x_layer1, 7, 1))
            if max_x_layer2 < SCREEN_WIDTH + 100:
                self.buildings.append(RetroBuilding(max_x_layer2, 7, 2))

# ---------------- Helper Functions ----------------
def display_text(surface, text, pos, font, color, center=False):
    shadow_surf = font.render(text, True, (0, 0, 0))
    text_surf = font.render(text, True, color)
    if center:
        shadow_rect = shadow_surf.get_rect(center=(pos[0]+2, pos[1]+2))
        text_rect = text_surf.get_rect(center=pos)
    else:
        shadow_rect = shadow_surf.get_rect(topleft=(pos[0]+2, pos[1]+2))
        text_rect = text_surf.get_rect(topleft=pos)
    surface.blit(shadow_surf, shadow_rect)
    surface.blit(text_surf, text_rect)

# ---------------- Main Game Loop ----------------
def main():
    theme_names = list(THEMES.keys())
    current_theme_idx = 0
    theme = THEMES[theme_names[current_theme_idx]]

    player = Player(theme)
    player_group = pygame.sprite.GroupSingle(player)
    
    obstacle_group = pygame.sprite.Group()
    
    bg_manager = BackgroundManager()
    
    score = 0
    game_active = False
    global_speed = 7
    spawn_counter = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if game_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        player.jump()
                    if event.key == pygame.K_z or event.key == pygame.K_RETURN:
                        player.attack()
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        game_active = True
                        obstacle_group.empty()
                        player.rect.midbottom = (100, SCREEN_HEIGHT - 50)
                        player.gravity = 0
                        player.has_sword = False
                        score = 0
                        global_speed = 7
                        spawn_counter = 0
                    
                    elif event.key == pygame.K_1:
                        current_theme_idx = 0
                    elif event.key == pygame.K_2:
                        current_theme_idx = 1
                    elif event.key == pygame.K_3:
                        current_theme_idx = 2
                    elif event.key == pygame.K_4:
                        current_theme_idx = 3
                    
                    theme = THEMES[theme_names[current_theme_idx]]
                    player.theme_colors = theme
                    player.draw_stickman() 

        screen.fill(theme['bg'])
        
        current_t = theme_names[current_theme_idx]
        bg_manager.update_and_draw(screen, current_t, theme, global_speed, game_active)
        
        pygame.draw.rect(screen, theme['ground'], (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        
        if game_active:
            score += 0.1
            level = int(score / 50) + 1
            if level >= 5:
                player.has_sword = True
                
            global_speed = 7 + (score / 150)
            
            spawn_counter += 1
            spawn_threshold = max(40, 100 - int(score / 10))
            if spawn_counter >= spawn_threshold:
                obstacle_group.add(Obstacle(theme, global_speed, spawn_counter))
                spawn_counter = 0

            player_group.update(obstacle_group)
            obstacle_group.update()
            
            player_group.draw(screen)
            player.draw_sword(screen)
            obstacle_group.draw(screen)
            
            display_text(screen, f"Score: {int(score)}", (20, 20), font_large, theme['text'])
            display_text(screen, f"Level: {level}", (20, 60), font_small, theme['text'])
            
            if pygame.sprite.spritecollide(player_group.sprite, obstacle_group, False, pygame.sprite.collide_rect_ratio(0.8)):
                game_active = False
        else:
            player.draw_stickman()
            player_group.draw(screen)

            display_text(screen, "Stickman Runner", (SCREEN_WIDTH/2, 60), font_large, theme['text'], center=True)
            
            if score > 0:
                display_text(screen, f"Final Score: {int(score)}", (SCREEN_WIDTH/2, 110), font_small, theme['text'], center=True)
                
            display_text(screen, "Press SPACE to Start", (SCREEN_WIDTH/2, 160), font_small, theme['text'], center=True)
            display_text(screen, "(Reach Level 5 for a Sword! Press Z or ENTER to attack)", (SCREEN_WIDTH/2, 195), font_small, theme['text'], center=True)
            
            display_text(screen, "--- Themes ---", (SCREEN_WIDTH/2, 230), font_small, theme['text'], center=True)
            display_text(screen, "1: Day | 2: Night | 3: Neon Retro | 4: Cybercity", (SCREEN_WIDTH/2, 270), font_small, theme['text'], center=True)
            
            current_t = theme_names[current_theme_idx]
            display_text(screen, f"[ Selected: {current_t} ]", (SCREEN_WIDTH/2, 310), font_small, theme['text'], center=True)

        pygame.display.update()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
