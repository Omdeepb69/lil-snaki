import pygame
import sys
import random
import math
import numpy as np

class SnakeGame:
    def __init__(self, render=True):
        pygame.init()
        self.CELL_SIZE = 20
        self.GRID_SIZE = 30
        self.WIDTH = self.CELL_SIZE * self.GRID_SIZE
        self.HEIGHT = self.CELL_SIZE * self.GRID_SIZE
        self.render = render
        
        if self.render:
            self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
            pygame.display.set_caption("lil snaki AI")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.SysFont(None, 40)
        
        self.reset()
        
        self.tongue_timer = 0
        self.tongue_state = True
        
        try:
            self.bite_sound = pygame.mixer.Sound("bite.wav")
            pygame.mixer.music.load("bg_music.wav")
            pygame.mixer.music.play(-1)
        except:
            self.bite_sound = None
    
    def reset(self):
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)
        self.food = self._place_food()
        self.particles = []
        self.score = 0
        self.frame_iteration = 0
        self.steps_without_food = 0
        return self.get_state()
    
    def get_state(self):
        head = self.snake[0]
        
        point_l = self._wrap(head[0] - 1, head[1])
        point_r = self._wrap(head[0] + 1, head[1])
        point_u = self._wrap(head[0], head[1] - 1)
        point_d = self._wrap(head[0], head[1] + 1)
        
        dir_l = self.direction == (-1, 0)
        dir_r = self.direction == (1, 0)
        dir_u = self.direction == (0, -1)
        dir_d = self.direction == (0, 1)
        
        state = [
            (dir_r and self._is_collision(point_r)) or
            (dir_l and self._is_collision(point_l)) or
            (dir_u and self._is_collision(point_u)) or
            (dir_d and self._is_collision(point_d)),
            
            (dir_u and self._is_collision(point_r)) or
            (dir_d and self._is_collision(point_l)) or
            (dir_l and self._is_collision(point_u)) or
            (dir_r and self._is_collision(point_d)),
            
            (dir_d and self._is_collision(point_r)) or
            (dir_u and self._is_collision(point_l)) or
            (dir_r and self._is_collision(point_u)) or
            (dir_l and self._is_collision(point_d)),
            
            dir_l,
            dir_r,
            dir_u,
            dir_d,
            
            self.food[0] < head[0],
            self.food[0] > head[0],
            self.food[1] < head[1],
            self.food[1] > head[1]
        ]
        
        return np.array(state, dtype=int)
    
    def play_step(self, action):
        self.frame_iteration += 1
        self.steps_without_food += 1
        
        old_score = self.score
        old_distance = self._get_distance_to_food()
        
        self._move(action)
        
        reward = self._calculate_reward(old_score, old_distance)
        game_over = self._is_collision() or self.steps_without_food > 100 * len(self.snake)
        
        if self.render:
            self._update_ui()
        
        return self.get_state(), reward, game_over, {'score': self.score}
    
    def step(self, action):
        return self.play_step(action)
    
    def render_game(self):
        if self.render:
            self._update_ui()
    
    def _move(self, action):
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        current_idx = directions.index(self.direction)
        
        if np.array_equal(action, [1, 0, 0]):
            new_idx = current_idx
        elif np.array_equal(action, [0, 1, 0]):
            new_idx = (current_idx + 1) % 4
        else:
            new_idx = (current_idx - 1) % 4
        
        self.direction = directions[new_idx]
        
        hx, hy = self.snake[0]
        new_head = self._wrap(hx + self.direction[0], hy + self.direction[1])
        
        self.snake.insert(0, new_head)
        self._add_particle(hx * self.CELL_SIZE + self.CELL_SIZE//2, hy * self.CELL_SIZE + self.CELL_SIZE//2)
        
        if new_head == self.food:
            self.food = self._place_food()
            self.score += 1
            self.steps_without_food = 0
            if self.bite_sound:
                self.bite_sound.play()
        else:
            self.snake.pop()
    
    def _place_food(self):
        while True:
            food_pos = (random.randint(0, self.GRID_SIZE - 1), random.randint(0, self.GRID_SIZE - 1))
            if food_pos not in self.snake:
                return food_pos
    
    def _get_distance_to_food(self):
        head = self.snake[0]
        return abs(head[0] - self.food[0]) + abs(head[1] - self.food[1])
    
    def _calculate_reward(self, old_score, old_distance):
        reward = 0
        
        if self.score > old_score:
            reward = 10
        elif self._is_collision():
            reward = -10
        else:
            new_distance = self._get_distance_to_food()
            if new_distance < old_distance:
                reward = 1
            else:
                reward = -1
        
        return reward
    
    def _is_collision(self, point=None):
        if point is None:
            point = self.snake[0]
        return point in self.snake[1:]
    
    def _check_collision(self):
        return self._is_collision()
    
    def _wrap(self, x, y):
        return x % self.GRID_SIZE, y % self.GRID_SIZE
    
    def _add_particle(self, x, y):
        self.particles.append([[x, y], [random.uniform(-1, 1), random.uniform(-1, 1)], 8])
    
    def _update_ui(self):
        if not self.render:
            return
            
        self.screen.fill((0, 0, 0))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
        self._draw_particles()
        self._draw_food()
        self._draw_snake()
        self._draw_ui()
        
        pygame.display.flip()
        self.clock.tick(15)
    
    def _draw_snake(self):
        if not self.render:
            return
            
        for i, (x, y) in enumerate(self.snake):
            if i == 0:
                gradient = (0, int(255 * i / len(self.snake)), int(255 * (len(self.snake) - i) / len(self.snake)))
                pygame.draw.rect(self.screen, gradient, (x * self.CELL_SIZE, y * self.CELL_SIZE, self.CELL_SIZE, self.CELL_SIZE))
                
                hx, hy = x, y
                eye_size = 3
                if self.direction == (1, 0):
                    eye1_pos = (hx * self.CELL_SIZE + 14, hy * self.CELL_SIZE + 6)
                    eye2_pos = (hx * self.CELL_SIZE + 14, hy * self.CELL_SIZE + 14)
                elif self.direction == (-1, 0):
                    eye1_pos = (hx * self.CELL_SIZE + 6, hy * self.CELL_SIZE + 6)
                    eye2_pos = (hx * self.CELL_SIZE + 6, hy * self.CELL_SIZE + 14)
                elif self.direction == (0, -1):
                    eye1_pos = (hx * self.CELL_SIZE + 6, hy * self.CELL_SIZE + 6)
                    eye2_pos = (hx * self.CELL_SIZE + 14, hy * self.CELL_SIZE + 6)
                else:
                    eye1_pos = (hx * self.CELL_SIZE + 6, hy * self.CELL_SIZE + 14)
                    eye2_pos = (hx * self.CELL_SIZE + 14, hy * self.CELL_SIZE + 14)
                
                pygame.draw.circle(self.screen, (255, 255, 255), eye1_pos, eye_size)
                pygame.draw.circle(self.screen, (255, 255, 255), eye2_pos, eye_size)
                pygame.draw.circle(self.screen, (0, 0, 0), eye1_pos, 2)
                pygame.draw.circle(self.screen, (0, 0, 0), eye2_pos, 2)
                
                self.tongue_timer += 1
                if self.tongue_timer > 10:
                    self.tongue_state = not self.tongue_state
                    self.tongue_timer = 0
                if self.tongue_state:
                    tx = hx * self.CELL_SIZE + self.CELL_SIZE // 2 + self.direction[0] * self.CELL_SIZE // 2
                    ty = hy * self.CELL_SIZE + self.CELL_SIZE // 2 + self.direction[1] * self.CELL_SIZE // 2
                    if self.direction != (0, 0):
                        tongue_tip_x = tx + self.direction[0] * 6
                        tongue_tip_y = ty + self.direction[1] * 6
                        pygame.draw.line(self.screen, (255, 50, 50), (hx * self.CELL_SIZE + self.CELL_SIZE // 2, hy * self.CELL_SIZE + self.CELL_SIZE // 2), (tongue_tip_x, tongue_tip_y), 3)
                        fork_size = 3
                        if self.direction[0] != 0:
                            pygame.draw.line(self.screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x, tongue_tip_y - fork_size), 2)
                            pygame.draw.line(self.screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x, tongue_tip_y + fork_size), 2)
                        else:
                            pygame.draw.line(self.screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x - fork_size, tongue_tip_y), 2)
                            pygame.draw.line(self.screen, (255, 50, 50), (tongue_tip_x, tongue_tip_y), (tongue_tip_x + fork_size, tongue_tip_y), 2)

            elif i == len(self.snake) - 1:
                gradient = (0, int(255 * i / len(self.snake)), int(255 * (len(self.snake) - i) / len(self.snake)))
                tx, ty = x, y
                
                if len(self.snake) > 1:
                    prev_x, prev_y = self.snake[i-1]
                    tail_dir_x = tx - prev_x
                    tail_dir_y = ty - prev_y
                    
                    if tail_dir_x == 1:
                        points = [(tx * self.CELL_SIZE, ty * self.CELL_SIZE), 
                                 (tx * self.CELL_SIZE, ty * self.CELL_SIZE + self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE - 6, ty * self.CELL_SIZE + self.CELL_SIZE // 2)]
                    elif tail_dir_x == -1:
                        points = [(tx * self.CELL_SIZE + self.CELL_SIZE, ty * self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE, ty * self.CELL_SIZE + self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + 6, ty * self.CELL_SIZE + self.CELL_SIZE // 2)]
                    elif tail_dir_y == 1:
                        points = [(tx * self.CELL_SIZE, ty * self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE, ty * self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE // 2, ty * self.CELL_SIZE + self.CELL_SIZE - 6)]
                    else:
                        points = [(tx * self.CELL_SIZE, ty * self.CELL_SIZE + self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE, ty * self.CELL_SIZE + self.CELL_SIZE),
                                 (tx * self.CELL_SIZE + self.CELL_SIZE // 2, ty * self.CELL_SIZE + 6)]
                    
                    pygame.draw.polygon(self.screen, gradient, points)
                else:
                    pygame.draw.rect(self.screen, gradient, (tx * self.CELL_SIZE, ty * self.CELL_SIZE, self.CELL_SIZE, self.CELL_SIZE))
            else:
                gradient = (0, int(255 * i / len(self.snake)), int(255 * (len(self.snake) - i) / len(self.snake)))
                pygame.draw.rect(self.screen, gradient, (x * self.CELL_SIZE, y * self.CELL_SIZE, self.CELL_SIZE, self.CELL_SIZE))

    def _draw_food(self):
        if not self.render:
            return
        pygame.draw.circle(self.screen, (255, 100, 0), (self.food[0] * self.CELL_SIZE + self.CELL_SIZE // 2, self.food[1] * self.CELL_SIZE + self.CELL_SIZE // 2), self.CELL_SIZE // 2)

    def _draw_particles(self):
        if not self.render:
            return
        for p in self.particles[:]:
            p[0][0] += p[1][0]
            p[0][1] += p[1][1]
            p[2] -= 0.2
            if p[2] <= 0:
                self.particles.remove(p)
            else:
                pygame.draw.circle(self.screen, (0, 200, 255), (int(p[0][0]), int(p[0][1])), int(p[2]))

    def _draw_ui(self):
        if not self.render:
            return
        txt = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(txt, (10, 10))

if __name__ == "__main__":
    game = SnakeGame(render=True)
    
    while True:
        action = [1, 0, 0]
        state, reward, game_over, info = game.play_step(action)
        
        if game_over:
            print(f"Game Over! Final Score: {info['score']}")
            game.reset()
        
        if game.render:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()