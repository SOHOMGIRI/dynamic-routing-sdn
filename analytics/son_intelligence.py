#!/usr/bin/env python3
"""
Dynamic Routing Optimization in SDN (AR-SDN + SON + SOM-RL)
Component: Autonomic Intelligence Module (Kohonen SOM + Compact Q-Learning RL-Alpha)
Authors: Sohom Giri | Bratin Roy | Bisal Mondal

Description:
    Implements two lightweight, sub-millisecond computational intelligence engines
    integrated into both the Ryu SON control plane and the Streamlit NOC UI:

    1. Kohonen Self-Organizing Map (SOM, 4x4 Competitive Grid):
       - Unsupervised 2D topographic neural grid trained on 4D link telemetry:
         [utilization_ratio, normalized_latency, congestion_gradient, anomaly_rate]
       - Clusters fabric links & global network state into 4 interpretable health regimes:
         0: Optimal Free-Flow
         1: Balanced Active Load
         2: Imminent Micro-Burst (Pre-congestion warning)
         3: Critical Saturation / Fault / Security Anomaly
       - Exposes quantized U-Matrix / Neuron weight distance maps for live visualization.

    2. Compact Contextual Q-Learning (RL-Alpha Sensitivity Agent):
       - Unlike legacy Q-Routing (O(|V|^2 * deg) state explosion) or Deep RL / RouteNet
         (8-45 ms GPU inference stall), our RL agent learns over only 4 SOM cluster states
         and 4 discrete alpha sensitivity actions {2.0, 4.0, 6.0, 8.0}.
       - Updates in < 0.02 ms via Bellman Q-update, tuning the exponential penalty
         aggressiveness dynamically while Dijkstra guarantees 100% loop freedom.
"""

import math
import random
import time


