import pygame, sys, random, math

pygame.init()
CELL_SIZE = 20
GRID_SIZE = 30
WIDTH, HEIGHT = CELL_SIZE * GRID_SIZE, CELL_SIZE * GRID_SIZE
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)

snake = [(10, 10), (9, 10), (8, 10)]
direction = (1, 0)
food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
particles = []
paused = False
game_over = False
menu = True
score = 0

tongue_timer = 0
tongue_state = True

bite_sound = pygame.mixer.Sound("bite.wav")
pygame.mixer.music.load("bg_music.wav")
pygame.mixer.music.play(-1)

def draw_snake():
    for i, (x, y) in enumerate(snake):
        if i == 0:
            gradient = (0, int(255 * i / len(snake)), int(255 * (len(snake) - i) / len(snake)))
            pygame.draw.rect(screen, gradient, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
            
            hx, hy = x, y
            eye_size = 3
            if direction == (1, 0):
                eye1_pos = (hx * CELL_SIZE + 14, hy * CELL_SIZE + 6)
                eye2_pos = (hx * CELL_SIZE + 14, hy * CELL_SIZE + 14)
            elif direction == (-1, 0):
                eye1_pos = (hx * CELL_SIZE + 6, hy * CELL_SIZE + 6)
                eye2_pos = (hx * CELL_SIZE + 6, hy * CELL_SIZE + 14)
            elif direction == (0, -1):
                eye1_pos = (hx * CELL_SIZE + 6, hy * CELL_SIZE + 6)
                eye2_pos = (hx * CELL_SIZE + 14, hy * CELL_SIZE + 6)
            else:
                eye1_pos = (hx * CELL_SIZE + 6, hy * CELL_SIZE + 14)
                eye2_pos = (hx * CELL_SIZE + 14, hy * CELL_SIZE + 14)
            
            pygame.draw.circle(screen, (255, 255, 255), eye1_pos, eye_size)
            pygame.draw.circle(screen, (255, 255, 255), eye2_pos, eye_size)
            pygame.draw.circle(screen, (0, 0, 0), eye1_pos, 2)
            pygame.draw.circle(screen, (0, 0, 0), eye2_pos, 2)
            
            global tongue_timer, tongue_state
            tongue_timer += 1
            if tongue_timer > 10:
                tongue_state = not tongue_state
                tongue_timer = 0
            if tongue_state:
                tx = hx * CELL_SIZE + CELL_SIZE // 2 + direction[0] * CELL_SIZE // 2
                ty = hy * CELL_SIZE + CELL_SIZE // 2 + direction[1] * CELL_SIZE // 2
                if direction != (0, 0):
                    tongue_tip_x = tx + direction[0] * 6
                    tongue_tip_y = ty + direction[1] * 6
                    pygame.draw.line(screen, (255, 50, 50), (hx * CELL_SIZE + CELL_SIZE // 2, hy * CELL_SIZE + CELL_SIZE // 2), (tongue_tip_x, tongue_tip_y), 3)
                    fork_size = 3
                    if direction[0] != 0:
                        pygame.draw.line(screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x, tongue_tip_y - fork_size), 2)
                        pygame.draw.line(screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x, tongue_tip_y + fork_size), 2)
                    else:
                        pygame.draw.line(screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x - fork_size, tongue_tip_y), 2)
                        pygame.draw.line(screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x + fork_size, tongue_tip_y), 2)

        elif i == len(snake) - 1:
            gradient = (0, int(255 * i / len(snake)), int(255 * (len(snake) - i) / len(snake)))
            tx, ty = x, y
            
            if len(snake) > 1:
                prev_x, prev_y = snake[i-1]
                tail_dir_x = tx - prev_x
                tail_dir_y = ty - prev_y
                
                if tail_dir_x == 1:
                    points = [(tx * CELL_SIZE, ty * CELL_SIZE), 
                             (tx * CELL_SIZE, ty * CELL_SIZE + CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE - 6, ty * CELL_SIZE + CELL_SIZE // 2)]
                elif tail_dir_x == -1:
                    points = [(tx * CELL_SIZE + CELL_SIZE, ty * CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE, ty * CELL_SIZE + CELL_SIZE),
                             (tx * CELL_SIZE + 6, ty * CELL_SIZE + CELL_SIZE // 2)]
                elif tail_dir_y == 1:
                    points = [(tx * CELL_SIZE, ty * CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE, ty * CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE // 2, ty * CELL_SIZE + CELL_SIZE - 6)]
                else:
                    points = [(tx * CELL_SIZE, ty * CELL_SIZE + CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE, ty * CELL_SIZE + CELL_SIZE),
                             (tx * CELL_SIZE + CELL_SIZE // 2, ty * CELL_SIZE + 6)]
                
                pygame.draw.polygon(screen, gradient, points)
            else:
                pygame.draw.rect(screen, gradient, (tx * CELL_SIZE, ty * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        else:
            gradient = (0, int(255 * i / len(snake)), int(255 * (len(snake) - i) / len(snake)))
            pygame.draw.rect(screen, gradient, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_food():
    pygame.draw.circle(screen, (255, 100, 0), (food[0] * CELL_SIZE + CELL_SIZE // 2, food[1] * CELL_SIZE + CELL_SIZE // 2), CELL_SIZE // 2)

def add_particle(x, y):
    particles.append([[x, y], [random.uniform(-1, 1), random.uniform(-1, 1)], 8])

def draw_particles():
    for p in particles[:]:
        p[0][0] += p[1][0]
        p[0][1] += p[1][1]
        p[2] -= 0.2
        if p[2] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(screen, (0, 200, 255), (int(p[0][0]), int(p[0][1])), int(p[2]))

def reset():
    global snake, direction, food, particles, paused, game_over, score
    snake = [(10, 10), (9, 10), (8, 10)]
    direction = (1, 0)
    food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
    particles = []
    paused = False
    game_over = False
    score = 0

def wrap(x, y):
    return x % GRID_SIZE, y % GRID_SIZE

def draw_ui():
    txt = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(txt, (10, 10))

def draw_menu():
    screen.fill((30, 30, 30))
    t1 = font.render("SNAKE GAME", True, (0, 255, 0))
    t2 = font.render("Press SPACE to Start", True, (255, 255, 255))
    screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 80))
    screen.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2))

while True:
    screen.fill((0, 0, 0))
    if menu:
        draw_menu()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                menu = False
                reset()
        pygame.display.flip()
        clock.tick(15)
        continue

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != (0, 1): direction = (0, -1)
            if event.key == pygame.K_DOWN and direction != (0, -1): direction = (0, 1)
            if event.key == pygame.K_LEFT and direction != (1, 0): direction = (-1, 0)
            if event.key == pygame.K_RIGHT and direction != (-1, 0): direction = (1, 0)
            if event.key == pygame.K_p: paused = not paused
            if event.key == pygame.K_r and game_over: reset()

    if paused or game_over:
        t = font.render("Paused" if not game_over else "Game Over", True, (255, 255, 0))
        screen.blit(t, (WIDTH // 2 - t.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        clock.tick(10)
        continue

    hx, hy = snake[0]
    new_head = wrap(hx + direction[0], hy + direction[1])

    if new_head in snake[:-1]:
        game_over = True
        continue

    snake.insert(0, new_head)
    add_particle(hx * CELL_SIZE + CELL_SIZE//2, hy * CELL_SIZE + CELL_SIZE//2)

    if new_head == food:
        food = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
        score += 1
        bite_sound.play()
    else:
        snake.pop()

    draw_particles()
    draw_food()
    draw_snake()
    draw_ui()

    pygame.display.flip()
    clock.tick(15)