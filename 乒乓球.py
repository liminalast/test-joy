import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 常数定义
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 136)
RED = (255, 107, 107)
CYAN = (0, 200, 255)

class Paddle:
    """球拍类"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 15
        self.height = 100
        self.speed = 7
        self.dy = 0
    
    def draw(self, screen):
        """绘制球拍"""
        pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))
        # 添加发光效果
        pygame.draw.rect(screen, (0, 200, 100), (self.x, self.y, self.width, self. height), 3)
    
    def update(self):
        """更新球拍位置"""
        self.y += self.dy
        # 限制球拍在屏幕内
        if self.y < 0:
            self.y = 0
        elif self.y + self.height > SCREEN_HEIGHT:
            self.y = SCREEN_HEIGHT - self.height
    
    def reset_position(self):
        """重置球拍位置"""
        self.y = SCREEN_HEIGHT // 2 - self.height // 2
        self.dy = 0


class Ball:
    """球类"""
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.size = 10
        self.speed_x = 5
        self.speed_y = 5
        self.max_speed = 8
    
    def draw(self, screen):
        """绘制球"""
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size)
        # 添加发光效果
        pygame. draw.circle(screen, (255, 150, 150), (int(self.x), int(self.y)), self.size + 3, 2)
    
    def update(self):
        """更新球的位置"""
        self.x += self.speed_x
        self.y += self.speed_y
        
        # 与上下墙壁碰撞
        if self.y - self.size < 0 or self.y + self.size > SCREEN_HEIGHT:
            self.speed_y = -self.speed_y
            # 防止球卡在墙内
            if self.y - self.size < 0:
                self.y = self.size
            else:
                self.y = SCREEN_HEIGHT - self.size
    
    def check_paddle_collision(self, paddle):
        """检查与球拍的碰撞"""
        # 球的矩形区域
        ball_rect = pygame.Rect(self.x - self.size, self.y - self.size, 
                               self.size * 2, self.size * 2)
        # 球拍的矩形区域
        paddle_rect = pygame. Rect(paddle.x, paddle.y, paddle.width, paddle.height)
        
        if ball_rect.colliderect(paddle_rect):
            # 计算球与球拍碰撞点的位置
            # 用来添加旋转效果（spin）
            collision_point = (self.y - (paddle.y + paddle.height / 2)) / (paddle.height / 2)
            
            # 改变球的方向
            if self.speed_x > 0:  # 与右球拍碰撞
                self.speed_x = -abs(self.speed_x)
                self.x = paddle.x - self.size
            else:  # 与左球拍碰撞
                self.speed_x = abs(self.speed_x)
                self.x = paddle.x + paddle.width + self.size
            
            # 添加旋转效果
            self.speed_y = collision_point * 5
            
            # 逐渐提高球速（最高不超过 max_speed）
            speed = abs(self.speed_x)
            if speed < self.max_speed:
                speed += 0.3
                self.speed_x = self.speed_x / abs(self.speed_x) * speed
            
            return True
        return False
    
    def reset(self):
        """重置球的位置和速度"""
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.speed_x = random.choice([-1, 1]) * 5
        self.speed_y = random.uniform(-4, 4)
    
    def is_out_of_bounds(self):
        """检查球是否超出边界"""
        if self.x < 0:
            return "left"
        elif self.x > SCREEN_WIDTH:
            return "right"
        return None


class PongGame:
    """乒乓球游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display. set_caption("Pong Game - Python")
        self.clock = pygame. time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 40)
        self.font_small = pygame.font.Font(None, 24)
        
        # 初始化游戏对象
        self.player = Paddle(30, SCREEN_HEIGHT // 2 - 50)
        self.ai = Paddle(SCREEN_WIDTH - 45, SCREEN_HEIGHT // 2 - 50)
        self.ball = Ball()
        
        # 分数
        self.player_score = 0
        self.ai_score = 0
        
        # 鼠标位置
        self.mouse_y = SCREEN_HEIGHT // 2
        
        # AI 参数 - 削弱设置
        self.ai_reaction_counter = 0  # AI 反应计时器
        self.ai_reaction_delay = 15   # AI 反应延迟（帧数）- 增加这个值使 AI 更慢
        self.ai_dead_zone = 80        # AI 死区（球距离球拍超过这个距离才会移动）- 增加使 AI 反应更慢
        self.ai_move_speed = 3   # AI 移动速度 - 降低使 AI 球拍移动更慢
        
        # 游戏状态
        self.running = True
        self.game_started = False
    
    def handle_events(self):
        """处理事件"""
        for event in pygame. event.get():
            if event.type == pygame.QUIT:  
                self.running = False
            elif event.type == pygame. KEYDOWN:
                if event.key == pygame.K_UP:  
                    self.player. dy = -self.player.speed
                elif event.key == pygame.K_DOWN: 
                    self.player.dy = self.player.speed
                elif event.key == pygame.K_SPACE:
                    self.game_started = True
                elif event.key == pygame.K_r:
                    self.reset_game()
            elif event.type == pygame. KEYUP:
                if event.key in [pygame.K_UP, pygame.K_DOWN]:
                    self.player.dy = 0
            elif event.type == pygame. MOUSEMOTION:
                # 使用鼠标控制球拍
                self.mouse_y = event.pos[1]
                self.player.y = self.mouse_y - self.player.height // 2
                # 限制在屏幕内
                if self.player.y < 0:
                    self.player. y = 0
                elif self.player.y + self.player.height > SCREEN_HEIGHT:  
                    self.player. y = SCREEN_HEIGHT - self.player.height
    
    def update(self):
        """更新游戏逻辑"""
        if not self.game_started:
            return
        
        # 更新球拍
        self.player.update()
        
        # AI 球拍逻辑 - 削弱版本
        self.ai_reaction_counter += 1
        
        # 只在反应延迟后才更新 AI 决策
        if self.ai_reaction_counter >= self.ai_reaction_delay:
            self.ai_reaction_counter = 0
            
            ai_center = self.ai.y + self.ai.height / 2
            ball_center = self.ball.y
            
            # 增加死区 - AI 只有在球离开较远时才会移动
            if ai_center < ball_center - self.ai_dead_zone:
                self. ai.dy = self.ai_move_speed
            elif ai_center > ball_center + self. ai_dead_zone:
                self.ai.dy = -self.ai_move_speed
            else:
                self.ai. dy = 0
        
        self.ai.update()
        
        # 更新球
        self.ball.update()
        
        # 检查与球拍的碰撞
        self.ball.check_paddle_collision(self.player)
        self.ball.check_paddle_collision(self.ai)
        
        # 检查球是否超出边界
        out_of_bounds = self.ball.is_out_of_bounds()
        if out_of_bounds == "left":
            self.ai_score += 1
            self.ball.reset()
        elif out_of_bounds == "right":  
            self.player_score += 1
            self.ball.reset()
    
    def draw(self):
        """绘制游戏画面"""
        # 清除屏幕
        self.screen.fill(BLACK)
        
        # 绘制中线
        for y in range(0, SCREEN_HEIGHT, 10):
            pygame.draw.line(self.screen, WHITE, (SCREEN_WIDTH // 2, y), 
                           (SCREEN_WIDTH // 2, y + 5), 2)
        
        # 绘制游戏对象
        self.player.draw(self.screen)
        self.ai.draw(self.screen)
        self.ball.draw(self.screen)
        
        # 绘制分数
        player_score_text = self.font_large.render(str(self.player_score), True, GREEN)
        ai_score_text = self.font_large.render(str(self.ai_score), True, CYAN)
        
        self.screen.blit(player_score_text, (SCREEN_WIDTH // 4, 30))
        self.screen.blit(ai_score_text, (3 * SCREEN_WIDTH // 4 - 30, 30))
        
        # 绘制标签
        player_label = self.font_small.render("PLAYER", True, GREEN)
        ai_label = self.font_small.render("AI (Easy)", True, CYAN)
        self.screen.blit(player_label, (SCREEN_WIDTH // 4 - 40, 80))
        self.screen.blit(ai_label, (3 * SCREEN_WIDTH // 4 - 30, 80))
        
        # 如果游戏未开始，显示开始提示
        if not self.game_started:
            start_text = self.font_medium.render("Press SPACE to start", True, WHITE)
            self.screen.blit(start_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2))
        
        # 显示控制说明
        controls = [
            "Mouse: Move paddle up/down",
            "Arrow Keys: Alternative control",
            "R: Reset game",
            "AI Difficulty: Easy"
        ]
        for i, control in enumerate(controls):
            control_text = self.font_small.render(control, True, (150, 150, 150))
            self.screen.blit(control_text, (20, SCREEN_HEIGHT - 130 + i * 30))
        
        # 更新显示
        pygame.display.flip()
    
    def reset_game(self):
        """重置游戏"""
        self.player_score = 0
        self. ai_score = 0
        self.ball.reset()
        self.player.reset_position()
        self.ai.reset_position()
        self.game_started = False
    
    def run(self):
        """运行游戏"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__": 
    game = PongGame()
    game.run()