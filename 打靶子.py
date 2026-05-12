import pygame
import random
import math
import sys

# 初始化 Pygame
pygame.init()

# 常数定义
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60 

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 136)
RED = (255, 0, 0)
DARK_RED = (139, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 200, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)

class Target:
    """靶子类"""
    def __init__(self, x, y, size=40, health=1):
        self.x = x
        self.y = y
        self.size = size
        self.health = health
        self.max_health = health
        self. hit_cooldown = 0
        self. active = True
        
        # 运动参数
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.bounce_timer = random.randint(60, 200)
    
    def update(self):
        """更新靶子位置"""
        if not self.active:
            return
        
        # 移动靶子
        self. x += self.vx
        self.y += self.vy
        
        # 碰撞检测（边界反弹）
        if self. x - self.size < 150 or self.x + self. size > SCREEN_WIDTH - 50:
            self.vx = -self.vx
            self.x = max(150 + self.size, min(SCREEN_WIDTH - 50 - self.size, self.x))
        
        if self.y - self.size < 100 or self.y + self. size > SCREEN_HEIGHT - 100:
            self.vy = -self.vy
            self.y = max(100 + self.size, min(SCREEN_HEIGHT - 100 - self.size, self.y))
        
        # 随机改变方向
        self.bounce_timer -= 1
        if self.bounce_timer <= 0:
            self.vx += random.uniform(-1, 1)
            self.vy += random.uniform(-1, 1)
            # 限制最大速度
            speed = math.sqrt(self.vx**2 + self.vy**2)
            if speed > 4:
                self.vx = (self.vx / speed) * 4
                self.vy = (self.vy / speed) * 4
            self. bounce_timer = random.randint(60, 200)
        
        # 冷却时间
        if self.hit_cooldown > 0:
            self.hit_cooldown -= 1
    
    def draw(self, screen):
        """绘制靶子"""
        if not self.active:
            return
        
        # 外圈（红色或绿色取决于血量）
        color = RED if self.health == self.max_health else YELLOW
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)
        
        # 内圈（白色）
        pygame.draw. circle(screen, WHITE, (int(self.x), int(self.y)), self.size - 8)
        
        # 中心点（黑色）
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), 6)
        
        # 绘制血条（如果受伤）
        if self.health < self.max_health:
            bar_width = self.size * 2
            bar_height = 6
            bar_x = self. x - bar_width // 2
            bar_y = self. y - self.size - 15
            
            # 背景条
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
            # 血条
            health_width = (self.health / self.max_health) * bar_width
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))
    
    def hit(self, damage=1):
        """靶子被击中"""
        if self.hit_cooldown <= 0:
            self.health -= damage
            self.hit_cooldown = 10
            
            if self.health <= 0:
                self.active = False
                return True
        return False
    
    def is_hit_by(self, x, y, radius=15):
        """检查是否被击中"""
        distance = math.sqrt((self.x - x)**2 + (self.y - y)**2)
        return distance < self.size + radius


class Bullet:
    """子弹类"""
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 15
        self.vx = math.cos(angle) * self.speed
        self. vy = math.sin(angle) * self.speed
        self.lifetime = 120  # 2秒
    
    def update(self):
        """更新子弹位置"""
        self.x += self.vx
        self.y += self. vy
        self.lifetime -= 1
    
    def draw(self, screen):
        """绘制子弹"""
        if 0 <= self.x <= SCREEN_WIDTH and 0 <= self.y <= SCREEN_HEIGHT:
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 4)
            # 子弹轨迹
            tail_x = self.x - self.vx * 0.3
            tail_y = self. y - self.vy * 0.3
            pygame.draw.line(screen, YELLOW, (int(self.x), int(self.y)), 
                           (int(tail_x), int(tail_y)), 2)
    
    def is_active(self):
        """检查子弹是否仍然活跃"""
        return self.lifetime > 0 and (0 <= self.x <= SCREEN_WIDTH and 0 <= self.y <= SCREEN_HEIGHT)


