import os
import random
import sys
import pygame

CELL_SIZE = 20
GRID_WIDTH, GRID_HEIGHT = 30, 20
WIDTH, HEIGHT = CELL_SIZE * GRID_WIDTH, CELL_SIZE * GRID_HEIGHT
BASE_FPS = 10
HIGHSCORE_FILE = "highscore.txt"
WHITE, BLACK = (255, 255, 255), (0, 0, 0)

BASE_SPEED = 2     
MAX_SPEED = 25.0     
SPEED_PER_FOOD = 0.3  

DIRECTION_KEYS = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
}


def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE) as f:
                return int(f.read().strip() or 0)
        except (ValueError, OSError):
            pass
    return 0


def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except OSError:
        pass


def random_food_position(snake):
    free = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in snake]
    return random.choice(free)


def draw_text(surface, font, text, x, y, align="topright"):
    txt = font.render(text, True, WHITE)
    rect = txt.get_rect(**{align: (x, y)})
    surface.blit(txt, rect)


def reset_game():
    cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
    snake = [(cx - i, cy) for i in range(3)]
    return snake, (1, 0), random_food_position(snake), 0, BASE_FPS


def show_message_screen(screen, small_font, big_font, title, subtitle):
    clock = pygame.time.Clock()
    while True:
        screen.fill(BLACK)
        draw_text(screen, big_font, title, WIDTH // 2, HEIGHT // 2 - 30, "center")
        draw_text(screen, small_font, subtitle, WIDTH // 2, HEIGHT // 2 + 20, "center")
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    pygame.quit(); sys.exit()
        clock.tick(10)


def start_pause_screen(screen, small_font, big_font, clock):
    """Shown before each run starts (first game and after every restart).
    Blocks here until the player presses a direction key, then returns
    that direction so it becomes the snake's starting direction."""
    while True:
        screen.fill(BLACK)
        draw_text(screen, big_font, "PAUSED", WIDTH // 2, HEIGHT // 2 - 20, "center")
        draw_text(screen, small_font, "Press a direction key to start", WIDTH // 2, HEIGHT // 2 + 20, "center")
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key in DIRECTION_KEYS:
                    return DIRECTION_KEYS[event.key]
        clock.tick(15)


def handle_input(direction):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type != pygame.KEYDOWN:
            continue
        if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
            direction = (0, -1)
        elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
            direction = (0, 1)
        elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
            direction = (-1, 0)
        elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
            direction = (1, 0)
        elif event.key == pygame.K_p:
            return direction, True
        elif event.key == pygame.K_ESCAPE:
            pygame.quit(); sys.exit()
    return direction, False


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake with Images")
    clock = pygame.time.Clock()

    snake_img = pygame.transform.scale(pygame.image.load("C:\\Users\\reaga\\OneDrive\\Documents\\programming\\snake game\\snake body.jpg"), (CELL_SIZE, CELL_SIZE))
    apple_img = pygame.transform.scale(pygame.image.load("C:\\Users\\reaga\\OneDrive\\Documents\\programming\\snake game\\apple.jpg"), (CELL_SIZE, CELL_SIZE))

    small_font = pygame.font.SysFont("consolas", 18)
    big_font = pygame.font.SysFont("consolas", 48)

    highscore = load_highscore()
    snake, direction, food, score, speed = reset_game()

    # Pause screen before the game starts: waits for a direction key press.
    direction = start_pause_screen(screen, small_font, big_font, clock)
    paused = False

    while True:
        direction, toggle_pause = handle_input(direction)
        if toggle_pause:
            paused = not paused

        if paused:
            screen.fill(BLACK)
            draw_text(screen, big_font, "PAUSED", WIDTH // 2, HEIGHT // 2 - 20, "center")
            draw_text(screen, small_font, "Press P to resume", WIDTH // 2, HEIGHT // 2 + 20, "center")
            pygame.display.flip()
            clock.tick(10)
            continue

        head_x, head_y = snake[0]
        new_head = (head_x + direction[0], head_y + direction[1])
        crashed = (
            not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT)
            or new_head in snake
        )

        if crashed:
            highscore = max(highscore, score)
            save_highscore(highscore)
            show_message_screen(screen, small_font, big_font, "GAME OVER",
                                 f"Score: {score}  Highscore: {highscore}  (R to restart)")
            snake, direction, food, score, speed = reset_game()
            # Same pause screen again before the next run starts.
            direction = start_pause_screen(screen, small_font, big_font, clock)
            paused = False
            continue

        snake.insert(0, new_head)
        if new_head == food:
            score += 1
            speed += score % 5 == 0
            food = random_food_position(snake)
        else:
            snake.pop()

        screen.fill(BLACK)
        screen.blit(apple_img, (food[0] * CELL_SIZE, food[1] * CELL_SIZE))
        for x, y in snake:
            screen.blit(snake_img, (x * CELL_SIZE, y * CELL_SIZE))

        draw_text(screen, small_font, f"Score: {score}", 8, 8, "topleft")
        draw_text(screen, small_font, f"Highscore: {highscore}", WIDTH - 8, 8, "topright")
        draw_text(screen, small_font, "P = pause, R = restart after crash", WIDTH // 2, HEIGHT - 18, "center")

        pygame.display.flip()
        clock.tick(speed)




if __name__ == "__main__":
    main()