"""
Snake Game
----------
Author  : Ashish Kumar Singh
Tech    : Python 3, Pygame
GitHub  : https://github.com/Ashish870code

Controls:
  Arrow Keys  — move snake
  P           — pause / resume
  R           — restart after game over
  Q / ESC     — quit
"""

import pygame
import random
import sys
import time

# ── Constants ──────────────────────────────────────────────────────────────────
WINDOW_W, WINDOW_H = 600, 640   # extra 40px for header bar
GRID_SIZE          = 20          # each cell = 20×20 px
COLS               = WINDOW_W // GRID_SIZE
ROWS               = (WINDOW_H - 40) // GRID_SIZE   # 40px reserved for score bar

FPS_INITIAL  = 10
FPS_MAX      = 20

# ── Colour palette ─────────────────────────────────────────────────────────────
BG_DARK      = (15,  17,  26)
BG_GRID      = (20,  23,  35)
GRID_LINE    = (28,  32,  48)
HEADER_BG    = (10,  12,  20)

SNAKE_HEAD   = (100, 220, 100)
SNAKE_BODY   = (60,  170,  60)
SNAKE_OUTLINE= (30,  100,  30)

FOOD_CLR     = (240,  80,  80)
FOOD_SHINE   = (255, 160, 160)

SCORE_CLR    = (220, 220, 255)
HI_CLR       = (255, 215,   0)
MSG_CLR      = (180, 200, 255)
PAUSE_CLR    = (255, 200,  50)
ACCENT       = ( 91, 141, 238)

# ── Directions ─────────────────────────────────────────────────────────────────
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)

OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        mid_x, mid_y = COLS // 2, ROWS // 2
        self.body      = [(mid_x, mid_y), (mid_x-1, mid_y), (mid_x-2, mid_y)]
        self.direction = RIGHT
        self.grew      = False

    def change_direction(self, new_dir):
        if new_dir != OPPOSITE.get(self.direction):
            self.direction = new_dir

    def move(self):
        hx, hy = self.body[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)
        self.body.insert(0, new_head)
        if not self.grew:
            self.body.pop()
        else:
            self.grew = False

    def grow(self):
        self.grew = True

    def check_collision(self):
        hx, hy = self.body[0]
        # Wall collision
        if not (0 <= hx < COLS and 0 <= hy < ROWS):
            return True
        # Self collision
        if self.body[0] in self.body[1:]:
            return True
        return False

    def draw(self, surface):
        for i, (cx, cy) in enumerate(self.body):
            px = cx * GRID_SIZE
            py = cy * GRID_SIZE + 40   # offset for header
            rect = pygame.Rect(px+1, py+1, GRID_SIZE-2, GRID_SIZE-2)
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            pygame.draw.rect(surface, color, rect, border_radius=5)
            pygame.draw.rect(surface, SNAKE_OUTLINE, rect, width=1, border_radius=5)
            # Eyes on head
            if i == 0:
                dx, dy = self.direction
                eye_offset = [(4, 4), (GRID_SIZE-8, 4)]
                for ex, ey in eye_offset:
                    pygame.draw.circle(surface, (10, 10, 10),
                                       (px + ex + 2, py + ey + 2), 2)