class Gun:
    """枪类"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.length = 60
        self.width = 15
        self.angle = 0
        self.cooldown = 0
        self. fire_rate = 5  # 帧数
    
    def update_aim(self, target_x, target_y):
        """更新瞄准角度"""
        dx = target_x - self.x
        dy = target_y - self.y
        self.angle = math.atan2(dy, dx)
    
    def can_fire(self):
        """检查是否可以射击"""
        return self.cooldown <= 0
    
    def fire(self):
        """射击"""
        if self.can_fire():
            self.cooldown = self.fire_rate
            # 枪口位置
            gun_end_x = self.x + math.cos(self.angle) * self.length
            gun_end_y = self.y + math.sin(self.angle) * self.length
            return Bullet(gun_end_x, gun_end_y, self. angle)
        return None
    
    def update(self):
        """更新冷却时间"""
        if self.cooldown > 0:
            self.cooldown -= 1
    
    def draw(self, screen):
        """绘制枪"""
        # 枪的端点
        gun_end_x = self.x + math.cos(self.angle) * self.length
        gun_end_y = self.y + math.sin(self.angle) * self.length
        
        # 绘制枪管
        pygame.draw.line(screen, GRAY, (self.x, self. y), (gun_end_x, gun_end_y), self.width)
        
        # 绘制枪把（圆形）
        pygame.draw.circle(screen, DARK_GRAY, (int(self.x), int(self.y)), 12)
        
        # 绘制准星
        crosshair_size = 20
        pygame.draw.line(screen, GREEN, 
                        (gun_end_x - crosshair_size, gun_end_y),
                        (gun_end_x + crosshair_size, gun_end_y), 2)
        pygame.draw.line(screen, GREEN,
                        (gun_end_x, gun_end_y - crosshair_size),
                        (gun_end_x, gun_end_y + crosshair_size), 2)
        pygame.draw.circle(screen, GREEN, (int(gun_end_x), int(gun_end_y)), 4, 1)


class ShootingGame:
    """射击游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("FPS Shooting Game - Target Practice")
        self.clock = pygame.time.Clock()
        
        # 字体
        self.font_large = pygame.font.Font(None, 60)
        self.font_medium = pygame.font.Font(None, 40)
        self.font_small = pygame.font. Font(None, 24)
        
        # 游戏对象
        self.gun = Gun(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.targets = []
        self.bullets = []
        
        # 游戏统计
        self.score = 0
        self.targets_destroyed = 0
        self.shots_fired = 0
        self.accuracy = 0.0
        self.time_elapsed = 0
        
        # 游戏状态
        self. running = True
        self.game_started = False
        self.game_over = False
        self. game_time = 60 * FPS  # 60秒游戏时间
        
        # 生成初始靶子
        self.spawn_wave()
    
    def spawn_wave(self):
        """生成一波靶子"""
        num_targets = 3 + (self.targets_destroyed // 5)  # 随着分数增加难度
        for _ in range(num_targets):
            x = random.randint(200, SCREEN_WIDTH - 100)
            y = random.randint(150, SCREEN_HEIGHT - 200)
            health = 1 + (self.targets_destroyed // 10)  # 靶子生命值增加
            self.targets.append(Target(x, y, size=35, health=health))
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event. type == pygame.QUIT: 
                self.running = False
            elif event.type == pygame. KEYDOWN:
                if event. key == pygame.K_SPACE:
                    if not self.game_started:
                        self.game_started = True
                    elif self.game_over:
                        self.reset_game()
                elif event. key == pygame.K_ESCAPE:
                    self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.game_started and not self.game_over:  # 左键点击
                    bullet = self.gun.fire()
                    if bullet:
                        self.bullets.append(bullet)
                        self.shots_fired += 1
    
    def update(self):
        """更新游戏逻辑"""
        if not self.game_started or self.game_over:
            return
        
        # 获取鼠标位置用于瞄准
        mouse_x, mouse_y = pygame.mouse.get_pos()
        
        # 更新枪的瞄准
        self.gun.update_aim(mouse_x, mouse_y)
        self.gun.update()
        
        # 更新靶子
        for target in self.targets:
            target.update()
        
        # 更新子弹
        for bullet in self.bullets[: ]:
            bullet.update()
            
            # 检查子弹是否击中靶子
            hit = False
            for target in self.targets:
                if target.active and target.is_hit_by(bullet.x, bullet.y):
                    if target.hit():
                        self.targets_destroyed += 1
                        self. score += 100 * target.max_health
                    self.bullets.remove(bullet)
                    hit = True
                    break
            
            # 移除过期的子弹
            if not bullet.is_active() and bullet in self.bullets:
                self. bullets.remove(bullet)
        
        # 检查是否所有靶子都被消灭
        if all(not t.active for t in self.targets):
            self.spawn_wave()
        
        # 更新时间
        self.game_time -= 1
        if self.game_time <= 0:
            self.game_over = True
        
        # 计算精准度
        if self.shots_fired > 0:
            self.accuracy = (self.targets_destroyed / self.shots_fired) * 100
    
    def draw(self):
        """绘制游戏画面"""
        # 清除屏幕
        self.screen.fill(DARK_GRAY)
        
        # 绘制游戏区域背景
        pygame.draw.rect(self.screen, BLACK, (150, 100, SCREEN_WIDTH - 200, SCREEN_HEIGHT - 200))
        
        # 绘制网格背景
        grid_color = (30, 30, 30)
        for x in range(150, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, grid_color, (x, 100), (x, SCREEN_HEIGHT - 100))
        for y in range(100, SCREEN_HEIGHT, 50):
            pygame.draw.line(self.screen, grid_color, (150, y), (SCREEN_WIDTH - 50, y))
        
        if not self.game_started:
            # 开始画面
            title = self.font_large.render("FPS TARGET PRACTICE", True, GREEN)
            subtitle = self.font_medium.render("Press SPACE to start", True, WHITE)
            instructions = [
                "Move mouse to aim",
                "Click to shoot",
                "Destroy all targets in 60 seconds"
            ]
            
            self.screen.blit(title, (SCREEN_WIDTH // 2 - 350, SCREEN_HEIGHT // 2 - 150))
            self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 50))
            
            for i, instruction in enumerate(instructions):
                text = self. font_small.render(instruction, True, CYAN)
                self.screen.blit(text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 + 50 + i * 40))
        else:
            # 游戏中
            # 绘制靶子
            for target in self.targets:
                target.draw(self.screen)
            
            # 绘制子弹
            for bullet in self. bullets:
                bullet.draw(self.screen)
            
            # 绘制枪和准星
            self.gun. draw(self.screen)
            
            # 绘制HUD
            # 分数
            score_text = self.font_medium.render(f"Score: {self.score}", True, GREEN)
            self.screen.blit(score_text, (20, 20))
            
            # 时间
            remaining_time = max(0, self.game_time // FPS)
            time_text = self. font_medium.render(f"Time: {remaining_time}s", True, YELLOW if remaining_time > 10 else RED)
            self.screen.blit(time_text, (20, 70))
            
            # 统计信息
            stats = [
                f"Targets:  {self.targets_destroyed}",
                f"Shots:  {self.shots_fired}",
                f"Accuracy: {self.accuracy:.1f}%",
                f"Active:  {sum(1 for t in self. targets if t.active)}"
            ]
            
            for i, stat in enumerate(stats):
                stat_text = self.font_small.render(stat, True, CYAN)
                self.screen. blit(stat_text, (SCREEN_WIDTH - 250, 20 + i * 35))
            
            # 游戏结束
            if self.game_over:
                # 半透明黑色覆盖层
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                overlay.set_alpha(128)
                overlay. fill(BLACK)
                self. screen.blit(overlay, (0, 0))
                
                # 游戏结束文本
                game_over_text = self.font_large.render("GAME OVER", True, RED)
                final_score = self.font_medium.render(f"Final Score: {self. score}", True, GREEN)
                final_stats = [
                    f"Targets Destroyed: {self.targets_destroyed}",
                    f"Total Shots: {self.shots_fired}",
                    f"Accuracy: {self.accuracy:. 1f}%",
                    "Press SPACE to play again"
                ]
                
                self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150))
                self.screen.blit(final_score, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 50))
                
                for i, stat in enumerate(final_stats):
                    stat_text = self.font_small.render(stat, True, CYAN)
                    self.screen.blit(stat_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 + 50 + i * 40))
        
        # 更新显示
        pygame.display.flip()
    
    def reset_game(self):
        """重置游戏"""
        self.gun = Gun(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.targets = []
        self.bullets = []
        self.score = 0
        self.targets_destroyed = 0
        self.shots_fired = 0
        self.accuracy = 0.0
        self.game_time = 60 * FPS
        self.game_started = False
        self.game_over = False
        self.spawn_wave()
    
    def run(self):
        """运行游戏"""
        while self.running:
            self. handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = ShootingGame()
    game.run()