class KohonenSOM:
    """
    Lightweight 4x4 Kohonen Self-Organizing Map (no GPU/heavy ML deps required).
    Maps 4D link telemetry vectors onto a 2D competitive neuron grid.
    """

    CLUSTER_NAMES = {
        0: "Optimal Free-Flow",
        1: "Balanced Load",
        2: "Pre-Congestion Burst",
        3: "Critical Saturation / Anomaly",
    }

    def __init__(self, rows=4, cols=4, input_dim=4, learning_rate=0.25, seed=42):
        self.rows = rows
        self.cols = cols
        self.input_dim = input_dim
        self.lr = learning_rate
        self.sigma = 1.4
        self.step_count = 0

        rng = random.Random(seed)
        # Pre-seed neurons across clean 0..1 feature spectrum so cold-start classification is immediately meaningful
        self.weights = []
        for r in range(rows):
            row_w = []
            for c in range(cols):
                base_u = (r * cols + c) / max(1, rows * cols - 1)
                w = [
                    min(1.0, max(0.0, base_u + rng.uniform(-0.06, 0.06))),
                    min(1.0, max(0.0, 0.15 + 0.75 * base_u + rng.uniform(-0.05, 0.05))),
                    min(1.0, max(0.0, (base_u ** 1.3) + rng.uniform(-0.05, 0.05))),
                    min(1.0, max(0.0, 0.05 + 0.85 * (base_u ** 2) + rng.uniform(-0.04, 0.04))),
                ]
                row_w.append(w)
            self.weights.append(row_w)

    @staticmethod
    def _sq_dist(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    def find_bmu(self, vec):
        """Returns (best_r, best_c, quantization_error)."""
        best_r, best_c, best_d = 0, 0, float("inf")
        for r in range(self.rows):
            for c in range(self.cols):
                d = self._sq_dist(vec, self.weights[r][c])
                if d < best_d:
                    best_d = d
                    best_r, best_c = r, c
        return best_r, best_c, math.sqrt(best_d)

    def train_step(self, vec):
        """Online competitive weight update around Best Matching Unit (BMU)."""
        bmu_r, bmu_c, q_err = self.find_bmu(vec)
        self.step_count += 1
        decay_lr = max(0.04, self.lr * math.exp(-self.step_count / 400.0))
        decay_sig = max(0.55, self.sigma * math.exp(-self.step_count / 400.0))
        sig2 = 2.0 * (decay_sig ** 2)

        for r in range(self.rows):
            for c in range(self.cols):
                grid_d2 = (r - bmu_r) ** 2 + (c - bmu_c) ** 2
                influence = math.exp(-grid_d2 / sig2)
                step_rate = decay_lr * influence
                w = self.weights[r][c]
                for i in range(self.input_dim):
                    w[i] = min(1.0, max(0.0, w[i] + step_rate * (vec[i] - w[i])))

        cluster_id = self._classify_neuron(bmu_r, bmu_c)
        return {
            "bmu": (bmu_r, bmu_c),
            "cluster_id": cluster_id,
            "cluster_label": self.CLUSTER_NAMES[cluster_id],
            "quantization_error": round(q_err, 4),
        }

    def _classify_neuron(self, r, c):
        """Maps 2D neuron weight magnitude into 4 health clusters."""
        w = self.weights[r][c]
        severity = 0.45 * w[0] + 0.25 * w[1] + 0.15 * w[2] + 0.15 * w[3]
        if severity < 0.28:
            return 0
        if severity < 0.52:
            return 1
        if severity < 0.74:
            return 2
        return 3

    def get_u_matrix(self):
        """Returns (4x4 severity matrix, 4x4 neuron cluster labels) for UI heatmap rendering."""
        sev_grid = []
        label_grid = []
        for r in range(self.rows):
            sev_row = []
            lbl_row = []
            for c in range(self.cols):
                w = self.weights[r][c]
                sev = round(0.45 * w[0] + 0.25 * w[1] + 0.15 * w[2] + 0.15 * w[3], 3)
                cid = self._classify_neuron(r, c)
                sev_row.append(sev)
                lbl_row.append(f"N({r},{c})<br>{self.CLUSTER_NAMES[cid]}<br>U:{w[0]:.2f} L:{w[1]:.2f}")
            sev_grid.append(sev_row)
            label_grid.append(lbl_row)
        return sev_grid, label_grid


class HybridRLAlphaAgent:
    """
    Compact Tabular Q-Learning Agent that tunes the routing penalty alpha in real time.
    - State s in {0, 1, 2, 3} (derived directly from Kohonen SOM Cluster ID)
    - Action a in [2.0, 4.0, 6.0, 8.0] (exponential penalty aggressiveness)
    Memory footprint: 4 x 4 = 16 floats (O(1) regardless of switch count).
    """

    ACTIONS = [2.0, 4.0, 6.0, 8.0]

    def __init__(self, eta=0.25, gamma=0.80, epsilon=0.10, seed=7):
        self.eta = eta
        self.gamma = gamma
        self.epsilon = epsilon
        self.rng = random.Random(seed)
        # Sensible prior Q-values favoring smooth alpha=2/4 at low load, 4/6 at burst, 8 at critical
        self.q_table = [
            [-4.0, -4.5, -6.0, -7.5],   # State 0: Free-Flow -> prefer gentle alpha=2.0 or 4.0
            [-6.5, -5.0, -5.8, -7.2],   # State 1: Balanced -> prefer alpha=4.0
            [-14.0, -8.5, -6.2, -7.0],  # State 2: Pre-Congestion -> prefer proactive alpha=6.0
            [-28.0, -16.0, -9.0, -5.8], # State 3: Critical -> prefer aggressive detour alpha=8.0
        ]
        self.last_state = 0
        self.last_action_idx = 1  # alpha = 4.0
        self.total_updates = 0
        self.reward_history = [-5.2, -5.1, -5.3, -5.0]

    def select_and_update(self, new_state, avg_rtt_ms, loss_pct, max_util_ratio):
        """Performs Bellman Q-update from previous transition and selects optimal alpha."""
        t0 = time.perf_counter()
        new_state = max(0, min(3, int(new_state)))

        # Reward penalizes high RTT, any packet drops severely, and trunk overload
        reward = -(0.55 * avg_rtt_ms + 40.0 * loss_pct + 4.0 * max(0.0, max_util_ratio - 0.75))

        old_q = self.q_table[self.last_state][self.last_action_idx]
        max_next_q = max(self.q_table[new_state])
        updated_q = old_q + self.eta * (reward + self.gamma * max_next_q - old_q)
        self.q_table[self.last_state][self.last_action_idx] = round(updated_q, 4)

        # Epsilon-greedy selection (low exploration so production routing stays stable)
        if self.rng.random() < self.epsilon:
            act_idx = self.rng.randrange(len(self.ACTIONS))
        else:
            row = self.q_table[new_state]
            act_idx = max(range(len(row)), key=lambda i: row[i])

        self.last_state = new_state
        self.last_action_idx = act_idx
        self.total_updates += 1
        self.reward_history.append(round(reward, 3))
        if len(self.reward_history) > 30:
            self.reward_history.pop(0)

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 4)
        return {
            "selected_alpha": self.ACTIONS[act_idx],
            "state": new_state,
            "reward": round(reward, 3),
            "compute_ms": elapsed_ms,
            "q_table": [list(r) for r in self.q_table],
            "total_updates": self.total_updates,
        }
