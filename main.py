import pygame
import sys
import math
import random

# 基本設定
WIDTH, HEIGHT = 900, 600
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snowman Maker")
clock = pygame.time.Clock()

FONT_SMALL = pygame.font.SysFont(None, 22)
FONT_MED = pygame.font.SysFont(None, 28)

# 色
SKY_TOP = (190, 215, 255)
SKY_MID = (120, 170, 230)
SKY_BOTTOM = (40, 70, 130)
SNOW_COLOR = (245, 250, 255)
SNOW_OUTLINE = (220, 230, 245)
SNOW_GLOW = (255, 255, 255)
UI_BG = (255, 255, 255)
UI_BORDER = (210, 220, 240)
UI_ACTIVE = (230, 245, 255)
UI_INACTIVE = (230, 230, 235)
BLACK = (30, 30, 40)
ORANGE = (255, 150, 70)
RED = (230, 70, 90)
SCARF = (180, 40, 80)

class Snowball:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.selected = False

    def draw(self, surf):
        # 選択中はふんわり光らせる
        if self.selected:
            pygame.draw.circle(
                surf,
                SNOW_GLOW,
                (int(self.x), int(self.y)),
                int(self.radius + 8),
                width=0
            )
        pygame.draw.circle(
            surf, SNOW_COLOR,
            (int(self.x), int(self.y)),
            int(self.radius)
        )
        pygame.draw.circle(
            surf, SNOW_OUTLINE,
            (int(self.x), int(self.y)),
            int(self.radius),
            3
        )

    def is_inside(self, mx, my):
        return math.hypot(mx - self.x, my - self.y) <= self.radius

class Decoration:
    def __init__(self, dtype, pos):
        self.type = dtype
        self.pos = pos

def draw_gradient_background():
    for y in range(HEIGHT):
        t = y / HEIGHT
        if t < 0.5:
            t2 = t / 0.5
            r = int(SKY_TOP[0] + (SKY_MID[0] - SKY_TOP[0]) * t2)
            g = int(SKY_TOP[1] + (SKY_MID[1] - SKY_TOP[1]) * t2)
            b = int(SKY_TOP[2] + (SKY_MID[2] - SKY_TOP[2]) * t2)
        else:
            t2 = (t - 0.5) / 0.5
            r = int(SKY_MID[0] + (SKY_BOTTOM[0] - SKY_MID[0]) * t2)
            g = int(SKY_MID[1] + (SKY_BOTTOM[1] - SKY_MID[1]) * t2)
            b = int(SKY_MID[2] + (SKY_BOTTOM[2] - SKY_MID[2]) * t2)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

def create_snowflakes(n=90):
    flakes = []
    for _ in range(n):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        speed = random.uniform(0.5, 1.4)
        radius = random.randint(1, 3)
        flakes.append([x, y, speed, radius])
    return flakes

def update_snowflakes(flakes):
    for f in flakes:
        f[1] += f[2]
        f[0] += math.sin(pygame.time.get_ticks() * 0.001 + f[1] * 0.05) * 0.2
        if f[1] > HEIGHT:
            f[0] = random.randint(0, WIDTH)
            f[1] = -5
            f[2] = random.uniform(0.5, 1.4)
    for f in flakes:
        pygame.draw.circle(screen, (250, 250, 255), (int(f[0]), int(f[1])), f[3])

def draw_ground():
    pygame.draw.rect(screen, (240, 245, 255), (0, HEIGHT - 90, WIDTH, 90))
    pygame.draw.arc(
        screen,
        (235, 240, 252),
        (int(-WIDTH * 0.2), HEIGHT - 140, int(WIDTH * 1.4), 120),
        math.pi, 2 * math.pi,
        0
    )

