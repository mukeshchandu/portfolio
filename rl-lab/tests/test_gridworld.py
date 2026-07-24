"""Tests for the GridWorld environment and the replay buffer."""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gridworld import DOWN, RIGHT, UP, GridWorld  # noqa: E402
from replay_buffer import ReplayBuffer  # noqa: E402


def test_reset_returns_start_index():
    env = GridWorld()
    state = env.reset()
    assert state == env.state_to_index(env.start)
    assert 0 <= state < env.n_states


def test_step_returns_valid_shapes_and_bounds():
    env = GridWorld()
    env.reset()
    state, reward, done, info = env.step(RIGHT)
    assert isinstance(state, int)
    assert 0 <= state < env.n_states
    assert isinstance(reward, float)
    assert isinstance(done, bool)
    assert "steps" in info and "position" in info


def test_wall_keeps_agent_in_place():
    env = GridWorld(start=(0, 0))
    env.reset()
    # Moving up from the top row is a wall bump; position must not change.
    state, reward, done, _ = env.step(UP)
    assert env.index_to_state(state) == (0, 0)
    assert reward == env.step_penalty
    assert done is False


def test_goal_gives_positive_reward_and_terminates():
    env = GridWorld(rows=3, cols=3, start=(0, 0), goal=(0, 1), pits=())
    env.reset()
    state, reward, done, _ = env.step(RIGHT)
    assert env.index_to_state(state) == (0, 1)
    assert reward == env.goal_reward
    assert done is True


def test_pit_gives_negative_reward_and_terminates():
    env = GridWorld(rows=3, cols=3, start=(0, 0), goal=(2, 2), pits=((1, 0),))
    env.reset()
    state, reward, done, _ = env.step(DOWN)
    assert env.index_to_state(state) == (1, 0)
    assert reward == env.pit_reward
    assert done is True


def test_step_penalty_is_negative_on_normal_move():
    env = GridWorld()
    env.reset()
    _, reward, _, _ = env.step(RIGHT)
    assert reward < 0


def test_replay_buffer_sample_shapes():
    obs_dim = 4
    buffer = ReplayBuffer(capacity=100, seed=1)
    for i in range(50):
        state = np.random.rand(obs_dim)
        next_state = np.random.rand(obs_dim)
        buffer.push(state, i % 2, 1.0, next_state, False)

    batch_size = 16
    states, actions, rewards, next_states, dones = buffer.sample(batch_size)
    assert states.shape == (batch_size, obs_dim)
    assert next_states.shape == (batch_size, obs_dim)
    assert actions.shape == (batch_size,)
    assert rewards.shape == (batch_size,)
    assert dones.shape == (batch_size,)
    assert actions.dtype == np.int64
    assert states.dtype == np.float32


def test_replay_buffer_capacity_is_bounded():
    buffer = ReplayBuffer(capacity=10, seed=1)
    for i in range(25):
        buffer.push([0.0], 0, 0.0, [0.0], False)
    assert len(buffer) == 10
