# Results

All numbers below come from real training runs on a CPU-only macOS machine
with a fixed random seed. Re-running the scripts reproduces them closely.

## Tabular Q-learning (GridWorld)

- Grid: 5x5, start (0,0), goal (4,4), three pit cells, step penalty -0.04.
- Episodes trained: 1500
- Average reward over the last 100 episodes: 0.649
- Average steps to finish over the last 100 episodes: 8.28
- Greedy rollout from start: 8 steps, reward 0.720, reached the goal: yes

The greedy path length of 8 matches the shortest possible route around the
pits, so the agent converged to the optimal policy.

![GridWorld learning curve](gridworld_learning_curve.png)

![GridWorld learned policy](gridworld_policy.png)

## Deep Q-Network (CartPole-v1)

- Episodes trained: 400
- Average return over the last 50 episodes: 193.8
- Best single-episode return: 429.0

Return climbs from around 20 (random behaviour) to roughly 200 as epsilon
decays, which is the expected DQN learning signature on CartPole.

![CartPole learning curve](cartpole_learning_curve.png)
