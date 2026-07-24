"""Netlist parsing and circuit representation.

A netlist is a plain text description of a circuit. Each non-comment line
describes one component. The first token is the component name, whose first
letter selects the device type:

    R   resistor           Rname  n+  n-  value
    C   capacitor          Cname  n+  n-  value
    L   inductor           Lname  n+  n-  value
    V   voltage source     Vname  n+  n-  DC  value
                           Vname  n+  n-  SIN offset amplitude frequency [phase_deg]
    I   current source     Iname  n+  n-  DC  value

Node 0 is always ground. Node names are arbitrary strings (numbers or words).
Lines beginning with '*' or '#' are comments; inline comments after ';' are
stripped. Blank lines are ignored. Values accept SI suffixes (see _to_float).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# SI engineering suffixes accepted in component values.
_SI_SUFFIX = {
    "t": 1e12,
    "g": 1e9,
    "meg": 1e6,
    "k": 1e3,
    "m": 1e-3,
    "u": 1e-6,
    "n": 1e-9,
    "p": 1e-12,
    "f": 1e-15,
}


def _to_float(token: str) -> float:
    """Convert a value token to a float, honouring SI suffixes like 1k, 4.7u."""
    text = token.strip().lower()
    try:
        return float(text)
    except ValueError:
        pass
    # Longest suffix first so 'meg' is matched before 'm'.
    for suffix in sorted(_SI_SUFFIX, key=len, reverse=True):
        if text.endswith(suffix):
            number = text[: -len(suffix)]
            try:
                return float(number) * _SI_SUFFIX[suffix]
            except ValueError:
                break
    raise ValueError("Cannot parse numeric value: %r" % token)


@dataclass
class Component:
    """A single circuit element parsed from one netlist line."""

    name: str
    kind: str  # one of R, C, L, V, I
    node_p: str
    node_n: str
    value: float = 0.0
    # Source description. source_type is 'DC' or 'SIN'. For SIN sources the
    # offset, amplitude, frequency and phase are populated.
    source_type: str = "DC"
    offset: float = 0.0
    amplitude: float = 0.0
    frequency: float = 0.0
    phase_deg: float = 0.0


@dataclass
class Circuit:
    """A parsed circuit: a list of components and a stable node ordering."""

    components: List[Component] = field(default_factory=list)
    # Mapping from node name to matrix index. Ground (node 0) is not stored
    # here because it is the voltage reference and has no MNA unknown.
    node_index: Dict[str, int] = field(default_factory=dict)

    @property
    def num_nodes(self) -> int:
        """Number of non-ground nodes (size of the conductance block)."""
        return len(self.node_index)

    @property
    def voltage_sources(self) -> List[Component]:
        return [c for c in self.components if c.kind == "V"]

    def index_of(self, node: str) -> Optional[int]:
        """Return the MNA row for a node, or None for ground."""
        if node == "0":
            return None
        return self.node_index[node]


def _register_node(circuit: Circuit, node: str) -> None:
    if node == "0":
        return
    if node not in circuit.node_index:
        circuit.node_index[node] = len(circuit.node_index)


def parse_netlist(text: str) -> Circuit:
    """Parse netlist text into a Circuit."""
    circuit = Circuit()
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line[0] in "*#":
            continue
        # Strip inline comments.
        if ";" in line:
            line = line.split(";", 1)[0].strip()
        if not line:
            continue
        tokens = line.split()
        name = tokens[0]
        kind = name[0].upper()
        if kind not in "RCLVI":
            raise ValueError("Unknown component type in line: %r" % raw_line)

        node_p, node_n = tokens[1], tokens[2]
        _register_node(circuit, node_p)
        _register_node(circuit, node_n)

        component = Component(name=name, kind=kind, node_p=node_p, node_n=node_n)

        if kind in "RCL":
            component.value = _to_float(tokens[3])
        elif kind in "VI":
            spec = tokens[3].upper()
            if spec == "SIN":
                component.source_type = "SIN"
                component.offset = _to_float(tokens[4])
                component.amplitude = _to_float(tokens[5])
                component.frequency = _to_float(tokens[6])
                if len(tokens) > 7:
                    component.phase_deg = _to_float(tokens[7])
                # DC value of a sine source is its offset (used for operating point).
                component.value = component.offset
            elif spec == "DC":
                component.source_type = "DC"
                component.value = _to_float(tokens[4])
            else:
                # Bare numeric value, e.g. "V1 1 0 5".
                component.source_type = "DC"
                component.value = _to_float(tokens[3])

        circuit.components.append(component)

    return circuit


def load_netlist(path: str) -> Circuit:
    """Read a netlist file from disk and parse it."""
    with open(path, "r") as handle:
        return parse_netlist(handle.read())
