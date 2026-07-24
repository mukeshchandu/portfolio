"""Modified Nodal Analysis (MNA) engine.

This module builds and solves the MNA system for three kinds of analysis:

* DC operating point   - capacitors are open circuits, inductors are shorts.
* Transient            - capacitors and inductors are replaced by Backward
                         Euler companion models (a conductance in parallel
                         with a current source) and stepped forward in time.
* AC frequency sweep   - a small-signal phasor solve at each frequency using
                         complex admittances for reactive elements.

For a circuit with N non-ground nodes and M voltage sources the DC/transient
unknown vector is [v_1 .. v_N, i_V1 .. i_VM]: the node voltages followed by
the current flowing through each independent voltage source.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List

import numpy as np

from .netlist import Circuit


@dataclass
class DCResult:
    node_voltages: Dict[str, float]
    source_currents: Dict[str, float]

    def v(self, node: str) -> float:
        if node == "0":
            return 0.0
        return self.node_voltages[node]


@dataclass
class TransientResult:
    time: np.ndarray
    node_voltages: Dict[str, np.ndarray]

    def v(self, node: str) -> np.ndarray:
        if node == "0":
            return np.zeros_like(self.time)
        return self.node_voltages[node]


@dataclass
class ACResult:
    frequency: np.ndarray
    node_voltages: Dict[str, np.ndarray]  # complex phasors per node

    def v(self, node: str) -> np.ndarray:
        if node == "0":
            return np.zeros_like(self.frequency, dtype=complex)
        return self.node_voltages[node]


def _stamp_conductance(matrix, a, b, g):
    """Stamp a conductance g between nodes a and b (None means ground)."""
    if a is not None:
        matrix[a, a] += g
    if b is not None:
        matrix[b, b] += g
    if a is not None and b is not None:
        matrix[a, b] -= g
        matrix[b, a] -= g


def _stamp_current(rhs, a, b, current):
    """Stamp an independent current source flowing from node a to node b."""
    if a is not None:
        rhs[a] -= current
    if b is not None:
        rhs[b] += current


def dc_operating_point(circuit: Circuit) -> DCResult:
    """Solve the DC operating point.

    Capacitors are treated as open circuits (no stamp). Inductors are treated
    as ideal 0 V voltage sources (shorts) so their branch current becomes an
    explicit unknown.
    """
    n = circuit.num_nodes

    # Every V source and every inductor contributes a current unknown at DC.
    vsource_like = [c for c in circuit.components if c.kind in ("V", "L")]
    m = len(vsource_like)
    size = n + m

    a_matrix = np.zeros((size, size))
    rhs = np.zeros(size)

    for comp in circuit.components:
        p = circuit.index_of(comp.node_p)
        q = circuit.index_of(comp.node_n)
        if comp.kind == "R":
            _stamp_conductance(a_matrix, p, q, 1.0 / comp.value)
        elif comp.kind == "I":
            _stamp_current(rhs, p, q, comp.value)
        # C is an open circuit at DC: nothing to stamp.

    for k, comp in enumerate(vsource_like):
        row = n + k
        p = circuit.index_of(comp.node_p)
        q = circuit.index_of(comp.node_n)
        if p is not None:
            a_matrix[row, p] += 1.0
            a_matrix[p, row] += 1.0
        if q is not None:
            a_matrix[row, q] -= 1.0
            a_matrix[q, row] -= 1.0
        # Inductor short = 0 V; voltage source = its DC value.
        rhs[row] = 0.0 if comp.kind == "L" else comp.value

    solution = np.linalg.solve(a_matrix, rhs)

    node_voltages = {name: float(solution[i]) for name, i in circuit.node_index.items()}
    source_currents = {
        comp.name: float(solution[n + k]) for k, comp in enumerate(vsource_like)
    }
    return DCResult(node_voltages=node_voltages, source_currents=source_currents)


def _source_value(comp, t: float) -> float:
    """Instantaneous value of a source at time t."""
    if comp.source_type == "SIN":
        phase = math.radians(comp.phase_deg)
        return comp.offset + comp.amplitude * math.sin(
            2.0 * math.pi * comp.frequency * t + phase
        )
    return comp.value


def _initial_solve(circuit, caps, inds, cap_v, ind_i, t):
    """Solve node voltages at time t given fixed reactive-element state.

    Capacitors are held at their initial voltage (modelled as ideal voltage
    sources) and inductors at their initial current (modelled as ideal current
    sources). This yields a consistent set of node voltages for the t = 0
    sample of a transient run.
    """
    n = circuit.num_nodes
    vsources = circuit.voltage_sources
    extra = vsources + caps  # capacitors add a current unknown here.
    size = n + len(extra)

    a_matrix = np.zeros((size, size))
    rhs = np.zeros(size)

    for comp in circuit.components:
        p = circuit.index_of(comp.node_p)
        q = circuit.index_of(comp.node_n)
        if comp.kind == "R":
            _stamp_conductance(a_matrix, p, q, 1.0 / comp.value)
        elif comp.kind == "I":
            _stamp_current(rhs, p, q, _source_value(comp, t))

    for comp in inds:
        p = circuit.index_of(comp.node_p)
        q = circuit.index_of(comp.node_n)
        _stamp_current(rhs, p, q, ind_i[comp.name])

    for k, comp in enumerate(extra):
        row = n + k
        p = circuit.index_of(comp.node_p)
        q = circuit.index_of(comp.node_n)
        if p is not None:
            a_matrix[row, p] += 1.0
            a_matrix[p, row] += 1.0
        if q is not None:
            a_matrix[row, q] -= 1.0
            a_matrix[q, row] -= 1.0
        if comp.kind == "V":
            rhs[row] = _source_value(comp, t)
        else:  # capacitor held at its initial voltage
            rhs[row] = cap_v[comp.name]

    solution = np.linalg.solve(a_matrix, rhs)
    return solution[:n]


def transient_analysis(
    circuit: Circuit, t_step: float, t_stop: float, zero_ic: bool = True
) -> TransientResult:
    """Run a transient analysis with the Backward Euler method.

    Reactive elements use companion models updated each step:

    * Capacitor: conductance g = C/h in parallel with a current source that
      remembers the previous capacitor voltage.
    * Inductor: conductance g = h/L in parallel with a current source that
      remembers the previous inductor current.

    When ``zero_ic`` is True (the default) every capacitor starts uncharged
    and every inductor starts with zero current, which produces the classic
    step response. When False the DC operating point is used as the initial
    state instead.
    """
    n = circuit.num_nodes
    vsources = circuit.voltage_sources
    m = len(vsources)
    size = n + m

    steps = int(round(t_stop / t_step))
    time = np.linspace(0.0, steps * t_step, steps + 1)

    # State histories.
    node_history = {name: np.zeros(steps + 1) for name in circuit.node_index}

    caps = [c for c in circuit.components if c.kind == "C"]
    inds = [c for c in circuit.components if c.kind == "L"]

    # Capacitor state: voltage across it. Inductor state: current through it.
    if zero_ic:
        cap_v = {c.name: 0.0 for c in caps}
        ind_i = {c.name: 0.0 for c in inds}
    else:
        dc = dc_operating_point(circuit)
        cap_v = {c.name: dc.v(c.node_p) - dc.v(c.node_n) for c in caps}
        ind_i = {c.name: dc.source_currents.get(c.name, 0.0) for c in inds}

    # Record the consistent t = 0 node voltages for the given initial state.
    v0 = _initial_solve(circuit, caps, inds, cap_v, ind_i, 0.0)
    for name, i in circuit.node_index.items():
        node_history[name][0] = v0[i]

    for step in range(1, steps + 1):
        t = time[step]
        a_matrix = np.zeros((size, size))
        rhs = np.zeros(size)

        # Static elements.
        for comp in circuit.components:
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            if comp.kind == "R":
                _stamp_conductance(a_matrix, p, q, 1.0 / comp.value)
            elif comp.kind == "I":
                _stamp_current(rhs, p, q, _source_value(comp, t))

        # Capacitor companion models.
        for comp in caps:
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            g = comp.value / t_step
            i_eq = g * cap_v[comp.name]
            _stamp_conductance(a_matrix, p, q, g)
            # Current source injects charge to hold the previous voltage.
            _stamp_current(rhs, q, p, i_eq)

        # Inductor companion models.
        for comp in inds:
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            g = t_step / comp.value
            i_eq = ind_i[comp.name]
            _stamp_conductance(a_matrix, p, q, g)
            _stamp_current(rhs, p, q, i_eq)

        # Independent voltage sources.
        for k, comp in enumerate(vsources):
            row = n + k
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            if p is not None:
                a_matrix[row, p] += 1.0
                a_matrix[p, row] += 1.0
            if q is not None:
                a_matrix[row, q] -= 1.0
                a_matrix[q, row] -= 1.0
            rhs[row] = _source_value(comp, t)

        solution = np.linalg.solve(a_matrix, rhs)
        v_now = solution[:n]

        for name, i in circuit.node_index.items():
            node_history[name][step] = v_now[i]

        # Update reactive state for the next step.
        for comp in caps:
            vp = 0.0 if circuit.index_of(comp.node_p) is None else v_now[circuit.index_of(comp.node_p)]
            vq = 0.0 if circuit.index_of(comp.node_n) is None else v_now[circuit.index_of(comp.node_n)]
            cap_v[comp.name] = vp - vq
        for comp in inds:
            vp = 0.0 if circuit.index_of(comp.node_p) is None else v_now[circuit.index_of(comp.node_p)]
            vq = 0.0 if circuit.index_of(comp.node_n) is None else v_now[circuit.index_of(comp.node_n)]
            g = t_step / comp.value
            ind_i[comp.name] = g * (vp - vq) + ind_i[comp.name]

        prev_v = v_now

    return TransientResult(time=time, node_voltages=node_history)


def ac_sweep(circuit: Circuit, f_start: float, f_stop: float, points: int) -> ACResult:
    """Small-signal AC sweep over a logarithmic frequency range.

    Each independent voltage source drives with unit amplitude (its AC
    magnitude is taken as its offset + amplitude, defaulting to 1 V when the
    source has no explicit amplitude). Reactive elements use complex
    admittances: Yc = jwC and Yl = 1/(jwL).
    """
    n = circuit.num_nodes
    vsources = circuit.voltage_sources
    m = len(vsources)
    size = n + m

    freqs = np.logspace(math.log10(f_start), math.log10(f_stop), points)
    node_out = {name: np.zeros(points, dtype=complex) for name in circuit.node_index}

    for fi, f in enumerate(freqs):
        w = 2.0 * math.pi * f
        a_matrix = np.zeros((size, size), dtype=complex)
        rhs = np.zeros(size, dtype=complex)

        for comp in circuit.components:
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            if comp.kind == "R":
                _stamp_conductance(a_matrix, p, q, 1.0 / comp.value)
            elif comp.kind == "C":
                _stamp_conductance(a_matrix, p, q, 1j * w * comp.value)
            elif comp.kind == "L":
                _stamp_conductance(a_matrix, p, q, 1.0 / (1j * w * comp.value))
            elif comp.kind == "I":
                _stamp_current(rhs, p, q, comp.value)

        for k, comp in enumerate(vsources):
            row = n + k
            p = circuit.index_of(comp.node_p)
            q = circuit.index_of(comp.node_n)
            if p is not None:
                a_matrix[row, p] += 1.0
                a_matrix[p, row] += 1.0
            if q is not None:
                a_matrix[row, q] -= 1.0
                a_matrix[q, row] -= 1.0
            drive = comp.amplitude if comp.source_type == "SIN" else comp.value
            if drive == 0.0:
                drive = 1.0
            rhs[row] = drive

        solution = np.linalg.solve(a_matrix, rhs)
        for name, i in circuit.node_index.items():
            node_out[name][fi] = solution[i]

    return ACResult(frequency=freqs, node_voltages=node_out)
