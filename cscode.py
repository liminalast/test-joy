import pygame
import math
import random
import sys

# 初始化 Pygame
pygame.init()

# 常数定义
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 900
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
ORANGE = (255, 165, 0)
LIGHT_BLUE = (100, 149, 237)
SKY_BLUE = (135, 206, 235)
FLOOR_COLOR = (80, 80, 80)

class Wall:
    """墙壁类"""
    def __init__(self, x1, y1, x2, y2, color=(150, 150, 150)):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.color = color
    
    def get_distance_and_intersection(self, start_x, start_y, angle):
        """使用光线投射计算与墙的交点"""
        try:
            # 光线方向
            ray_length = 5000
            ray_x = start_x + math.cos(angle) * ray_length
            ray_y = start_y + math.sin(angle) * ray_length
            
            # 检查光线与线段是否相交
            intersection = self._line_intersection(
                start_x, start_y, ray_x, ray_y,
                self.x1, self.y1, self.x2, self.y2
            )
            
            if intersection:  
                ix, iy = intersection
                distance = math.sqrt((ix - start_x)**2 + (iy - start_y)**2)
                return distance, self. color
            
            return None, None
        except Exception as e:
            print(f"Error in wall intersection: {e}")
            return None, None
    
    def _line_intersection(self, x1, y1, x2, y2, x3, y3, x4, y4):
        """计算两条线段的交点"""
        try:
            denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            
            if abs(denom) < 1e-10:
                return None
            
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
            u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
            
            if 0 <= t <= 1 and 0 <= u <= 1:
                ix = x1 + t * (x2 - x1)
                iy = y1 + t * (y2 - y1)
                return (ix, iy)
            
            return None
        except Exception as e:
            print(f"Error in line intersection: {e}")
            return None


class Enemy:
    """敌人类"""
    def __init__(self, x, y, size=20):
        self.x = float(x)
        self.y = float(y)
        self.size = size
        self. health = 100
        self. max_health = 100
        self.speed = 1.5
        self.shoot_cooldown = 0
        self. color = RED
        
        # AI 行为
        self.move_timer = random.randint(30, 100)
        self.move_angle = random.uniform(0, 2 * math.pi)
    
    def update(self, player_x, player_y, walls):
        """更新敌人"""
        try:
            # 朝向玩家
            dx = player_x - self.x
            dy = player_y - self.y
            dist_to_player = math.sqrt(dx**2 + dy**2)
            
            if dist_to_player > 50:
                # 移动朝向玩家
                move_angle = math.atan2(dy, dx)
                
                # 添加一些随机性
                self.move_timer -= 1
                if self.move_timer <= 0:
                    self.move_angle = random.uniform(move_angle - 0.5, move_angle + 0.5)
                    self.move_timer = random.randint(30, 100)
                
                new_x = self.x + math.cos(self.move_angle) * self.speed
                new_y = self.y + math.sin(self.move_angle) * self.speed
                
                # 检查碰撞
                if not self._check_wall_collision(new_x, new_y, walls):
                    self.x = new_x
                    self.y = new_y
            
            # 冷却时间
            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= 1
        except Exception as e:
            print(f"Error updating enemy: {e}")
    
    def _check_wall_collision(self, x, y, walls):
        """检查与墙的碰撞"""
        try:
            for wall in walls:  
                # 简单的 AABB 碰撞检测
                min_x = min(wall.x1, wall. x2) - self.size
                max_x = max(wall.x1, wall.x2) + self.size
                min_y = min(wall.y1, wall.y2) - self.size
                max_y = max(wall.y1, wall.y2) + self.size
                
                if min_x < x < max_x and min_y < y < max_y:  
                    return True
            return False
        except Exception as e:  
            print(f"Error checking wall collision: {e}")
            return False
    
    def draw_on_minimap(self, screen, scale_x, scale_y, offset_x, offset_y):
        """在小地图上绘制敌人"""
        try:  
            map_x = int(self.x * scale_x + offset_x)
            map_y = int(self.y * scale_y + offset_y)
            pygame.draw.circle(screen, RED, (map_x, map_y), 5)
        except Exception as e:  
            print(f"Error drawing enemy on minimap: {e}")
    
    def take_damage(self, damage):
        """受伤"""
        self.health -= damage
        return self.health <= 0