def draw_background_objects(tree_data):
    # 月
    pygame.draw.circle(screen, (255, 255, 230), (80, 80), 26)
    pygame.draw.circle(screen, (220, 230, 240), (72, 74), 26)

    base_y = HEIGHT - 90
    for (x, h) in tree_data:
        color = (80, 110, 150)
        points = [(x, base_y - h), (x - 28, base_y), (x + 28, base_y)]
        pygame.draw.polygon(screen, color, points)

def draw_instructions(game_state):
    if game_state == "build":
        texts = [
            "Build mode",
            "Click snowball: select / drag",
            "Arrow Up / Down: resize selected",
            "SPACE: finish shape and go to decorate"
        ]
    else:
        texts = [
            "Decorate mode",
            "Click a part on the right",
            "Then click on the snow man to place",
            "ESC: quit"
        ]
    y = 10
    for text in texts:
        surf = FONT_SMALL.render(text, True, BLACK)
        screen.blit(surf, (14, y))
        y += 20

def draw_palette(tools, current_tool):
    panel_rect = pygame.Rect(WIDTH - 190, 40, 170, HEIGHT - 80)
    pygame.draw.rect(screen, (250, 252, 255), panel_rect, border_radius=20)
    pygame.draw.rect(screen, UI_BORDER, panel_rect, 2, border_radius=20)

    title = FONT_MED.render("Decorations", True, BLACK)
    screen.blit(title, (panel_rect.x + 20, panel_rect.y + 12))

    y = panel_rect.y + 50
    for key, info in tools.items():
        rect = pygame.Rect(panel_rect.x + 18, y, 134, 42)
        if key == current_tool:
            pygame.draw.rect(screen, UI_ACTIVE, rect, border_radius=12)
        else:
            pygame.draw.rect(screen, UI_INACTIVE, rect, border_radius=12)
        pygame.draw.rect(screen, UI_BORDER, rect, 1, border_radius=12)

        label = FONT_SMALL.render(info["label"], True, BLACK)
        screen.blit(label, (rect.x + 10, rect.y + 12))
        info["rect"] = rect
        y += 50

def draw_decorations(decorations, snowballs, hat_on):
    for d in decorations:
        x, y = d.pos
        if d.type == "eye":
            pygame.draw.circle(screen, BLACK, (int(x), int(y)), 4)
        elif d.type == "button":
            pygame.draw.circle(screen, BLACK, (int(x), int(y)), 5)
        elif d.type == "nose":
            pygame.draw.circle(screen, ORANGE, (int(x), int(y)), 5)
        elif d.type == "star":
            pygame.draw.circle(screen, RED, (int(x), int(y)), 4)
        elif d.type == "scarf":
            rect = pygame.Rect(0, 0, 46, 14)
            rect.center = (int(x), int(y))
            pygame.draw.rect(screen, SCARF, rect, border_radius=6)

    if len(snowballs) == 2 and hat_on:
        top = min(snowballs, key=lambda s: s.y)

        hat_width = top.radius * 1.4
        hat_height = top.radius * 0.7
        brim_height = top.radius * 0.15
        cx, cy = top.x, top.y - top.radius
        brim_rect = pygame.Rect(0, 0, hat_width, brim_height)
        brim_rect.center = (cx, cy - 4)
        hat_rect = pygame.Rect(0, 0, hat_width * 0.6, hat_height)
        hat_rect.midbottom = (cx, brim_rect.top + 4)
        pygame.draw.rect(screen, BLACK, brim_rect, border_radius=4)
        pygame.draw.rect(screen, BLACK, hat_rect, border_radius=6)

def check_snowman_shape(snowballs):
    if len(snowballs) != 2:
        return False
    top = min(snowballs, key=lambda s: s.y)
    bottom = max(snowballs, key=lambda s: s.y)

    if top.radius > bottom.radius * 0.9:
        return False
    if top.radius < bottom.radius * 0.5:
        return False

    dx = abs(top.x - bottom.x)
    if dx > bottom.radius * 0.6:
        return False

    dist = math.hypot(top.x - bottom.x, top.y - bottom.y)
    ideal = top.radius + bottom.radius
    if dist > ideal * 1.1 or dist < ideal * 0.7:
        return False

    return True

