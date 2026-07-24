"""A fixed-size experience replay buffer for off-policy learning."""

from __future__ import annotations

import random
from collections import deque

import numpy as np


class ReplayBuffer:
    """Stores transitions and samples uniform random mini-batches."""

    def __init__(self, capacity: int = 50_000, seed: int = 0):
        self.buffer = deque(maxlen=capacity)
        self._rng = random.Random(seed)

    def push(self, state, action, reward, next_state, done) -> None:
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size: int):
        """Return a batch as five NumPy arrays.

        Shapes: states/next_states ``(batch, obs_dim)``; actions/rewards/dones
        each ``(batch,)``.
        """
        batch = self._rng.sample(self.buffer, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)
        return (
            np.array(states, dtype=np.float32),
            np.array(actions, dtype=np.int64),
            np.array(rewards, dtype=np.float32),
            np.array(next_states, dtype=np.float32),
            np.array(dones, dtype=np.float32),
        )

    def __len__(self) -> int:
        return len(self.buffer)
