# rl-lab

A compact reinforcement learning lab with two agents built from scratch: a
tabular Q-learning agent that solves a custom GridWorld, and a Deep Q-Network
(DQN) that learns to balance CartPole. Everything runs on CPU in a couple of
minutes and produces learning curves and a policy visualization.

## Overview

I built this to keep the core ideas of value-based reinforcement learning in
one place, coded plainly rather than pulled from a framework. The GridWorld
side keeps the algorithm visible: a Q-table, a Bellman update, and an epsilon
schedule with nothing hidden. The CartPole side scales the same idea up with
a neural network, an experience replay buffer, and a target network, which are
the three pieces that make deep Q-learning stable.

Both agents train quickly, log real numbers, and save figures you can inspect.

## Features

- Custom GridWorld environment written in NumPy, no external RL dependency
- Tabular Q-learning with epsilon-greedy exploration and decaying epsilon
- Learned-policy visualization drawn as arrows over a state-value heatmap
- Deep Q-Network in PyTorch with a replay buffer and a periodically synced target network
- Huber loss and gradient clipping for stable training
- Learning-curve figures with a moving average for both agents
- A small trained CartPole checkpoint committed so the repo is self-contained
- Deterministic seeding for reproducible runs
- Test suite covering the environment reward logic and the replay buffer

## Tech stack

- Python 3.9
- PyTorch for the DQN
- Gymnasium for the CartPole environment
- NumPy for the GridWorld environment and tabular agent
- Matplotlib for the figures
- pytest for the tests

## How to run

Install the dependencies (a virtual environment is recommended):

```bash
pip install -r requirements.txt
```

Train the tabular Q-learning agent on GridWorld:

```bash
cd src
python3 q_learning.py
```

Train the DQN on CartPole:

```bash
cd src
python3 dqn.py
```

Run the tests:

```bash
python3 -m pytest tests/ -q
```

Figures and the metrics summary are written to `results/`.

## Results

Numbers below are from real CPU runs with a fixed seed and are reproducible.

### Tabular Q-learning (GridWorld)

- Episodes trained: 1500
- Average reward over the last 100 episodes: 0.649
- Average steps to finish over the last 100 episodes: 8.28
- Greedy rollout from the start: 8 steps, reached the goal

The greedy path length of 8 is the shortest route around the pits, so the
agent found the optimal policy.

![GridWorld learning curve](results/gridworld_learning_curve.png)

![GridWorld learned policy](results/gridworld_policy.png)

### Deep Q-Network (CartPole-v1)

- Episodes trained: 400
- Average return over the last 50 episodes: 193.8
- Best single-episode return: 429.0

Return rises from around 20 to roughly 200 as exploration decays, the
expected DQN learning curve on CartPole.

![CartPole learning curve](results/cartpole_learning_curve.png)

## Algorithms explained

### Q-learning

Q-learning estimates the value of taking an action in a state, written
Q(s, a). After each step the estimate moves toward a target built from the
reward received plus the discounted best value available in the next state:

```
Q(s, a) <- Q(s, a) + alpha * (r + gamma * max_a' Q(s', a') - Q(s, a))
```

Exploration uses an epsilon-greedy rule: with probability epsilon the agent
acts randomly, otherwise it takes the current best action. Epsilon starts high
and decays, so the agent explores early and exploits what it has learned later.

### Deep Q-Network

A DQN replaces the lookup table with a neural network that maps an observation
to a Q-value per action, which lets it handle continuous states like CartPole.
Three ingredients keep training stable:

- Experience replay stores past transitions and samples random mini-batches, which breaks the correlation between consecutive steps.
- A target network is a delayed copy of the Q-network used to compute the update target; syncing it only periodically stops the target from chasing a moving prediction.
- The Huber loss and gradient clipping limit the effect of large errors.

## Project structure

```
rl-lab/
  src/
    gridworld.py        custom NumPy GridWorld environment
    q_learning.py       tabular Q-learning training and plots
    replay_buffer.py    experience replay buffer
    dqn.py              DQN agent, training, and plots
  tests/
    test_gridworld.py   environment and replay buffer tests
  results/
    results.md          real metrics summary
    *.png               learning curves and policy figure
    cartpole_dqn.pt     small trained DQN checkpoint
  requirements.txt
  LICENSE
  README.md
```

## Extensions

- Add Double DQN and Dueling DQN heads to reduce value overestimation
- Swap uniform replay for prioritized experience replay
- Try a stochastic (slippery) GridWorld to test robustness
- Add SARSA alongside Q-learning to compare on-policy and off-policy learning
- Track and plot the training loss next to the return curve
