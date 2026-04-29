import pygame
import random
import math

# ========== 配置参数 ==========
WIDTH, HEIGHT = 800, 600          # 窗口大小
BACKGROUND_COLOR = (10, 10, 20)   # 背景色（深空蓝）
FOOD_COLOR = (100, 255, 100)      # 食物颜色
CREATURE_COLORS = [               # 生物颜色（按速度/视野染色，便于观察）
    (255, 100, 100),  # 快
    (100, 100, 255),  # 视野大
    (255, 255, 100),  # 均衡
    (200, 100, 255),
]
FOOD_COUNT = 80                   # 初始食物数量
INITIAL_CREATURES = 30            # 初始生物数量
FOOD_ENERGY = 30                  # 每个食物提供的能量
MOVE_ENERGY_BASE = 0.1            # 移动基础耗能系数
REPRODUCE_THRESHOLD = 80          # 能量高于此值可繁殖
REPRODUCE_COST = 50               # 繁殖消耗能量（给后代）
MUTATION_RATE = 0.3               # 基因突变概率
MUTATION_STRENGTH = 0.2           # 突变幅度（相对值）
MAX_SPEED = 4.0                   # 最大速度
MIN_SPEED = 0.5
MAX_VISION = 150                  # 最大感知半径
MIN_VISION = 30

# ========== 类定义 ==========
class Food:
    """食物粒子"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 3

    def draw(self, screen):
        pygame.draw.circle(screen, FOOD_COLOR, (int(self.x), int(self.y)), self.radius)

class Creature:
    """具有可遗传性状的生物"""
    def __init__(self, x, y, speed=None, vision=None, energy=None):
        self.x = x
        self.y = y
        # 基因：速度和视野半径
        self.speed = speed if speed is not None else random.uniform(MIN_SPEED, MAX_SPEED)
        self.vision = vision if vision is not None else random.uniform(MIN_VISION, MAX_VISION)
        self.energy = energy if energy is not None else random.uniform(30, 70)
        self.radius = 5
        self.alive = True

        # 根据基因混合颜色
        speed_ratio = (self.speed - MIN_SPEED) / (MAX_SPEED - MIN_SPEED)
        vision_ratio = (self.vision - MIN_VISION) / (MAX_VISION - MIN_VISION)
        r = int(100 + 155 * speed_ratio)
        g = int(100 + 155 * (1 - speed_ratio))
        b = int(100 + 155 * vision_ratio)
        self.color = (min(r,255), min(g,255), min(b,255))

    def update(self, foods):
        """行为：找到最近的食物并移动过去，消耗能量"""
        if not self.alive:
            return

        # 基础代谢消耗（每帧）
        self.energy -= 0.05

        # 寻找感知范围内最近的食物
        closest_food = None
        min_dist = self.vision
        for food in foods:
            dx = food.x - self.x
            dy = food.y - self.y
            dist = math.hypot(dx, dy)
            if dist < min_dist:
                min_dist = dist
                closest_food = food

        # 移动
        if closest_food:
            dx = closest_food.x - self.x
            dy = closest_food.y - self.y
            dist = max(0.01, math.hypot(dx, dy))
            direction_x = dx / dist
            direction_y = dy / dist
            move_x = direction_x * self.speed
            move_y = direction_y * self.speed
            self.x += move_x
            self.y += move_y
            # 移动耗能：速度越快越费能量
            self.energy -= MOVE_ENERGY_BASE * (self.speed ** 1.5)
        else:
            # 随机漫步
            angle = random.uniform(0, 2 * math.pi)
            self.x += math.cos(angle) * self.speed * 0.5
            self.y += math.sin(angle) * self.speed * 0.5
            self.energy -= MOVE_ENERGY_BASE * (self.speed ** 1.5) * 0.5

        # 边界限制（软边界，消耗能量）
        if self.x < 0:
            self.x = 0
            self.energy -= 1
        elif self.x > WIDTH:
            self.x = WIDTH
            self.energy -= 1
        if self.y < 0:
            self.y = 0
            self.energy -= 1
        elif self.y > HEIGHT:
            self.y = HEIGHT
            self.energy -= 1

        # 尝试吃食物
        if closest_food and math.hypot(closest_food.x - self.x, closest_food.y - self.y) < self.radius + 3:
            self.energy += FOOD_ENERGY
            foods.remove(closest_food)

        # 死亡判定
        if self.energy <= 0:
            self.alive = False

    def can_reproduce(self):
        return self.energy >= REPRODUCE_THRESHOLD

    def reproduce(self):
        """繁殖：消耗能量，产生一个基因略有突变的后代"""
        self.energy -= REPRODUCE_COST
        # 基因突变
        new_speed = self.speed * (1 + random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH))
        new_vision = self.vision * (1 + random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH))
        # 限制在合理范围
        new_speed = max(MIN_SPEED, min(MAX_SPEED, new_speed))
        new_vision = max(MIN_VISION, min(MAX_VISION, new_vision))
        # 后代出生在父母附近
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(10, 30)
        child_x = self.x + math.cos(angle) * dist
        child_y = self.y + math.sin(angle) * dist
        child_x = max(0, min(WIDTH, child_x))
        child_y = max(0, min(HEIGHT, child_y))
        return Creature(child_x, child_y, new_speed, new_vision, REPRODUCE_COST)

    def draw(self, screen):
        if self.alive:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
            # 画感知范围（半透明，可选，关闭以提高性能）
            # s = pygame.Surface((self.vision*2, self.vision*2), pygame.SRCALPHA)
            # pygame.draw.circle(s, (*self.color, 20), (self.vision, self.vision), self.vision)
            # screen.blit(s, (self.x-self.vision, self.y-self.vision))

# ========== 主循环 ==========
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("数字生态缸 - 自然选择模拟")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 18)

    # 初始化种群和食物
    creatures = [Creature(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))
                 for _ in range(INITIAL_CREATURES)]
    foods = [Food(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))
             for _ in range(FOOD_COUNT)]

    generation = 0
    running = True
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # 按空格添加食物
                    for _ in range(10):
                        foods.append(Food(random.uniform(0, WIDTH), random.uniform(0, HEIGHT)))
                elif event.key == pygame.K_r:
                    # 重置
                    creatures = [Creature(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))
                                 for _ in range(INITIAL_CREATURES)]
                    foods = [Food(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))
                             for _ in range(FOOD_COUNT)]
                    generation = 0

        # 更新生物
        newborns = []
        for c in creatures:
            c.update(foods)
            if c.alive and c.can_reproduce():
                child = c.reproduce()
                newborns.append(child)

        # 移除死亡生物
        creatures = [c for c in creatures if c.alive]
        # 添加新生儿
        creatures.extend(newborns)
        if newborns:
            generation += 1  # 有繁殖发生则世代+1

        # 补充食物（缓慢生长）
        if len(foods) < FOOD_COUNT and random.random() < 0.05:
            foods.append(Food(random.uniform(0, WIDTH), random.uniform(0, HEIGHT)))

        # 防止种群崩溃：最少维持5个生物
        if len(creatures) < 5:
            for _ in range(5):
                creatures.append(Creature(random.uniform(0, WIDTH), random.uniform(0, HEIGHT)))

        # 绘制
        screen.fill(BACKGROUND_COLOR)
        for f in foods:
            f.draw(screen)
        for c in creatures:
            c.draw(screen)

        # 统计信息
        if creatures:
            avg_speed = sum(c.speed for c in creatures) / len(creatures)
            avg_vision = sum(c.vision for c in creatures) / len(creatures)
        else:
            avg_speed, avg_vision = 0, 0

        # 显示文本
        texts = [
            f"种群数量: {len(creatures)}",
            f"食物数量: {len(foods)}",
            f"世代(繁殖事件): {generation}",
            f"平均速度: {avg_speed:.2f}",
            f"平均视野: {avg_vision:.1f}",
            "空格:添加食物 | R:重置",
        ]
        for i, txt in enumerate(texts):
            surf = font.render(txt, True, (220, 220, 220))
            screen.blit(surf, (10, 10 + i * 22))

        pygame.display.flip()
        clock.tick(60)  # 60 FPS

    pygame.quit()

if __name__ == "__main__":
    main()