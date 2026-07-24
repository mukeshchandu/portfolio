"""Tabular Q-learning on the custom GridWorld environment.

Running this module trains an agent with epsilon-greedy exploration and a
decaying exploration rate, then writes two figures and a metrics summary
into ``results/``.
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")  # headless backend, must be set before pyplot import

import matplotlib.pyplot as plt
import numpy as np

from gridworld import ACTION_ARROWS, GridWorld

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")


def moving_average(values, window: int = 100):
    values = np.asarray(values, dtype=float)
    if len(values) < window:
        window = max(1, len(values))
    kernel = np.ones(window) / window
    return np.convolve(values, kernel, mode="valid")


def train(
    env: GridWorld,
    episodes: int = 1500,
    alpha: float = 0.1,
    gamma: float = 0.99,
    epsilon_start: float = 1.0,
    epsilon_end: float = 0.05,
    epsilon_decay: float = 0.995,
    seed: int = 0,
):
    """Train tabular Q-learning and return the Q-table plus per-episode logs."""
    rng = np.random.default_rng(seed)
    q_table = np.zeros((env.n_states, env.n_actions))
    epsilon = epsilon_start

    rewards_per_episode = []
    steps_per_episode = []

    for _ in range(episodes):
        state = env.reset()
        done = False
        total_reward = 0.0

        while not done:
            if rng.random() < epsilon:
                action = int(rng.integers(env.n_actions))
            else:
                action = int(np.argmax(q_table[state]))

            next_state, reward, done, _ = env.step(action)
            best_next = np.max(q_table[next_state])
            td_target = reward + (0.0 if done else gamma * best_next)
            q_table[state, action] += alpha * (td_target - q_table[state, action])

            state = next_state
            total_reward += reward

        rewards_per_episode.append(total_reward)
        steps_per_episode.append(env.steps)
        epsilon = max(epsilon_end, epsilon * epsilon_decay)

    return q_table, rewards_per_episode, steps_per_episode


def plot_learning_curve(rewards, path: str) -> None:
    smoothed = moving_average(rewards, window=100)
    plt.figure(figsize=(8, 5))
    plt.plot(rewards, color="#c7d0e0", linewidth=0.8, label="reward per episode")
    offset = len(rewards) - len(smoothed)
    plt.plot(
        range(offset, len(rewards)),
        smoothed,
        color="#1f5fbf",
        linewidth=2.0,
        label="100-episode moving average",
    )
    plt.title("GridWorld Q-learning: reward per episode")
    plt.xlabel("episode")
    plt.ylabel("total reward")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def plot_policy(env: GridWorld, q_table: np.ndarray, path: str) -> None:
    policy = env.greedy_policy(q_table)
    values = np.max(q_table, axis=1).reshape(env.rows, env.cols)

    fig, ax = plt.subplots(figsize=(6, 6))
    im = ax.imshow(values, cmap="viridis")
    fig.colorbar(im, ax=ax, label="max Q-value (state value)")

    for r in range(env.rows):
        for c in range(env.cols):
            cell = (r, c)
            if cell == env.goal:
                ax.text(c, r, "G", ha="center", va="center",
                        color="white", fontsize=16, fontweight="bold")
            elif cell in env.pits:
                ax.text(c, r, "X", ha="center", va="center",
                        color="red", fontsize=16, fontweight="bold")
            else:
                dr, dc = {0: (-0.3, 0), 1: (0, 0.3), 2: (0.3, 0), 3: (0, -0.3)}[policy[r, c]]
                ax.arrow(c, r, dc, dr, head_width=0.15, head_length=0.15,
                         fc="white", ec="white")
            if cell == env.start:
                ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1,
                                           fill=False, edgecolor="orange", lw=3))

    ax.set_xticks(range(env.cols))
    ax.set_yticks(range(env.rows))
    ax.set_title("Learned greedy policy (arrows) and state values")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def rollout_optimal(env: GridWorld, q_table: np.ndarray):
    """Follow the greedy policy from the start; return (steps, reward, reached)."""
    state = env.reset()
    done = False
    total_reward = 0.0
    while not done:
        action = int(np.argmax(q_table[state]))
        state, reward, done, info = env.step(action)
        total_reward += reward
    return env.steps, total_reward, info["position"] == env.goal


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    env = GridWorld()
    q_table, rewards, steps = train(env)

    last100 = rewards[-100:]
    avg_reward = float(np.mean(last100))
    avg_steps = float(np.mean(steps[-100:]))
    opt_steps, opt_reward, reached = rollout_optimal(env, q_table)

    curve_path = os.path.join(RESULTS_DIR, "gridworld_learning_curve.png")
    policy_path = os.path.join(RESULTS_DIR, "gridworld_policy.png")
    plot_learning_curve(rewards, curve_path)
    plot_policy(env, q_table, policy_path)

    print(f"episodes trained          : {len(rewards)}")
    print(f"avg reward (last 100)     : {avg_reward:.3f}")
    print(f"avg steps  (last 100)     : {avg_steps:.2f}")
    print(f"greedy rollout steps      : {opt_steps}")
    print(f"greedy rollout reward     : {opt_reward:.3f}")
    print(f"greedy rollout reached goal: {reached}")

    return {
        "episodes": len(rewards),
        "avg_reward_last100": avg_reward,
        "avg_steps_last100": avg_steps,
        "greedy_steps": opt_steps,
        "greedy_reward": opt_reward,
        "reached_goal": reached,
    }


if __name__ == "__main__":
    main()
