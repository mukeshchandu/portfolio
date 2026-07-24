"""Deep Q-Network agent for gymnasium CartPole-v1.

Implements the standard DQN recipe: an MLP Q-network, a separate target
network synced periodically, uniform experience replay, epsilon-greedy
exploration with exponential decay, and the Huber (smooth L1) loss.

Running this module trains the agent on CPU and writes a learning-curve
figure plus a small trained checkpoint into ``results/``.
"""

from __future__ import annotations

import os
import random

import matplotlib

matplotlib.use("Agg")  # headless backend, must be set before pyplot import

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import gymnasium as gym

from replay_buffer import ReplayBuffer

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")


class QNetwork(nn.Module):
    """A two-hidden-layer MLP mapping observations to per-action Q-values."""

    def __init__(self, obs_dim: int, n_actions: int, hidden: int = 128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, n_actions),
        )

    def forward(self, x):
        return self.net(x)


def moving_average(values, window: int = 50):
    values = np.asarray(values, dtype=float)
    if len(values) < window:
        window = max(1, len(values))
    kernel = np.ones(window) / window
    return np.convolve(values, kernel, mode="valid")


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def train(
    episodes: int = 400,
    gamma: float = 0.99,
    lr: float = 1e-3,
    batch_size: int = 64,
    buffer_capacity: int = 50_000,
    min_buffer: int = 1_000,
    target_sync: int = 500,
    epsilon_start: float = 1.0,
    epsilon_end: float = 0.02,
    epsilon_decay: float = 0.995,
    max_steps: int = 500,
    seed: int = 0,
):
    """Train a DQN on CartPole-v1 and return (policy_net, episode_returns)."""
    set_seed(seed)
    env = gym.make("CartPole-v1")
    obs_dim = env.observation_space.shape[0]
    n_actions = env.action_space.n

    policy_net = QNetwork(obs_dim, n_actions)
    target_net = QNetwork(obs_dim, n_actions)
    target_net.load_state_dict(policy_net.state_dict())
    target_net.eval()

    optimizer = torch.optim.Adam(policy_net.parameters(), lr=lr)
    buffer = ReplayBuffer(capacity=buffer_capacity, seed=seed)

    epsilon = epsilon_start
    global_step = 0
    episode_returns = []

    for episode in range(episodes):
        state, _ = env.reset(seed=seed + episode)
        total_reward = 0.0

        for _ in range(max_steps):
            global_step += 1
            if random.random() < epsilon:
                action = env.action_space.sample()
            else:
                with torch.no_grad():
                    q_values = policy_net(torch.as_tensor(state, dtype=torch.float32))
                    action = int(torch.argmax(q_values).item())

            next_state, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            buffer.push(state, action, reward, next_state, float(terminated))
            state = next_state
            total_reward += reward

            if len(buffer) >= min_buffer:
                _optimize(policy_net, target_net, optimizer, buffer, batch_size, gamma)
                if global_step % target_sync == 0:
                    target_net.load_state_dict(policy_net.state_dict())

            if done:
                break

        epsilon = max(epsilon_end, epsilon * epsilon_decay)
        episode_returns.append(total_reward)

        if (episode + 1) % 25 == 0:
            recent = np.mean(episode_returns[-25:])
            print(f"episode {episode + 1:4d} | epsilon {epsilon:.3f} | "
                  f"avg return (last 25) {recent:6.1f}")

    env.close()
    return policy_net, episode_returns


def _optimize(policy_net, target_net, optimizer, buffer, batch_size, gamma):
    states, actions, rewards, next_states, dones = buffer.sample(batch_size)

    states = torch.as_tensor(states)
    actions = torch.as_tensor(actions).unsqueeze(1)
    rewards = torch.as_tensor(rewards)
    next_states = torch.as_tensor(next_states)
    dones = torch.as_tensor(dones)

    q_values = policy_net(states).gather(1, actions).squeeze(1)
    with torch.no_grad():
        next_q = target_net(next_states).max(dim=1).values
        target = rewards + gamma * next_q * (1.0 - dones)

    loss = F.smooth_l1_loss(q_values, target)
    optimizer.zero_grad()
    loss.backward()
    nn.utils.clip_grad_norm_(policy_net.parameters(), 10.0)
    optimizer.step()


def plot_learning_curve(returns, path: str) -> None:
    smoothed = moving_average(returns, window=50)
    plt.figure(figsize=(8, 5))
    plt.plot(returns, color="#c7d0e0", linewidth=0.8, label="episode return")
    offset = len(returns) - len(smoothed)
    plt.plot(
        range(offset, len(returns)),
        smoothed,
        color="#1f5fbf",
        linewidth=2.0,
        label="50-episode moving average",
    )
    plt.title("DQN on CartPole-v1: episode return")
    plt.xlabel("episode")
    plt.ylabel("return")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    policy_net, returns = train()

    last50 = returns[-50:]
    avg_return = float(np.mean(last50))
    best_return = float(np.max(returns))

    curve_path = os.path.join(RESULTS_DIR, "cartpole_learning_curve.png")
    model_path = os.path.join(RESULTS_DIR, "cartpole_dqn.pt")
    plot_learning_curve(returns, curve_path)
    torch.save(policy_net.state_dict(), model_path)

    print(f"episodes trained       : {len(returns)}")
    print(f"avg return (last 50)   : {avg_return:.1f}")
    print(f"best return            : {best_return:.1f}")

    return {
        "episodes": len(returns),
        "avg_return_last50": avg_return,
        "best_return": best_return,
    }


if __name__ == "__main__":
    main()