def main():
    snowballs = [
        Snowball(WIDTH * 0.40, HEIGHT - 130, 42),
        Snowball(WIDTH * 0.40, HEIGHT - 230, 32)
    ]

    selected_ball = None
    dragging = False
    offset_x = 0
    offset_y = 0

    flakes = create_snowflakes()

    # 木のデータは一度だけ作成して固定
    tree_data = []
    base_y = HEIGHT - 90
    for i in range(8):
        x = 80 + i * 80
        h = random.randint(80, 120)
        tree_data.append((x, h))

    game_state = "build"
    decorations = []
    hat_on = False

    tools = {
        "eye":   {"label": "Eyes (black)",  "rect": None},
        "nose":  {"label": "Nose (orange)", "rect": None},
        "button":{"label": "Buttons",       "rect": None},
        "star":  {"label": "Star",          "rect": None},
        "hat":   {"label": "Hat ON/OFF",    "rect": None},
        "scarf": {"label": "Scarf (free)",  "rect": None},
    }
    current_tool = "eye"

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if game_state == "build":
                    clicked_ball = None
                    for s in reversed(snowballs):
                        if s.is_inside(mx, my):
                            clicked_ball = s
                            break
                    if clicked_ball:
                        selected_ball = clicked_ball
                        for s in snowballs:
                            s.selected = (s is selected_ball)
                        offset_x = selected_ball.x - mx
                        offset_y = selected_ball.y - my
                        dragging = True
                    else:
                        selected_ball = None
                        for s in snowballs:
                            s.selected = False
                else:
                    handled = False
                    for key, info in tools.items():
                        rect = info["rect"]
                        if rect and rect.collidepoint(mx, my):
                            if key == "hat":
                                hat_on = not hat_on
                            else:
                                current_tool = key
                            handled = True
                            break
                    if not handled and len(snowballs) == 2:
                        top = min(snowballs, key=lambda s: s.y)
                        bottom = max(snowballs, key=lambda s: s.y)
                        in_top = top.is_inside(mx, my)
                        in_bottom = bottom.is_inside(mx, my)
                        if in_top or in_bottom:
                            if current_tool in ("eye", "nose", "button", "star", "scarf"):
                                decorations.append(Decoration(current_tool, (mx, my)))

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging and selected_ball and game_state == "build":
                    mx, my = event.pos
                    selected_ball.x = mx + offset_x
                    selected_ball.y = my + offset_y

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if game_state == "build":
                    if event.key == pygame.K_SPACE:
                        if check_snowman_shape(snowballs):
                            game_state = "decorate"
                            # 確定したら選択状態をリセットして光を消す
                            selected_ball = None
                            for s in snowballs:
                                s.selected = False
                            dragging = False
                        else:
                            pass
                    if selected_ball:
                        if event.key == pygame.K_UP:
                            selected_ball.radius += 3
                            if selected_ball.radius > 130:
                                selected_ball.radius = 130
                        elif event.key == pygame.K_DOWN:
                            selected_ball.radius -= 3
                            if selected_ball.radius < 20:
                                selected_ball.radius = 20

        draw_gradient_background()
        draw_background_objects(tree_data)
        update_snowflakes(flakes)
        draw_ground()

        for s in snowballs:
            s.draw(screen)

        draw_decorations(decorations, snowballs, hat_on)
        draw_instructions(game_state)
        draw_palette(tools, current_tool if game_state == "decorate" else None)

        hint_text = (
            "Select a snowball, move and resize it, then press SPACE."
            if game_state == "build"
            else "Keep decorating your snow man. ESC to quit."
        )
        msg = FONT_SMALL.render(hint_text, True, BLACK)
        screen.blit(msg, (14, HEIGHT - 30))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