class Weapon:
    """武器类"""
    def __init__(self, name, damage, fire_rate, ammo, max_ammo):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate
        self.cooldown = 0
        self. ammo = ammo
        self.max_ammo = max_ammo
        self.reserve_ammo = ammo * 3
    
    def can_fire(self):
        """检查是否可以射击"""
        return self.cooldown <= 0 and self.ammo > 0
    
    def fire(self):
        """射击"""
        if self.can_fire():
            self.ammo -= 1
            self. cooldown = self.fire_rate
            return True
        return False
    
    def reload(self):
        """换弹"""
        if self. reserve_ammo > 0:
            reload_amount = min(self.max_ammo - self.ammo, self.reserve_ammo)
            self.ammo += reload_amount
            self.reserve_ammo -= reload_amount
    
    def update(self):
        """更新"""
        if self.cooldown > 0:
            self.cooldown -= 1


class Player:
    """玩家类"""
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.angle = 0.0
        self.speed = 3.0
        self.rotation_speed = 0.05
        
        # 武器
        self.weapon = Weapon("M4A1", 40, 8, 30, 90)
        
        # 健康
        self.health = 100
        self.max_health = 100
        
        # 统计
        self.kills = 0
        self.kills_this_round = 0
        self.score = 0
        
        # 边界
        self.min_x = 50
        self.max_x = 1350
        self.min_y = 50
        self.max_y = 850
    
    def handle_input(self):
        """处理输入"""
        keys = pygame.key. get_pressed()
        
        # 旋转
        if keys[pygame.K_LEFT]:  
            self.angle -= self. rotation_speed
        if keys[pygame.K_RIGHT]: 
            self.angle += self. rotation_speed
        
        # 移动（分别处理 X 和 Y 以允许斜向移动）
        if keys[pygame.K_w]:
            new_x = self.x + math.cos(self.angle) * self.speed
            new_y = self.y + math.sin(self.angle) * self.speed
            
            # 检查边界
            if self.min_x < new_x < self.max_x:
                self.x = new_x
            if self.min_y < new_y < self. max_y:
                self. y = new_y
        
        if keys[pygame.K_s]:
            new_x = self.x - math.cos(self.angle) * self.speed
            new_y = self. y - math.sin(self. angle) * self.speed
            
            if self.min_x < new_x < self.max_x:
                self.x = new_x
            if self.min_y < new_y < self. max_y:
                self. y = new_y
        
        if keys[pygame.K_a]:  
            new_x = self.x + math.cos(self.angle - math.pi / 2) * self.speed
            new_y = self.y + math.sin(self.angle - math.pi / 2) * self.speed
            
            if self.min_x < new_x < self.max_x:
                self.x = new_x
            if self.min_y < new_y < self.max_y:
                self.y = new_y
        
        if keys[pygame.K_d]:
            new_x = self.x + math.cos(self.angle + math.pi / 2) * self.speed
            new_y = self.y + math.sin(self.angle + math.pi / 2) * self.speed
            
            if self.min_x < new_x < self.max_x:
                self.x = new_x
            if self.min_y < new_y < self.max_y:
                self.y = new_y
    
    def update(self):
        """更新"""
        self.handle_input()
        self.weapon.update()
    
    def shoot(self):
        """射击"""
        if self.weapon.fire():
            return self.weapon.damage
        return 0


