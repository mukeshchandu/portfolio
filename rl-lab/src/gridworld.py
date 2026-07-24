"""A small deterministic GridWorld environment implemented in plain NumPy.

The agent starts in the top-left corner and must reach a goal cell while
avoiding pit cells. Every step costs a small penalty so the agent is
encouraged to find the shortest safe path.
"""

from __future__ import annotations

import numpy as np

# Action encoding.
UP, RIGHT, DOWN, LEFT = 0, 1, 2, 3
ACTIONS = (UP, RIGHT, DOWN, LEFT)
ACTION_DELTAS = {
    UP: (-1, 0),
    RIGHT: (0, 1),
    DOWN: (1, 0),
    LEFT: (0, -1),
}
ACTION_ARROWS = {UP: "^", RIGHT: ">", DOWN: "v", LEFT: "<"}


class GridWorld:
    """A grid with a start, a goal, and pit cells.

    Rewards:
        goal cell      -> ``goal_reward``
        pit cell       -> ``pit_reward`` (episode ends)
        every step     -> ``step_penalty``
    """

    def __init__(
        self,
        rows: int = 5,
        cols: int = 5,
        start=(0, 0),
        goal=(4, 4),
        pits=((1, 1), (2, 3), (3, 1)),
        goal_reward: float = 1.0,
        pit_reward: float = -1.0,
        step_penalty: float = -0.04,
        max_steps: int = 100,
    ):
        self.rows = rows
        self.cols = cols
        self.start = tuple(start)
        self.goal = tuple(goal)
        self.pits = {tuple(p) for p in pits}
        self.goal_reward = goal_reward
        self.pit_reward = pit_reward
        self.step_penalty = step_penalty
        self.max_steps = max_steps

        self.n_states = rows * cols
        self.n_actions = len(ACTIONS)
        self._validate()
        self.reset()

    def _validate(self) -> None:
        for cell in (self.start, self.goal, *self.pits):
            r, c = cell
            if not (0 <= r < self.rows and 0 <= c < self.cols):
                raise ValueError(f"cell {cell} is outside the grid")
        if self.start in self.pits or self.start == self.goal:
            raise ValueError("start must be a free, non-goal cell")
        if self.goal in self.pits:
            raise ValueError("goal cannot also be a pit")

    def state_to_index(self, state) -> int:
        r, c = state
        return r * self.cols + c

    def index_to_state(self, index: int):
        return divmod(index, self.cols)

    def reset(self) -> int:
        """Reset the agent to the start cell and return the state index."""
        self.agent = self.start
        self.steps = 0
        return self.state_to_index(self.agent)

    def step(self, action: int):
        """Apply ``action`` and return ``(state_index, reward, done, info)``."""
        if action not in ACTION_DELTAS:
            raise ValueError(f"invalid action: {action}")

        self.steps += 1
        dr, dc = ACTION_DELTAS[action]
        r, c = self.agent
        # Moving into a wall keeps the agent in place.
        nr = min(max(r + dr, 0), self.rows - 1)
        nc = min(max(c + dc, 0), self.cols - 1)
        self.agent = (nr, nc)

        if self.agent == self.goal:
            reward, done = self.goal_reward, True
        elif self.agent in self.pits:
            reward, done = self.pit_reward, True
        else:
            reward, done = self.step_penalty, False

        if self.steps >= self.max_steps:
            done = True

        info = {"steps": self.steps, "position": self.agent}
        return self.state_to_index(self.agent), reward, done, info

    def greedy_policy(self, q_table: np.ndarray) -> np.ndarray:
        """Return the greedy action for every state as a ``(rows, cols)`` array."""
        policy = np.argmax(q_table, axis=1)
        return policy.reshape(self.rows, self.cols)
