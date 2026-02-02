# System Architecture and Extensibility

## Overview

The warehouse simulation is built on an **event-driven, asynchronous architecture** that supports long-running simulations, checkpointing, and easy extensibility for new agent types and components.

## Simulation Architecture

### Asynchronous Event-Driven System

**Choice**: Asynchronous real-time with event queue (not synchronized ticks)

```python
class Simulation:
    def __init__(self):
        self.current_time = 0.0
        self.event_queue = PriorityQueue()  # (timestamp, event)
        self.agent_timers = {agent_id: next_decision_time}

    def run(self, duration):
        while self.current_time < duration:
            # Get next event time
            next_event_time = self.event_queue.peek_time()

            # Check which agents need to decide now
            ready_agents = [
                agent for agent, timer in self.agent_timers.items()
                if timer <= next_event_time
            ]

            if ready_agents:
                # These agents decide now
                for agent in ready_agents:
                    decision = agent.decide()
                    self.execute_decision(decision)
                    # Schedule next decision
                    self.agent_timers[agent.id] = self.current_time + agent.decision_interval()
            else:
                # Execute next event
                event = self.event_queue.pop()
                self.current_time = event.timestamp
                event.execute()
```

### Why Asynchronous?

1. **Continuous time support**: Agents aren't synchronized to ticks
2. **Realistic**: Different agents have different decision frequencies
3. **Efficient**: Only wake agents when they need to decide
4. **Natural**: Fast agents decide more often than slow agents
5. **Flexible**: Agents can pause (breaks) without breaking simulation

**Example Flow**:
```
t=0.0s: Agent 1 decides (fast, every 2s)
t=0.0s: Agent 2 decides (slow, every 10s)
→ Agent 1 rescheduled to t=2.0s
→ Agent 2 rescheduled to t=10.0s

t=2.0s: Agent 1 decides (only Agent 1)
→ Agent 1 rescheduled to t=4.0s

t=4.0s: Event: New wave arrives
→ Wave released to agents

t=4.0s: Agent 1 decides
→ Agent 1 rescheduled to t=6.0s
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Simulation Engine                       │
│  - Time management (continuous, event-driven)                │
│  - Checkpointing (save/load full state)                     │
│  - Error handling (configurable modes)                      │
│  - Profiling (performance monitoring)                       │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Wave Manager  │  │   Fake WMS      │  │    Blackboard   │
│                 │  │                 │  │                 │
│ - Wave gen      │  │ - Task emit     │  │ - Knowledge     │
│ - Adaptive      │  │ - Replenish     │  │ - Persistence   │
│ - Feedback      │  │ - Stockout      │  │ - Decay         │
└─────────────────┘  └─────────────────┘  └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Agent Manager                           │
│  - Agent lifecycle (birth, death, replacement)               │
│  - Observation (agents can watch each other)                 │
│  - No direct messaging (Blackboard only)                     │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│     Pickers     │  │    Forklifts    │  │    Receivers    │
│                 │  │                 │  │                 │
│ - Q-learning    │  │ - Q-learning    │  │ - Q-learning    │
│ - Local memory  │  │ - Local memory  │  │ - Local memory  │
│ - Vision (5)    │  │ - Vision (5)    │  │ - Vision (5)    │
│ - Fatigue       │  │ - Battery       │  │ - Fatigue       │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              ▼
                    ┌─────────────────┐
                    │  3D Environment │
                    │                 │
                    │ - Grid 3D       │
                    │ - Physics       │
                    │ - Inventory     │
                    │ - Equipment     │
                    └─────────────────┘
```

## Extensibility

### Adding New Agent Types

**Principle**: Open for extension, closed for modification

**Base Agent Class**:

```python
class Agent(ABC):
    """Abstract base class for all agents"""

    def __init__(self, id, position, **kwargs):
        self.id = id
        self.position = position
        self.type = self.__class__.__name__
        self.q_values = {}  # Q-learning state-action values
        self.memory = []    # Episodic memory
        self.fatigue = 0.0
        self.energy = 1.0

    @abstractmethod
    def decide(self):
        """Each agent type implements decision logic"""
        pass

    @abstractmethod
    def get_capabilities(self):
        """Return agent capabilities"""
        pass

    # Common methods inherited by all agents
    def move_to(self, position):
        # Movement logic (same for all agents)
        pass

    def pick_item(self, item):
        # Picking logic (same for all agents)
        pass

    def read_blackboard(self, category, filters):
        # Blackboard access (same for all agents)
        pass

    def write_blackboard(self, fact):
        # Blackboard writing (same for all agents)
        pass
```

**Example: New Drone Agent**:

