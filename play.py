import torch
import numpy as np
from snaki import SnakeGame
from brain import brain

def get_action(state, model):
    state_tensor = torch.tensor(state, dtype=torch.float32)
    prediction = model(state_tensor)
    move = torch.argmax(prediction).item()
    action = [0, 0, 0]
    action[move] = 1
    return action

def play():
    game = SnakeGame(render=True)
    model = brain(11, 256, 3)
    model.load_model("model/best_model.pth")

    total_score = 0
    num_games = 1  

    for i in range(num_games):
        print(f"\n🕹️ Playing Game {i+1}...")
        game.reset()
        score = 0

        while True:
            state = game.get_state()
            action = get_action(state, model)
            _, reward, done, info = game.play_step(action)
            score += reward

            if done:
                print(f"🏁 Game {i+1} Over. Score: {info['score']}")
                total_score += info['score']
                break

    avg_score = total_score / num_games
    print(f"\n🔥 Played {num_games} games. Average Score: {avg_score:.2f}")

if __name__ == '__main__':
    play()