class Food:
    def __init__(self, snake_body):
        self.position = self._random_pos(snake_body)
        self._anim    = 0

    def _random_pos(self, snake_body):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in snake_body:
                return pos

    def respawn(self, snake_body):
        self.position = self._random_pos(snake_body)
        self._anim    = 0

    def draw(self, surface):
        self._anim = (self._anim + 1) % 30
        cx, cy = self.position
        px = cx * GRID_SIZE
        py = cy * GRID_SIZE + 40
        # Pulsing radius
        pulse = abs(self._anim - 15) / 15   # 0..1
        r = int(GRID_SIZE // 2 - 2 + pulse * 2)
        center = (px + GRID_SIZE//2, py + GRID_SIZE//2)
        pygame.draw.circle(surface, FOOD_CLR, center, r)
        pygame.draw.circle(surface, FOOD_SHINE, (center[0]-2, center[1]-2), r//3)


def draw_grid(surface):
    surface.fill(BG_DARK)
    # Header
    pygame.draw.rect(surface, HEADER_BG, (0, 0, WINDOW_W, 40))
    pygame.draw.line(surface, ACCENT, (0, 40), (WINDOW_W, 40), 1)
    # Grid
    for x in range(0, WINDOW_W, GRID_SIZE):
        pygame.draw.line(surface, GRID_LINE, (x, 40), (x, WINDOW_H))
    for y in range(40, WINDOW_H, GRID_SIZE):
        pygame.draw.line(surface, GRID_LINE, (0, y), (WINDOW_W, y))


def draw_hud(surface, font_sm, font_md, score, high_score, paused):
    # Score
    sc_txt = font_md.render(f"Score: {score}", True, SCORE_CLR)
    surface.blit(sc_txt, (12, 8))
    # High score
    hi_txt = font_sm.render(f"Best: {high_score}", True, HI_CLR)
    surface.blit(hi_txt, (WINDOW_W - hi_txt.get_width() - 12, 10))
    # Pause indicator
    if paused:
        p_txt = font_md.render("⏸  PAUSED", True, PAUSE_CLR)
        surface.blit(p_txt, (WINDOW_W//2 - p_txt.get_width()//2, 8))


def draw_overlay(surface, font_lg, font_sm, text, sub):
    overlay = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surface.blit(overlay, (0, 0))
    t1 = font_lg.render(text, True, SCORE_CLR)
    t2 = font_sm.render(sub,  True, MSG_CLR)
    surface.blit(t1, (WINDOW_W//2 - t1.get_width()//2, WINDOW_H//2 - 40))
    surface.blit(t2, (WINDOW_W//2 - t2.get_width()//2, WINDOW_H//2 + 10))


def main():
    pygame.init()
    screen  = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Snake Game — Ashish Kumar Singh")
    clock   = pygame.time.Clock()

    font_lg = pygame.font.SysFont("consolas", 36, bold=True)
    font_md = pygame.font.SysFont("consolas", 18, bold=True)
    font_sm = pygame.font.SysFont("consolas", 14)

    snake      = Snake()
    food       = Food(snake.body)
    score      = 0
    high_score = 0
    paused     = False
    game_over  = False
    fps        = FPS_INITIAL

    # Show start screen
    draw_grid(screen)
    draw_overlay(screen, font_lg, font_sm,
                 "SNAKE", "Press any Arrow Key to Start")
    pygame.display.flip()
    waiting = True
    while waiting:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_UP, pygame.K_DOWN,
                              pygame.K_LEFT, pygame.K_RIGHT):
                    waiting = False

    while True:
        clock.tick(fps)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE or ev.key == pygame.K_q:
                    pygame.quit(); sys.exit()
                if ev.key == pygame.K_p and not game_over:
                    paused = not paused
                if game_over and ev.key == pygame.K_r:
                    snake      = Snake()
                    food       = Food(snake.body)
                    score      = 0
                    fps        = FPS_INITIAL
                    game_over  = False
                    paused     = False
                if not game_over and not paused:
                    if ev.key == pygame.K_UP:    snake.change_direction(UP)
                    if ev.key == pygame.K_DOWN:  snake.change_direction(DOWN)
                    if ev.key == pygame.K_LEFT:  snake.change_direction(LEFT)
                    if ev.key == pygame.K_RIGHT: snake.change_direction(RIGHT)

        if not paused and not game_over:
            snake.move()
            if snake.check_collision():
                game_over  = True
                high_score = max(high_score, score)
            elif snake.body[0] == food.position:
                snake.grow()
                food.respawn(snake.body)
                score += 10
                # Speed up every 50 points
                fps = min(FPS_MAX, FPS_INITIAL + score // 50)

        # Draw
        draw_grid(screen)
        food.draw(screen)
        snake.draw(screen)
        draw_hud(screen, font_sm, font_md, score, high_score, paused)

        if game_over:
            draw_overlay(screen, font_lg, font_sm,
                         f"Game Over!  Score: {score}",
                         "Press R to Restart  |  Q to Quit")

        pygame.display.flip()


if __name__ == "__main__":
    main()