```python
class DroneInspectorAgent(Agent):
    """New agent type: Inspection drone"""

    def __init__(self, id, position, **kwargs):
        super().__init__(id, position, **kwargs)
        self.battery_level = 1.0
        self.flight_height = 5.0  # meters
        self.inspection_range = 10  # meters

    def get_capabilities(self):
        return {
            'can_fly': True,
            'max_payload_kg': 2,
            'speed': 5.0,  # Faster than pedestrians
            'can_pick_items': False,  # Can't pick
            'vision_range': 15  # Larger vision (airborne)
        }

    def decide(self):
        """Drone-specific decision logic"""
        if self.battery_level < 0.2:
            return self.return_to_charging_station()

        target = self.find_inspection_target()
        if target:
            return self.fly_to_and_inspect(target)

        return self.hover()  # Loiter if nothing to do

    def find_inspection_target(self):
        """Drone-specific logic: find areas needing inspection"""
        # Read Blackboard for areas flagged for inspection
        flagged_areas = self.read_blackboard('spatial',
                                            filters={'needs_inspection': True})
        return select_nearest(flagged_areas)

    def fly_to_and_inspect(self, target):
        """Drone-specific method"""
        # Move in 3D (can fly over obstacles)
        flight_path = calculate_3d_path(
            self.position,
            (target[0], target[1], self.flight_height)
        )
        self.move_along_path(flight_path)
        self.perform_inspection(target)
```

**Registering New Types**:

```python
# Agent type registry
AGENT_TYPES = {
    'picker': PickerAgent,
    'stocker': StockerAgent,
    'forklift': ForkliftAgent,
    'receiver': ReceiverAgent,
    'return_handler': ReturnHandlerAgent,
}

# Add new type
AGENT_TYPES['drone_inspector'] = DroneInspectorAgent

# Use in config
agents:
  drone_inspector: 5  # 5 drones
```

### Mixins for Code Reuse

For shared capabilities across different agent types:

```python
class FlyingCapable:
    """Mixin for agents that can fly"""
    def fly_to(self, position):
        # 3D pathfinding (ignores ground obstacles)
        pass

    def land(self):
        # Landing logic
        pass

class BatteryPowered:
    """Mixin for agents with batteries"""
    def recharge(self):
        # Recharging logic
        pass

    def check_battery_level(self):
        # Battery monitoring
        pass

class InspectionCapable:
    """Mixin for agents that can inspect"""
    def inspect_area(self, area):
        # Inspection logic
        pass

# Drone combines mixins
class DroneInspectorAgent(FlyingCapable,
                           BatteryPowered,
                           InspectionCapable,
                           Agent):
    pass
```

### Adding New Knowledge Types

Extend the Blackboard with new categories:

```python
# Existing categories
BLACKBOARD_CATEGORIES = ['spatial', 'task_patterns', 'products', 'agents']

# Add new category
BLACKBOARD_CATEGORIES.append('maintenance')

# Agents can now write maintenance facts
agent.write_blackboard({
    'type': 'maintenance',
    'location': (x, y, z),
    'info': 'equipment_needs_repair',
    'equipment_id': 'forklift_03',
    'severity': 'high'
})
```

### Adding New Task Types

Extend the WMS with new task types:

```python
# Existing task types
TASK_TYPES = ['pick', 'replenish', 'receive', 'ship', 'return']

# Add new task type
TASK_TYPES.append('inspect')

# WMS can now generate inspection tasks
wms.create_task({
    'type': 'inspect',
    'location': (x, y, z),
    'priority': 0.6,
    'deadline': timestamp,
    'required_capabilities': ['can_fly', 'inspection_capable']
})
```

### Plugin System (Optional)

For even more extensibility, a simple plugin system:

```python
class Plugin:
    """Base class for plugins"""

    def on_simulation_start(self, simulation):
        pass

    def on_simulation_end(self, simulation):
        pass

    def on_agent_decision(self, agent, decision):
        pass

# Example plugin: Metrics exporter
class MetricsExporterPlugin(Plugin):
    def on_simulation_end(self, simulation):
        export_metrics_to_prometheus(simulation.metrics)

# Register plugins
simulation.register_plugin(MetricsExporterPlugin())
```

## Isolation and Parallelism

### Simulation Isolation

Each simulation instance is **completely independent**:

```python
# Run multiple simulations in parallel
sim1 = Simulation.from_config('config1.yaml')
sim2 = Simulation.from_config('config2.yaml')
sim3 = Simulation.from_config('config3.yaml')

# No shared state
# Each has own:
#   - Agents
#   - Environment
#   - Blackboard
#   - WMS
#   - Wave Manager
#   - Metrics DB
#   - Checkpoints
```

**Benefits**:
- **Parallel experiments**: Run 10 simulations at once
- **Parameter sweeps**: Test different configs simultaneously
- **A/B testing**: Compare approaches
- **No interference**: Complete isolation

### Multi-Processing

