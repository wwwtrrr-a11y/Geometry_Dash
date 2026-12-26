import pygame
import sys

WIDTH, HEIGHT = 900, 500
GROUND_Y = 400
FPS = 60

CUBE_SIZE = 44
CUBE_X = 160
SCROLL_SPEED = 7.0
GRAVITY = 0.95
JUMP_VELOCITY = -16.5

# Формат: ("spike", x) или ("block", x, y, w, h) — координаты в мировом пространстве
LEVEL_OBJECTS = [
    ("spike", 560),
    ("spike", 860),
    ("block", 1120, GROUND_Y - 44, 44, 44),
    ("spike", 1164),
    ("block", 1420, GROUND_Y - 44, 88, 44),
    ("block", 1508, GROUND_Y - 88, 44, 88),
    ("spike", 1740),
    ("spike", 1784),
    ("block", 2060, GROUND_Y - 44, 44, 44),
    ("block", 2240, GROUND_Y - 88, 44, 88),
    ("spike", 2520),
]
LEVEL_END_X = 2850


def spike_rect(world_x: float) -> pygame.Rect:
    return pygame.Rect(world_x + 8, GROUND_Y - 34, 28, 34)


def draw_spike(surface: pygame.Surface, screen_x: float) -> None:
    pts = [
        (screen_x, GROUND_Y),
        (screen_x + 22, GROUND_Y - 42),
        (screen_x + 44, GROUND_Y),
    ]
    pygame.draw.polygon(surface, (255, 70, 110), pts)
    pygame.draw.polygon(surface, (255, 220, 230), pts, 2)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Mini Geometry Dash")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 24, bold=True)

    def reset():
        return {
            "world_x": 0.0,
            "cube_y": float(GROUND_Y - CUBE_SIZE),
            "vel_y": 0.0,
            "on_ground": False,
            "angle": 0.0,
            "attempts": state["attempts"] + 1 if "state" in locals() else 1,
            "won": False,
        }

    state = {"attempts": 0}
    state = reset()

    while True:
        clock.tick(FPS)
        jump_pressed = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    jump_pressed = True
                if event.key == pygame.K_r:
                    attempts = state["attempts"]
                    state = reset()
                    state["attempts"] = attempts

        keys = pygame.key.get_pressed()
        hold_jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]

        if not state["won"]:
            state["world_x"] += SCROLL_SPEED

            if (jump_pressed or hold_jump) and state["on_ground"]:
                state["vel_y"] = JUMP_VELOCITY
                state["on_ground"] = False

            state["vel_y"] += GRAVITY
            prev_y = state["cube_y"]
            state["cube_y"] += state["vel_y"]

            cube_world_x = CUBE_X + state["world_x"]
            cube_rect = pygame.Rect(cube_world_x + 4, state["cube_y"] + 4, CUBE_SIZE - 8, CUBE_SIZE - 8)
            state["on_ground"] = False

            # Пол
            if state["cube_y"] >= GROUND_Y - CUBE_SIZE:
                state["cube_y"] = float(GROUND_Y - CUBE_SIZE)
                state["vel_y"] = 0.0
                state["on_ground"] = True

            # Блоки: приземление сверху или смерть при ударе в бок
            for obj in LEVEL_OBJECTS:
                if obj[0] == "block":
                    _, bx, by, bw, bh = obj
                    block_rect = pygame.Rect(bx, by, bw, bh)
                    if cube_rect.colliderect(block_rect):
                        prev_bottom = prev_y + CUBE_SIZE
                        if state["vel_y"] >= 0 and prev_bottom <= by + 18:
                            state["cube_y"] = float(by - CUBE_SIZE)
                            state["vel_y"] = 0.0
                            state["on_ground"] = True
                        else:
                            attempts = state["attempts"]
                            state = reset()
                            state["attempts"] = attempts
                            break

            # Шипы
            cube_world_x = CUBE_X + state["world_x"]
            cube_rect = pygame.Rect(cube_world_x + 6, state["cube_y"] + 6, CUBE_SIZE - 12, CUBE_SIZE - 12)
            for obj in LEVEL_OBJECTS:
                if obj[0] == "spike" and cube_rect.colliderect(spike_rect(obj[1])):
                    attempts = state["attempts"]
                    state = reset()
                    state["attempts"] = attempts
                    break

            # Вращение куба в воздухе, выравнивание на земле
            if state["on_ground"]:
                state["angle"] = round(state["angle"] / 90.0) * 90.0
            else:
                state["angle"] = (state["angle"] - 6.5) % 360

            if state["world_x"] >= LEVEL_END_X:
                state["won"] = True

        # Отрисовка
        screen.fill((22, 28, 66))
        pygame.draw.rect(screen, (14, 18, 44), (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.line(screen, (90, 220, 255), (0, GROUND_Y), (WIDTH, GROUND_Y), 3)

        for obj in LEVEL_OBJECTS:
            if obj[0] == "spike":
                sx = obj[1] - state["world_x"]
                if -60 <= sx <= WIDTH + 60:
                    draw_spike(screen, sx)
            elif obj[0] == "block":
                _, bx, by, bw, bh = obj
                sx = bx - state["world_x"]
                if -bw <= sx <= WIDTH + bw:
                    rect = pygame.Rect(sx, by, bw, bh)
                    pygame.draw.rect(screen, (55, 130, 255), rect)
                    pygame.draw.rect(screen, (180, 230, 255), rect, 2)

        # Куб с поворотом
        cube_surf = pygame.Surface((CUBE_SIZE, CUBE_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(cube_surf, (80, 255, 140), (0, 0, CUBE_SIZE, CUBE_SIZE), border_radius=6)
        pygame.draw.rect(cube_surf, (20, 60, 40), (9, 9, CUBE_SIZE - 18, CUBE_SIZE - 18), 3, border_radius=3)
        rotated = pygame.transform.rotate(cube_surf, state["angle"])
        rot_rect = rotated.get_rect(center=(CUBE_X + CUBE_SIZE / 2, state["cube_y"] + CUBE_SIZE / 2))
        screen.blit(rotated, rot_rect.topleft)

        progress = min(100, int((state["world_x"] / LEVEL_END_X) * 100))
        hud = font.render(f"Attempt {state['attempts']}  |  {progress}%", True, (255, 255, 255))
        screen.blit(hud, (20, 18))

        if state["won"]:
            win_text = font.render("LEVEL COMPLETE! Press R to replay", True, (255, 230, 90))
            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, 120))

        pygame.display.flip()


if __name__ == "__main__":
    main()