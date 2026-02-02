# Issue 005: No Path serialization (save/load) functionality

## Summary

Path objects cannot be serialized to JSON/pickle for saving, loading, or transmission. This prevents:
- Saving paths to files for later analysis
- Transmitting paths between processes (multi-processing)
- Checkpointing path state
- Debugging (save problematic paths for investigation)

## Problem Description

Cannot serialize Path objects:

```python
path = find_path(grid, (0,0,0), (50,50,0))

# Problem: Cannot pickle
import pickle
data = pickle.dumps(path)  # TypeError: cannot pickle 'Path' object

# Problem: Cannot JSON serialize
import json
json.dumps(path.__dict__)  # Loses metadata, creates awkward format
```

Users must manually serialize:

```python
# Workaround: Manual serialization
def serialize_path(path):
    return {
        'waypoints': path.waypoints,
        'total_cost': path.total_cost,
        'computation_time_ms': path.computation_time_ms,
        'nodes_explored': path.nodes_explored
    }

def deserialize_path(data):
    # Recreate Path object
    from grid_pathfinding import Path
    return Path(
        waypoints=data['waypoints'],
        total_cost=data['total_cost'],
        computation_time_ms=data['computation_time_ms'],
        nodes_explored=data['nodes_explored']
    )
```

## Expected Behavior

Path objects should be serializable:

```python
# Pickle serialization
import pickle

path = find_path(grid, (0,0,0), (50,50,0))

# Save to file
with open('path.pkl', 'wb') as f:
    pickle.dump(path, f)

# Load from file
with open('path.pkl', 'rb') as f:
    loaded_path = pickle.load(f)

assert loaded_path.waypoints == path.waypoints

# JSON serialization
json_data = path.to_json()
loaded_path = Path.from_json(json_data)
```

## Why This Matters

1. **Debugging**: Save interesting paths for later analysis
2. **Checkpointing**: Save path state in simulation checkpoints
3. **Multi-processing**: Transmit paths between worker processes
4. **Analysis**: Export paths for offline analysis
5. **Waresim integration**: Save paths in simulation snapshots

## Acceptance Criteria

- [ ] Path objects are pickle-serializable
- [ ] Path objects are JSON-serializable (optional, via `to_json()`)
- [ ] `Path.to_dict()` method returns serializable dict
- [ ] `Path.from_dict(data)` class method reconstructs Path
- [ ] Documented in Path class API
- [ ] Example in README showing serialization

## Suggested Implementation

```python
# grid_pathfinding/path.py

class Path:
    def __init__(self, waypoints, total_cost, computation_time_ms, nodes_explored):
        self.waypoints = waypoints
        self.total_cost = total_cost
        self.computation_time_ms = computation_time_ms
        self.nodes_explored = nodes_explored

    def to_dict(self):
        """
        Convert path to serializable dictionary.

        Returns:
            Dict with path data suitable for JSON serialization

        Example:
            >>> path = find_path(grid, (0,0,0), (10,10,0))
            >>> data = path.to_dict()
            >>> import json
            >>> json.dumps(data)
            '{"waypoints": [[0,0,0], [1,0,0], ...], "total_cost": 10.0, ...}'
        """
        return {
            'waypoints': [list(pos) for pos in self.waypoints],
            'total_cost': self.total_cost,
            'computation_time_ms': self.computation_time_ms,
            'nodes_explored': self.nodes_explored
        }

    @classmethod
    def from_dict(cls, data):
        """
        Reconstruct Path from dictionary.

        Args:
            data: Dictionary created by to_dict()

        Returns:
            Path object

        Example:
            >>> data = {'waypoints': [[0,0,0], [1,0,0]], 'total_cost': 10.0, ...}
            >>> path = Path.from_dict(data)
        """
        waypoints = [tuple(pos) for pos in data['waypoints']]

        return cls(
            waypoints=waypoints,
            total_cost=data['total_cost'],
            computation_time_ms=data['computation_time_ms'],
            nodes_explored=data['nodes_explored']
        )

    def to_json(self):
        """
        Convert path to JSON string.

        Returns:
            JSON string representation

        Example:
            >>> path = find_path(grid, (0,0,0), (10,10,0))
            >>> json_str = path.to_json()
            >>> loaded = Path.from_json(json_str)
        """
        import json
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, json_str):
        """
        Reconstruct Path from JSON string.

        Args:
            json_str: JSON string from to_json()

        Returns:
            Path object
        """
        import json
        data = json.loads(json_str)
        return cls.from_dict(data)

    # Pickle support (automatic if __getstate__ is defined)
    def __getstate__(self):
        """Support pickle serialization"""
        return self.to_dict()

    def __setstate__(self, state):
        """Support pickle deserialization"""
        self.__init__(
            waypoints=[tuple(pos) for pos in state['waypoints']],
            total_cost=state['total_cost'],
            computation_time_ms=state['computation_time_ms'],
            nodes_explored=state['nodes_explored']
        )
```

## Usage Examples

### Debugging/Analysis

```python
# Save interesting paths for analysis
interesting_paths = []

for agent in agents:
    path = find_path(grid, agent.start, agent.goal)
    if path.computation_time_ms > 100:  # Slow pathfinding
        interesting_paths.append(path)

# Save to file
import json
with open('slow_paths.json', 'w') as f:
    json.dump([p.to_dict() for p in interesting_paths], f)

# Load and analyze later
with open('slow_paths.json', 'r') as f:
    data = json.load(f)
    paths = [Path.from_dict(d) for d in data]
```

### Checkpointing

```python
# Waresim simulation checkpoint
class SimulationCheckpoint:
    def __init__(self, simulation):
        self.simulation = simulation

    def save(self, filepath):
        """Save simulation state including paths"""
        state = {
            'agents': [
                {
                    'id': agent.id,
                    'position': agent.position,
                    'path': agent.current_path.to_dict()  # ✅ Serialize path
                }
                for agent in self.simulation.agents
            ],
            'timestamp': self.simulation.clock.now()
        }

        with open(filepath, 'w') as f:
            json.dump(state, f)

    @classmethod
    def load(cls, filepath, simulation):
        """Load simulation state"""
        with open(filepath, 'r') as f:
            state = json.load(f)

        for agent_data in state['agents']:
            agent = simulation.get_agent(agent_data['id'])
            agent.position = agent_data['position']
            agent.current_path = Path.from_dict(agent_data['path'])  # ✅ Deserialize
```

### Multi-Processing

```python
from multiprocessing import Pool

def compute_path(start_goal):
    start, goal = start_goal
    path = find_path(grid, start, goal)
    return path

# Parallel path computation
paths = pool.map(compute_path, [(s1,g1), (s2,g2), ...])
```

## Workarounds

**Current workaround**:
```python
# Manual serialization
def serialize_path(path):
    return {
        'waypoints': [list(p) for p in path.waypoints],
        'total_cost': path.total_cost,
        'computation_time_ms': path.computation_time_ms,
        'nodes_explored': path.nodes_explored
    }

def deserialize_path(data):
    return Path(
        waypoints=[tuple(p) for p in data['waypoints']],
        total_cost=data['total_cost'],
        computation_time_ms=data['computation_time_ms'],
        nodes_explored=data['nodes_explored']
    )
```

## Priority

**P2 - Medium Priority**
- Not critical for basic usage
- Important for debugging and analysis
- Important for Waresim checkpointing
- Important for multi-processing

## Labels

`enhancement`, `serialization`, `pickle`, `json`, `checkpointing`

## Related Issues

- #002: Path validation (state tracking)
- #004: Path equality (needed for dict keys in caches)
