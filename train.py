import torch
import random
import numpy as np
import os
from collections import deque
from snaki import SnakeGame
from brain import brain, BrainTrainer

MAX_MEMORY = 100_000
BATCH_SIZE = 1000
LR = 0.001
SAVE_DIR = "model"

if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

class Agent:
    def __init__(self):
        self.n_games = 0
        self.epsilon = 0  
        self.gamma = 0.9 
        self.memory = deque(maxlen=MAX_MEMORY)
        self.model = brain(11, 256, 3)
        self.trainer = BrainTrainer(self.model, lr=LR, gamma=self.gamma)

    def get_action(self, state):
        self.epsilon = 80 - self.n_games
        if random.randint(0, 200) < self.epsilon:
            move = random.randint(0, 2)
            action = [0, 0, 0]
            action[move] = 1
        else:
            state0 = torch.tensor(state, dtype=torch.float32)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()
            action = [0, 0, 0]
            action[move] = 1
        return action

    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def train_long_memory(self):
        if len(self.memory) > BATCH_SIZE:
            mini_sample = random.sample(self.memory, BATCH_SIZE)
        else:
            mini_sample = self.memory

        states, actions, rewards, next_states, dones = zip(*mini_sample)
        self.trainer.train_steps(states, actions, rewards, next_states, dones)

    def train_short_memory(self, state, action, reward, next_state, done):
        self.trainer.train_steps(state, action, reward, next_state, done)


def train():
    scores = []
    agent = Agent()
    game = SnakeGame(render=False)

    max_games = 100
    consistent_threshold = 50
    consistent_window = 20

    while agent.n_games < max_games:
        state_old = game.get_state()
        action = agent.get_action(state_old)
        state_new, reward, done, info = game.play_step(action)

        agent.train_short_memory(state_old, action, reward, state_new, done)
        agent.remember(state_old, action, reward, state_new, done)

        if done:
            game.reset()
            agent.n_games += 1
            agent.train_long_memory()

            scores.append(info['score'])
            avg_score = sum(scores[-consistent_window:]) / min(len(scores), consistent_window)
            print(f"Game {agent.n_games} | Score: {info['score']} | Avg: {avg_score:.2f}")

            if info['score'] >= max(scores[-50:], default=0):
                model_path = os.path.join(SAVE_DIR, "best_model.pth")
                agent.model.save_model(model_path)

            if len(scores) >= consistent_window and avg_score >= consistent_threshold:
                print(f"Training stopped early after {agent.n_games} games. Avg score ≥ {consistent_threshold}.")
                break

    print("Training completed.")


if __name__ == '__main__':
    print("Starting training...")
    train()
    