```python
from multiprocessing import Process

def run_simulation(config_path):
    sim = Simulation.from_config(config_path)
    sim.run()

# Run in parallel
processes = []
for config in ['config1.yaml', 'config2.yaml', 'config3.yaml']:
    p = Process(target=run_simulation, args=(config,))
    p.start()
    processes.append(p)

# Wait for all to complete
for p in processes:
    p.join()
```

**No locks or mutexes needed**:
- Each simulation in its own process
- No shared memory
- Independent databases
- Independent log files

## Data Storage Strategy

### Component Storage Strategy

| Component           | Storage Strategy                          | Rationale                        |
|---------------------|-------------------------------------------|----------------------------------|
| **Agent Q-values**  | In-memory only                             | Lost on agent death              |
| **Agent memory**    | In-memory only                             | Lost on agent death              |
| **Blackboard**      | In-memory + periodic JSON save             | Persistence + performance        |
| **Environment**     | In-memory + checkpoint save                | Fast access + recovery           |
| **WMS tasks**       | In-memory only                             | Transient, generated constantly  |
| **Metrics**         | SQLite database                            | Queries, analysis                |
| **Logs**            | Text file                                  | Human-readable, debugging        |
| **Checkpoints**     | Compressed pickle                          | Full state recovery              |
| **Snapshots**       | JSON files                                 | Offline analysis                 |

### Why Different Strategies?

**Performance-critical** (in-memory):
- Agent Q-values: Accessed every decision
- Agent memory: Accessed every update
- WMS tasks: Generated/emitted constantly

**Balanced** (in-memory + periodic save):
- Blackboard: Accessed constantly but worth persisting
- Environment: Large but changes relatively slowly

**Persistent** (always on disk):
- Metrics: Historical analysis, queries
- Logs: Debugging, audit trail
- Checkpoints: Recovery capability

**Analysis-friendly** (structured formats):
- Snapshots: JSON for easy loading in analysis tools
- Metrics: SQLite for SQL queries

## Technology Stack

### Core Dependencies

```python
# Core simulation
Python 3.11+
pickle (checkpointing)
json (config, snapshots)
yaml (config files)
gzip (compression)

# Data structures
dataclasses (typed data)
collections (deque, defaultdict)
typing (type hints)

# Event handling
heapq (priority queue for events)
threading (timer-based events)

# Simulation
random (se RNG)
time (real-time tracking)
datetime (simulated time)

# Logging
logging (structured logs)

# Debugging (optional)
matplotlib (2D visualization)
cProfile (profiling)
pdb (debugging)

# Data analysis (optional)
pandas (offline analysis)
jupyter (notebooks)
sqlite3 (metrics database)
```

### No Complex Dependencies

**Intentionally avoided**:
- No NumPy (not needed for 100 agents)
- No Redis (single-machine only)
- No PostgreSQL (SQLite sufficient)
- No Docker (single process)
- No message queue (in-process events)

**Rationale**: Keep it simple, manageable, understandable. Add complexity only if needed.

## Design Principles

### 1. Simplicity Over Complexity

- Use plain Python data structures
- Avoid over-engineering
- Prefer readable code over clever code
- Document design decisions

### 2. Performance Through Design

- In-memory for hot paths
- Lazy evaluation where possible
- Event-driven (not polling)
- Asynchronous (not synchronous ticks)

### 3. Extensibility Through Abstraction

- Abstract base classes
- Mixins for reuse
- Plugin points
- Configuration-driven

### 4. Observability

- Comprehensive logging
- Metrics at all levels
- Snapshots for analysis
- Checkpoints for recovery

### 5. Fail-Safe

- Configurable error modes
- Fallback strategies
- Crash recovery
- Data integrity checks

## Testing Strategy

### Unit Tests

```python
def test_agent_decision():
    agent = PickerAgent(id=1, position=(0, 0, 0))
    state = create_test_state()
    action = agent.decide(state)
    assert action in valid_actions

def test_q_value_update():
    agent = PickerAgent(id=1, position=(0, 0, 0))
    agent.update_q_value(state, action, reward)
    assert agent.q_values[state][action] > 0
```

### Integration Tests

```python
def test_task_completion():
    sim = Simulation.from_config('test_config.yaml')
    sim.run(duration=1)  # 1 hour
    assert sim.metrics.orders_completed > 0

def test_checkpoint_recovery():
    sim1 = Simulation.from_config('test_config.yaml')
    sim1.run(duration=10)
    sim1.save_checkpoint('test.pkl')

    sim2 = Simulation.load_checkpoint('test.pkl')
    assert sim2.current_time == sim1.current_time
    sim2.run(duration=10)
```

### Property-Based Tests

```python
def test_agent_positions_always_valid():
    # Run simulation for 100 hours
    sim = Simulation.from_config('test_config.yaml')
    sim.run(duration=100)

    # Check all agents always within bounds
    for snapshot in load_all_snapshots():
        for agent in snapshot['agents']:
            assert is_within_bounds(agent['position'])
```