class FPS3DGame:
    """第一人称 3D 游戏"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("FPS 3D Game - First Person Shooter")
        self.clock = pygame.time.Clock()
        
        # 字体
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 40)
        self.font_small = pygame.font.Font(None, 24)
        self.font_tiny = pygame.font.Font(None, 18)
        
        # 创建地图和墙壁
        self.walls = self._create_map()
        
        # 玩家
        self.player = Player(700, 450)
        
        # 敌人
        self.enemies = []
        self.spawn_enemies(5)
        
        # 游戏状态
        self. running = True
        self.game_started = False
        self.game_over = False
        self.crosshair_spread = 0
        
        # 渲染参数
        self.render_distance = 1000
        self.fov = math.pi / 3  # 60度视野
    
    def _create_map(self):
        """创建地图"""
        walls = []
        
        # 边界墙
        walls.append(Wall(0, 0, 1400, 0, (100, 100, 100)))  # 上
        walls.append(Wall(1400, 0, 1400, 900, (100, 100, 100)))  # 右
        walls.append(Wall(1400, 900, 0, 900, (100, 100, 100)))  # 下
        walls.append(Wall(0, 900, 0, 0, (100, 100, 100)))  # 左
        
        # 内部墙壁
        walls.append(Wall(300, 200, 500, 200, (150, 100, 100)))
        walls.append(Wall(500, 200, 500, 400, (150, 100, 100)))
        walls.append(Wall(800, 300, 1000, 300, (100, 150, 100)))
        walls.append(Wall(1000, 300, 1000, 600, (100, 150, 100)))
        walls.append(Wall(200, 500, 400, 500, (100, 100, 150)))
        walls.append(Wall(400, 500, 400, 750, (100, 100, 150)))
        walls.append(Wall(900, 650, 1100, 650, (150, 150, 100)))
        walls.append(Wall(600, 600, 700, 700, (150, 100, 150)))
        
        return walls
    
    def spawn_enemies(self, count):
        """生成敌人"""
        for _ in range(count):
            max_attempts = 10
            attempts = 0
            
            while attempts < max_attempts:
                x = random.randint(200, 1200)
                y = random.randint(200, 800)
                
                # 确保敌人不在玩家太近的地方
                dist = math.sqrt((x - self.player.x)**2 + (y - self.player.y)**2)
                if dist > 200:
                    self.enemies.append(Enemy(x, y))
                    break
                
                attempts += 1
    
    def cast_rays(self):
        """投射光线并获取距离"""
        distances = []
        
        # 计算视野角度范围
        half_fov = self.fov / 2
        num_rays = SCREEN_WIDTH
        
        for i in range(num_rays):
            try:
                # 计算这条光线的角度
                ray_angle = self.player.angle - half_fov + (i / num_rays) * self.fov
                
                min_distance = float('inf')
                wall_color = (100, 100, 100)
                
                # 检查与所有墙的交点
                for wall in self.walls:
                    distance, color = wall.get_distance_and_intersection(
                        self.player.x, self.player.y, ray_angle
                    )
                    
                    if distance is not None and distance < min_distance:
                        min_distance = distance
                        wall_color = color
                
                distances.append((min_distance, wall_color))
            except Exception as e:
                print(f"Error casting ray {i}: {e}")
                distances.append((float('inf'), (100, 100, 100)))
        
        return distances
    
    def render_3d_view(self):
        """渲染 3D 第一人称视图"""
        try:
            # 获得所有光线距离
            distances = self.cast_rays()
            
            # 绘制天空
            pygame.draw.rect(self.screen, SKY_BLUE, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT // 2))
            
            # 绘制地面
            pygame.draw.rect(self.screen, FLOOR_COLOR, (0, SCREEN_HEIGHT // 2, SCREEN_WIDTH, SCREEN_HEIGHT // 2))
            
            # 绘制墙壁
            for i, (distance, color) in enumerate(distances):
                if distance == float('inf') or distance <= 0:
                    continue
                
                # 计算墙的高度（距离越远，看起来越小）
                max_distance = self.render_distance
                if distance > max_distance:  
                    continue
                
                # 加入鱼眼失真修正
                angle_offset = self.player.angle - (self.player.angle - self.fov / 2 + (i / SCREEN_WIDTH) * self.fov)
                corrected_distance = distance * math. cos(angle_offset)
                
                # 防止除以零
                if corrected_distance <= 0:
                    corrected_distance = 0.1
                
                # 计算墙的绘制高度
                wall_height = int((SCREEN_HEIGHT / 2) / (corrected_distance / 100))
                
                # 防止墙过高
                wall_height = min(wall_height, SCREEN_HEIGHT)
                
                # 计算绘制位置
                top = int((SCREEN_HEIGHT - wall_height) / 2)
                
                # 根据距离调整颜色（加入雾效果）
                fog_factor = max(0.3, 1 - (distance / max_distance))
                adjusted_color = tuple(max(0, min(255, int(c * fog_factor))) for c in color)
                
                # 绘制墙的条纹
                pygame.draw. line(self.screen, adjusted_color, (i, top), (i, top + wall_height), 1)
            
            # 绘制敌人
            for enemy in self.enemies:
                self._draw_enemy_sprite(enemy)
        except Exception as e:
            print(f"Error rendering 3D view: {e}")
    
    def _draw_enemy_sprite(self, enemy):
        """在 3D 视图中绘制敌人"""
        try:
            # 计算相对于玩家的位置
            dx = enemy.x - self.player.x
            dy = enemy. y - self.player.y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance > self.render_distance or distance < 30:
                return
            
            # 计算敌人相对于玩家视角的角度
            angle_to_enemy = math.atan2(dy, dx)
            angle_diff = angle_to_enemy - self.player.angle
            
            # 规范化角度差
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi
            
            # 检查敌人是否在视野范围内
            if abs(angle_diff) > self.fov / 2:
                return
            
            # 计算屏幕上的位置
            screen_x = SCREEN_WIDTH / 2 + (angle_diff / (self.fov / 2)) * (SCREEN_WIDTH / 2)
            
            # 计算敌人的尺寸（距离越远越小）
            sprite_size = max(10, int(200 / max(0.5, (distance / 100))))
            
            # 计算颜色深度（距离雾效果）
            fog_factor = max(0.5, 1 - (distance / self.render_distance))
            enemy_color = tuple(max(0, min(255, int(c * fog_factor))) for c in (255, 0, 0))
            
            # 绘制敌人圆形
            pygame.draw. circle(self.screen, enemy_color, (int(screen_x), SCREEN_HEIGHT // 2), sprite_size)
            pygame.draw.circle(self.screen, (200, 0, 0), (int(screen_x), SCREEN_HEIGHT // 2), sprite_size, 2)
            
            # 绘制敌人眼睛
            eye_offset = max(2, sprite_size // 4)
            pygame.draw.circle(self. screen, BLACK, (int(screen_x - eye_offset), SCREEN_HEIGHT // 2 - eye_offset), 3)
            pygame.draw. circle(self.screen, BLACK, (int(screen_x + eye_offset), SCREEN_HEIGHT // 2 - eye_offset), 3)
        except Exception as e:
            print(f"Error drawing enemy sprite:  {e}")
    
    def draw_minimap(self):
        """绘制小地图"""
        try:
            minimap_x = SCREEN_WIDTH - 250
            minimap_y = 20
            minimap_width = 220
            minimap_height = 220
            
            # 地图背景
            pygame.draw.rect(self.screen, BLACK, (minimap_x, minimap_y, minimap_width, minimap_height))
            pygame.draw.rect(self.screen, GREEN, (minimap_x, minimap_y, minimap_width, minimap_height), 2)
            
            # 缩放因子
            scale_x = minimap_width / 1400
            scale_y = minimap_height / 900
            offset_x = minimap_x
            offset_y = minimap_y
            
            # 绘制墙壁
            for wall in self.walls:
                x1 = int(wall.x1 * scale_x + offset_x)
                y1 = int(wall.y1 * scale_y + offset_y)
                x2 = int(wall.x2 * scale_x + offset_x)
                y2 = int(wall.y2 * scale_y + offset_y)
                pygame.draw.line(self.screen, GRAY, (x1, y1), (x2, y2), 1)
            
            # 绘制敌人
            for enemy in self.enemies:
                enemy. draw_on_minimap(self.screen, scale_x, scale_y, offset_x, offset_y)
            
            # 绘制玩家
            player_x = int(self.player.x * scale_x + offset_x)
            player_y = int(self.player.y * scale_y + offset_y)
            pygame.draw.circle(self.screen, CYAN, (player_x, player_y), 6)
            
            # 绘制视野范围
            fov_dist = 30
            angle1 = self.player.angle - self.fov / 2
            angle2 = self.player. angle + self.fov / 2
            end_x1 = player_x + math.cos(angle1) * fov_dist
            end_y1 = player_y + math.sin(angle1) * fov_dist
            end_x2 = player_x + math.cos(angle2) * fov_dist
            end_y2 = player_y + math.sin(angle2) * fov_dist
            
            pygame.draw.line(self.screen, CYAN, (player_x, player_y), (int(end_x1), int(end_y1)), 1)
            pygame.draw.line(self.screen, CYAN, (player_x, player_y), (int(end_x2), int(end_y2)), 1)
        except Exception as e:
            print(f"Error drawing minimap: {e}")
    
    def draw_hud(self):
        """绘制 HUD"""
        try:
            # 武器信息
            weapon_text = f"{self.player.weapon.name} - {self.player.weapon. ammo}/{self.player.weapon. max_ammo}"
            weapon = self.font_medium.render(weapon_text, True, YELLOW)
            self.screen.blit(weapon, (20, SCREEN_HEIGHT - 80))
            
            # 健康信息
            health_text = f"HP: {self.player.health}/{self.player.max_health}"
            health_color = RED if self.player.health < 30 else GREEN
            health = self.font_medium.render(health_text, True, health_color)
            self.screen.blit(health, (20, SCREEN_HEIGHT - 40))
            
            # 敌人数量
            enemies_text = f"ENEMIES: {len(self.enemies)}"
            enemies = self.font_medium.render(enemies_text, True, ORANGE)
            self.screen.blit(enemies, (SCREEN_WIDTH // 2 - 100, 20))
            
            # 击杀信息
            kills_text = f"KILLS:  {self.player.kills_this_round}"
            kills = self.font_small.render(kills_text, True, GREEN)
            self.screen.blit(kills, (20, SCREEN_HEIGHT - 120))
            
            # 准星
            self.draw_crosshair()
        except Exception as e:
            print(f"Error drawing HUD:  {e}")
    
    def draw_crosshair(self):
        """绘制准星"""
        try:
            center_x = SCREEN_WIDTH // 2
            center_y = SCREEN_HEIGHT // 2
            size = 20 + self.crosshair_spread
            
            # 竖线
            pygame.draw.line(self.screen, GREEN, (center_x, center_y - size), (center_x, center_y + size), 2)
            # 横线
            pygame.draw.line(self.screen, GREEN, (center_x - size, center_y), (center_x + size, center_y), 2)
            # 中心点
            pygame.draw. circle(self.screen, GREEN, (center_x, center_y), 3)
        except Exception as e:
            print(f"Error drawing crosshair: {e}")
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:  
                if event.key == pygame.K_SPACE: 
                    if not self.game_started:
                        self.game_started = True
                elif event.key == pygame.K_r:
                    self.player.weapon.reload()
                elif event. key == pygame.K_ESCAPE:
                    self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:  
                if event.button == 1 and self.game_started:  # 左键射击
                    damage = self.player.shoot()
                    if damage > 0:
                        self. crosshair_spread = 15
                        # 检查射线是否击中敌人
                        self._check_enemy_hit(damage)
    
    def _check_enemy_hit(self, damage):
        """检查是否击中敌人"""
        try:  
            enemies_to_remove = []
            
            for enemy in self.enemies:
                dx = enemy.x - self.player.x
                dy = enemy.y - self.player.y
                dist = math.sqrt(dx**2 + dy**2)
                
                if dist > 0 and dist < 500:  # 射程范围内
                    angle_to_enemy = math. atan2(dy, dx)
                    angle_diff = angle_to_enemy - self.player. angle
                    
                    # 规范化角度
                    while angle_diff > math.pi:
                        angle_diff -= 2 * math. pi
                    while angle_diff < -math.pi:
                        angle_diff += 2 * math.pi
                    
                    # 增加准确度范围（准星越大，范围越广）
                    accuracy_range = 0.15 + (self.crosshair_spread / 100)
                    
                    if abs(angle_diff) < accuracy_range:
                        if enemy.take_damage(damage):
                            enemies_to_remove. append(enemy)
                            self.player.kills_this_round += 1
                            self.player.score += 100
                            print(f"Enemy killed! Total kills: {self.player.kills_this_round}")
            
            # 移除死敌人
            for enemy in enemies_to_remove:
                if enemy in self.enemies:
                    self.enemies.remove(enemy)
                    print(f"Enemies remaining: {len(self.enemies)}")
        
        except Exception as e:
            print(f"Error checking enemy hit: {e}")
    
    def update(self):
        """更新游戏"""
        if not self.game_started:
            return
        
        try:
            # 更新玩家
            self.player. update()
            
            # 更新敌人
            for enemy in self.enemies[: ]:  # 使用切片以安全迭代
                try:
                    enemy.update(self.player.x, self. player.y, self.walls)
                except Exception as e:
                    print(f"Error updating specific enemy: {e}")
            
            # 检查是否所有敌人都被消灭
            if len(self.enemies) == 0:
                self.spawn_enemies(5)
            
            # 准星扩散恢复
            self.crosshair_spread = max(0, self.crosshair_spread - 1)
        except Exception as e:
            print(f"Error in game update: {e}")
    
    def draw(self):
        """绘制游戏"""
        self.screen.fill(BLACK)
        
        try:
            if not self.game_started:
                # 开始画面
                title = self.font_large.render("FPS 3D GAME", True, GREEN)
                subtitle = self.font_medium.render("First Person Shooter", True, WHITE)
                start = self.font_medium.render("Press SPACE to start", True, CYAN)
                
                controls = [
                    "W/A/S/D - Move",
                    "LEFT/RIGHT Arrow - Rotate",
                    "Left Click - Shoot",
                    "R - Reload"
                ]
                
                self.screen.blit(title, (SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 200))
                self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 100))
                self.screen.blit(start, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2))
                
                for i, control in enumerate(controls):
                    text = self.font_small.render(control, True, YELLOW)
                    self.screen.blit(text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 + 80 + i * 40))
            else:
                # 游戏中 - 渲染 3D 视图
                self.render_3d_view()
                
                # 绘制 HUD
                self.draw_hud()
                
                # 绘制小地图
                self.draw_minimap()
            
            pygame.display.flip()
        except Exception as e: 
            print(f"Error in draw: {e}")
    
    def run(self):
        """运行游戏"""
        while self.running:
            try:
                self.handle_events()
                self.update()
                self.draw()
                self. clock.tick(FPS)
            except Exception as e:
                print(f"Critical error in game loop: {e}")
                import traceback
                traceback.print_exc()
                break
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    try:
        game = FPS3DGame()
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit()