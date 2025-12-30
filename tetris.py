#!/usr/bin/env python3
"""
简单的俄罗斯方块游戏
使用 pygame 库实现
"""

import pygame
import random

# 初始化 pygame
pygame.init()

# 游戏常量
BLOCK_SIZE = 30  # 每个方块的大小
GRID_WIDTH = 10  # 游戏区域宽度（方块数）
GRID_HEIGHT = 20  # 游戏区域高度（方块数）
SCREEN_WIDTH = BLOCK_SIZE * (GRID_WIDTH + 8)  # 屏幕宽度（包含侧边栏）
SCREEN_HEIGHT = BLOCK_SIZE * GRID_HEIGHT  # 屏幕高度

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),   # I - 青色
    (255, 255, 0),   # O - 黄色
    (128, 0, 128),   # T - 紫色
    (0, 255, 0),     # S - 绿色
    (255, 0, 0),     # Z - 红色
    (0, 0, 255),     # J - 蓝色
    (255, 165, 0),   # L - 橙色
]

# 方块形状定义（每个形状有4种旋转状态）
SHAPES = [
    # I
    [
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ],
    # O
    [
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ],
    # T
    [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    # S
    [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 1), (2, 1), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    # Z
    [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    # J
    [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    # L
    [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
]


class Tetris:
    """俄罗斯方块游戏类"""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("俄罗斯方块")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.reset_game()

    def reset_game(self):
        """重置游戏状态"""
        # 游戏网格（0表示空，其他数字表示方块颜色索引+1）
        self.grid = [[0] * GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False

        # 当前方块
        self.current_piece = None
        self.current_color = 0
        self.current_rotation = 0
        self.current_x = 0
        self.current_y = 0

        # 下一个方块
        self.next_piece = random.randint(0, len(SHAPES) - 1)
        self.next_color = self.next_piece

        # 生成第一个方块
        self.spawn_piece()

        # 下落计时器
        self.fall_time = 0
        self.fall_speed = 500  # 毫秒

    def spawn_piece(self):
        """生成新方块"""
        self.current_piece = self.next_piece
        self.current_color = self.next_color
        self.current_rotation = 0
        self.current_x = GRID_WIDTH // 2 - 2
        self.current_y = 0

        # 生成下一个方块
        self.next_piece = random.randint(0, len(SHAPES) - 1)
        self.next_color = self.next_piece

        # 检查是否游戏结束
        if self.check_collision():
            self.game_over = True

    def get_current_shape(self):
        """获取当前方块的形状"""
        return SHAPES[self.current_piece][self.current_rotation]

    def check_collision(self, dx=0, dy=0, rotation=None):
        """检查碰撞"""
        if rotation is None:
            rotation = self.current_rotation
        shape = SHAPES[self.current_piece][rotation]

        for x, y in shape:
            new_x = self.current_x + x + dx
            new_y = self.current_y + y + dy

            # 检查边界
            if new_x < 0 or new_x >= GRID_WIDTH:
                return True
            if new_y >= GRID_HEIGHT:
                return True
            # 检查与已放置方块的碰撞
            if new_y >= 0 and self.grid[new_y][new_x]:
                return True

        return False

    def lock_piece(self):
        """锁定当前方块到网格"""
        shape = self.get_current_shape()
        for x, y in shape:
            grid_x = self.current_x + x
            grid_y = self.current_y + y
            if grid_y >= 0:
                self.grid[grid_y][grid_x] = self.current_color + 1

        # 消除完整的行
        self.clear_lines()

        # 生成新方块
        self.spawn_piece()

    def clear_lines(self):
        """消除完整的行"""
        lines_to_clear = []

        for y in range(GRID_HEIGHT):
            if all(self.grid[y]):
                lines_to_clear.append(y)

        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [0] * GRID_WIDTH)

        # 更新分数
        num_lines = len(lines_to_clear)
        if num_lines > 0:
            self.lines_cleared += num_lines
            # 分数计算：1行100分，2行300分，3行500分，4行800分
            scores = [0, 100, 300, 500, 800]
            self.score += scores[num_lines] * self.level

            # 更新等级（每10行升一级）
            self.level = self.lines_cleared // 10 + 1
            # 加快下落速度
            self.fall_speed = max(100, 500 - (self.level - 1) * 50)

    def move(self, dx):
        """水平移动"""
        if not self.check_collision(dx=dx):
            self.current_x += dx

    def rotate(self):
        """旋转方块"""
        new_rotation = (self.current_rotation + 1) % 4
        if not self.check_collision(rotation=new_rotation):
            self.current_rotation = new_rotation

    def drop(self):
        """下落一格"""
        if not self.check_collision(dy=1):
            self.current_y += 1
            return True
        else:
            self.lock_piece()
            return False

    def hard_drop(self):
        """硬降（直接落到底部）"""
        while not self.check_collision(dy=1):
            self.current_y += 1
        self.lock_piece()

    def draw_block(self, x, y, color, offset_x=0):
        """绘制单个方块"""
        rect = pygame.Rect(
            offset_x + x * BLOCK_SIZE,
            y * BLOCK_SIZE,
            BLOCK_SIZE - 1,
            BLOCK_SIZE - 1
        )
        pygame.draw.rect(self.screen, color, rect)
        # 绘制高光效果
        pygame.draw.line(self.screen, WHITE, rect.topleft, rect.topright, 1)
        pygame.draw.line(self.screen, WHITE, rect.topleft, rect.bottomleft, 1)

    def draw_grid(self):
        """绘制游戏网格"""
        # 绘制已放置的方块
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    self.draw_block(x, y, COLORS[self.grid[y][x] - 1])

        # 绘制网格线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(
                self.screen, GRAY,
                (x * BLOCK_SIZE, 0),
                (x * BLOCK_SIZE, SCREEN_HEIGHT)
            )
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(
                self.screen, GRAY,
                (0, y * BLOCK_SIZE),
                (GRID_WIDTH * BLOCK_SIZE, y * BLOCK_SIZE)
            )

    def draw_current_piece(self):
        """绘制当前方块"""
        shape = self.get_current_shape()
        for x, y in shape:
            if self.current_y + y >= 0:
                self.draw_block(
                    self.current_x + x,
                    self.current_y + y,
                    COLORS[self.current_color]
                )

    def draw_ghost_piece(self):
        """绘制幽灵方块（预览落点）"""
        ghost_y = self.current_y
        while not self.check_collision(dy=ghost_y - self.current_y + 1):
            ghost_y += 1

        shape = self.get_current_shape()
        ghost_color = tuple(c // 3 for c in COLORS[self.current_color])
        for x, y in shape:
            if ghost_y + y >= 0:
                rect = pygame.Rect(
                    (self.current_x + x) * BLOCK_SIZE,
                    (ghost_y + y) * BLOCK_SIZE,
                    BLOCK_SIZE - 1,
                    BLOCK_SIZE - 1
                )
                pygame.draw.rect(self.screen, ghost_color, rect, 1)

    def draw_next_piece(self):
        """绘制下一个方块预览"""
        # 绘制预览框
        preview_x = GRID_WIDTH * BLOCK_SIZE + 20
        preview_y = 50

        text = self.font.render("Next:", True, WHITE)
        self.screen.blit(text, (preview_x, 20))

        shape = SHAPES[self.next_piece][0]
        for x, y in shape:
            rect = pygame.Rect(
                preview_x + x * BLOCK_SIZE,
                preview_y + y * BLOCK_SIZE,
                BLOCK_SIZE - 1,
                BLOCK_SIZE - 1
            )
            pygame.draw.rect(self.screen, COLORS[self.next_color], rect)

    def draw_info(self):
        """绘制游戏信息"""
        info_x = GRID_WIDTH * BLOCK_SIZE + 20

        # 分数
        score_text = self.font.render(f"Score:", True, WHITE)
        self.screen.blit(score_text, (info_x, 180))
        score_value = self.font.render(f"{self.score}", True, WHITE)
        self.screen.blit(score_value, (info_x, 210))

        # 等级
        level_text = self.font.render(f"Level:", True, WHITE)
        self.screen.blit(level_text, (info_x, 260))
        level_value = self.font.render(f"{self.level}", True, WHITE)
        self.screen.blit(level_value, (info_x, 290))

        # 消除行数
        lines_text = self.font.render(f"Lines:", True, WHITE)
        self.screen.blit(lines_text, (info_x, 340))
        lines_value = self.font.render(f"{self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_value, (info_x, 370))

        # 操作说明
        controls_y = 450
        controls = [
            "Controls:",
            "< > Move",
            "Up  Rotate",
            "Down Soft",
            "Space Hard",
            "P Pause",
            "R Restart",
        ]
        small_font = pygame.font.Font(None, 24)
        for i, text in enumerate(controls):
            control_text = small_font.render(text, True, WHITE)
            self.screen.blit(control_text, (info_x, controls_y + i * 22))

    def draw_game_over(self):
        """绘制游戏结束画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))

        game_over_text = self.font.render("GAME OVER", True, WHITE)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(game_over_text, text_rect)

        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.screen.blit(score_text, score_rect)

        restart_text = self.font.render("Press R to restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(restart_text, restart_rect)

    def draw_pause(self):
        """绘制暂停画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))

        pause_text = self.font.render("PAUSED", True, WHITE)
        text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, text_rect)

    def run(self):
        """游戏主循环"""
        running = True

        while running:
            dt = self.clock.tick(60)  # 60 FPS

            # 处理事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_p:
                        self.paused = not self.paused
                    elif not self.game_over and not self.paused:
                        if event.key == pygame.K_LEFT:
                            self.move(-1)
                        elif event.key == pygame.K_RIGHT:
                            self.move(1)
                        elif event.key == pygame.K_UP:
                            self.rotate()
                        elif event.key == pygame.K_DOWN:
                            self.drop()
                        elif event.key == pygame.K_SPACE:
                            self.hard_drop()

            # 更新游戏状态
            if not self.game_over and not self.paused:
                self.fall_time += dt
                if self.fall_time >= self.fall_speed:
                    self.fall_time = 0
                    self.drop()

            # 绘制
            self.screen.fill(BLACK)
            self.draw_grid()
            if not self.game_over:
                self.draw_ghost_piece()
                self.draw_current_piece()
            self.draw_next_piece()
            self.draw_info()

            if self.game_over:
                self.draw_game_over()
            elif self.paused:
                self.draw_pause()

            pygame.display.flip()

        pygame.quit()


def main():
    """主函数"""
    game = Tetris()
    game.run()


if __name__ == "__main__":
    main()
