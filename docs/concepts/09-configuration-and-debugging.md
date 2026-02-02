# Configuration, Debugging, and Error Handling

## Configuration Management

### YAML-Based Configuration

The simulation is configured through **YAML files** that define all simulation parameters.

### Example Configuration

```yaml
# simulation_config.yaml
simulation:
  duration_hours: 720  # 1 month simulated
  time_scale: 60  # 1 sec real = 1 min simulated
  random_seed: 42
  error_mode: tolerant  # strict | tolerant | debug

warehouse:
  layout: "standard_warehouse.json"
  width_m: 50
  length_m: 100
  height_m: 10
  n_aisles: 8
  n_shelves_per_aisle: 12
  shelf_levels: 3

agents:
  count: 100
  distribution:
    picker: 40
    stocker: 25
    forklift: 20
    receiver: 10
    return_handler: 5

  lifecycle:
    min_age_hours: 1440  # 2 months
    max_age_hours: 2880  # 4 months
    replacement_rate_per_week: 2

  learning:
    initial_epsilon: 0.5
    min_epsilon: 0.1
    epsilon_decay: exp(-age/100)

wms:
  order_generation:
    mean_orders_per_hour: 20
    std_orders_per_hour: 5

  wave_management:
    strategy: hybrid
    wave_interval_hours: 1.0
    wave_size_target: 100
    express_threshold: 10
    adaptive: true

  replenishment:
    threshold: 5
    restock_to_level: 50

knowledge:
  blackboard:
    decay_rate: 0.1  # Confidence decay per hour
    save_interval_minutes: 5

equipment:
  hand_trucks:
    count: 20
    speed_modifier: 0.8
    capacity_modifier: 3.0

  forklifts:
    count: 10
    speed_modifier: 0.4
    capacity_modifier: 50.0
    battery_decay_rate: 0.01

checkpoints:
  interval_hours: 24  # Save every simulated day
  path: "checkpoints/"

output:
  metrics_db: "metrics.db"
  log_file: "simulation.log"
  log_level: "INFO"
  snapshots:
    enabled: true
    interval_minutes: 60
```

### Launching Simulations

**From Python**:
```python
from waresim import Simulation

sim = Simulation.from_config("simulation_config.yaml")
sim.run()
```

**From Command Line**:
```bash
python -m waresim run simulation_config.yaml
```

**With Override Parameters**:
```python
sim = Simulation.from_config("simulation_config.yaml", overrides={
    'simulation.duration_hours': 1440,  # 2 months instead of 1
    'agents.count': 150  # More agents
})
```

### Why YAML?

1. **Human-readable**: Easy to edit and understand
2. **Comments**: Can document why parameters are set certain ways
3. **Version control**: Can be committed to git
4. **Reproducibility**: Same config = same results
5. **Validation**: Can validate schema before running
6. **Hierarchy**: Nested structure for organization

## Configuration vs Code Boundary

### Three-Level Architecture

The simulation uses a **clear separation** between what's fixed in code and what's configurable in YAML.

### Level 1: Fixed in Code (Core)

These define **what the system is** - changing these changes the nature of the simulation.

```python
# Fixed in code - core architecture
- Agent types (classes: PickerAgent, StockerAgent, etc.)
- Blackboard categories (spatial, task_pattern, product, agent)
- Learning algorithm (Q-learning)
- Environment structure (Grid 3D)
- Time model (continuous, event-driven)
- Collision resolution (first-come-first-served)

# Fixed in code - mechanisms
- Reward formula structure (local + global)
- Vision system (radius, obstacle blocking)
- Movement physics (speed, acceleration)
- Equipment types (HandTruck, Forklift, PalletJack, Scanner)
- Task types (pick, replenish, receive, ship, return)
```

**Why fixed?**
- Defines the system's identity
- Too complex to configure
- Changing these = architectural change
- Want stability and reproducibility

**How to extend**:
- New agent type = Create new class inheriting from `Agent`
- New task type = Add to task type enum
- New equipment = Create new equipment class

### Level 2: Configurable (YAML)

These are **parameters of the system** - can be changed without touching code.

```yaml
# === REWARD VALUES ===
rewards:
  local:
    task_completed: 10
    task_completed_fast: 5
    task_abandoned: -5
    collision: -2
    distance_per_meter: -0.1
    time_per_second: -0.01
    break_when_tired: 5
    break_when_fresh: -2
  global:
    order_shipped: 20
    order_delayed: -5
    record_throughput: 10
  weights:
    local_weight: 1.0
    global_weight: 0.5

# === AGENTS ===
agents:
  learning:
    initial_epsilon: 0.5
    min_epsilon: 0.1
    epsilon_decay_rate: 0.01

# === ENVIRONMENT ===
environment:
  agent_vision_radius: 5       # Configurable!
  cell_size_m: 1.0
  movement_speed_base: 1.5

# === FATIGUE ===
agents:
  fatigue:
    accumulation_rate: 0.01
    recovery_rate: 0.1
    break_threshold: 0.7
    exhaustion_threshold: 0.9

# === WAVE MANAGEMENT ===
wms:
  wave_management:
    wave_interval_hours: 1.0
    wave_size_target: 100
    express_threshold: 10

# === EQUIPMENT ===
equipment:
  hand_trucks:
    count: 20
    speed_modifier: 0.8
    capacity_modifier: 3.0
```

**Why configurable?**
- Parameters users need to tune
- Experiment with different values
- No code changes required
- Easy A/B testing

### Level 3: Extensible (Code with Hooks)

These are **fixed but extensible** - can add new ones without modifying core.

```python
# === ADDING NEW AGENT TYPE ===
class DroneAgent(Agent):
    def decide(self):
        # Drone-specific logic
        pass

# Register (no core modification)
AGENT_TYPES['drone'] = DroneAgent

# === ADDING NEW WAVE STRATEGY ===
class CustomWaveStrategy(WaveStrategy):
    def generate_wave(self):
        # Custom logic
        pass

WAVE_STRATEGIES['custom'] = CustomWaveStrategy
```

### Decision Matrix

| Aspect | Level | Modifiable Via | Example |
|--------|-------|----------------|---------|
| **Agent classes** | 1 (Code) | Inherit from `Agent` | New `DroneAgent` class |
| **Reward values** | 2 (Config) | YAML `rewards.*` | `task_completed: 10` |
| **Vision radius** | 2 (Config) | YAML `environment.agent_vision_radius` | `5` cells |
| **Equipment types** | 1 (Code) | New equipment class | `class Drone: ...` |
| **Equipment count** | 2 (Config) | YAML `equipment.*.count` | `hand_trucks: 20` |
| **Zones** | 2 (Config) | YAML `warehouse.zones` | Zone definitions |
| **Wave frequency** | 2 (Config) | YAML `wms.wave_management.*` | `1.0 hours` |
| **Replenishment threshold** | 2 (Config) | YAML `wms.replenishment.threshold` | `5` units |
| **Fatigue rates** | 2 (Config) | YAML `agents.fatigue.*` | `0.01` rate |
| **Learning algorithm** | 1 (Code) | New `LearningAlgorithm` class | `class DQN: ...` |
| **Wave strategies** | 3 (Extensible) | Register new strategy | `WAVE_STRATEGIES['custom'] = ...` |

### Configuration Examples

**Example 1: Fast learning, high exploration**
```yaml
agents:
  learning:
    initial_epsilon: 0.8      # More exploration
    min_epsilon: 0.2          # Still explore later
    epsilon_decay_rate: 0.005 # Slower decay
```

**Example 2: Emphasize global reward**
```yaml
rewards:
  weights:
    local_weight: 0.5       # Reduce local importance
    global_weight: 1.0      # Increase global importance
```

**Example 3: Aggressive wave management**
```yaml
wms:
  wave_management:
    wave_interval_hours: 0.5    # More frequent
    wave_size_target: 50         # Smaller waves
    express_threshold: 5         # Trigger express faster
```

## Debugging and Visualization

### Three-Level Debugging Approach

#### 1. Text Logs (Primary)

Always available, zero dependencies.

```python
# Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(agent_id)s] %(message)s',
    handlers=[
        logging.FileHandler('simulation.log'),
        logging.StreamHandler()
    ]
)
```

**Example Log Output**:
```
2024-01-23 09:00:00 [AGENT_042] Started picking task TASK-001234
2024-01-23 09:00:05 [AGENT_042] Picked item ABC123 from location (5,3,2)
2024-01-23 09:00:12 [WMS] Generated wave WAVE-009 with 45 orders
2024-01-23 09:00:15 [AGENT_007] Taking break (fatigue: 0.75)
2024-01-23 09:00:20 [AGENT_042] Completed task TASK-001234, reward: +12.5
```

**Log Levels**:
- **DEBUG**: Detailed decision-making info (Q-values, state representations)
- **INFO**: Normal operations (task starts, completions, wave releases)
- **WARNING**: Unexpected but recoverable events (stockouts, equipment not found)
- **ERROR**: Errors that were handled (agent stuck, task abandoned)

#### 2. 2D Visualization (Optional, Development)

For spatial understanding and pattern detection.

```python
import matplotlib.pyplot as plt

def visualize_positions(simulation):
    fig, ax = plt.subplots(figsize=(10, 8))

    # Draw warehouse layout
    draw_warehouse_layout(ax, simulation.environment)

    # Agent positions as scatter plot
    positions = [(agent.x, agent.y) for agent in simulation.agents]
    colors = [agent.type_color for agent in simulation.agents]
    ax.scatter([p[0] for p in positions],
               [p[1] for p in positions],
               c=colors, alpha=0.5)

    # Equipment locations
    equipment_positions = get_equipment_positions(simulation)
    ax.scatter([p[0] for p in equipment_positions],
               [p[1] for p in equipment_positions],
               marker='s', c='black', s=100)

    plt.title(f"Agent positions at t={simulation.current_time}")
    plt.savefig(f'debug_positions_{int(simulation.current_time)}.png')
```

**Usage**:
```python
# Periodic snapshots during simulation
if simulation.current_time % 3600 == 0:  # Every hour
    visualize_positions(simulation)
```

**What it reveals**:
- Agent clustering (congestion hotspots)
- Zone specialization (agents staying in specific areas)
- Equipment distribution (where equipment ends up)
- Deadlocks and bottlenecks

#### 3. JSON Snapshots (For Analysis)

Structured data for offline analysis.

```python
snapshot = {
    'timestamp': simulation.current_time,
    'agents': [
        {
            'id': agent.id,
            'type': agent.type,
            'position': (agent.x, agent.y, agent.z),
            'current_task': agent.current_task,
            'fatigue': agent.fatigue,
            'energy': agent.energy,
            'load': agent.current_load
        }
        for agent in simulation.agents
    ],
    'environment': {
        'zones': get_zone_status(simulation.environment),
        'equipment': get_equipment_status(simulation.environment)
    },
    'metrics': {
        'orders_completed_today': simulation.metrics.orders_today,
        'backlog_size': simulation.wms.backlog_size,
        'agent_utilization': simulation.metrics.utilization
    }
}

with open(f'snapshot_{simulation.current_time}.json', 'w') as f:
    json.dump(snapshot, f, indent=2)
```

**Analysis with Jupyter**:
```python
import pandas as pd
import json

# Load snapshot
with open('snapshot_12345.json') as f:
    data = json.load(f)

# Analyze with pandas
df_agents = pd.DataFrame(data['agents'])
print(df_agents.groupby('type')['fatigue'].mean())

# Visualize
df_agents.plot.scatter(x='position[0]', y='position[1]', c='fatigue')
```

## Error Handling

### Configurable Error Modes

The simulation supports three error modes:

#### 1. Strict Mode

```python
error_mode: strict
```

- **Behavior**: Fails fast on first error
- **Use case**: Development, testing, debugging
- **Raises**: Exceptions immediately crash simulation

```python
def handle_error(error, context):
    logging.error(f"[{context}] {error}")
    raise error  # Crash immediately
```

#### 2. Tolerant Mode (Default)

```python
error_mode: tolerant
```

- **Behavior**: Logs errors and applies fallback strategies
- **Use case**: Long-running production simulations
- **Continues**: Simulation doesn't stop

```python
def handle_error(error, context):
    logging.error(f"[{context}] {error}")
    apply_fallback_strategy(error, context)
    # Simulation continues
```

#### 3. Debug Mode

```python
error_mode: debug
```

- **Behavior**: Drops into Python debugger
- **Use case**: Interactive debugging
- **Interactive**: Can inspect state, try fixes

```python
def handle_error(error, context):
    logging.error(f"[{context}] {error}")
    import pdb; pdb.set_trace()
    # Can inspect and modify state
```

### Fallback Strategies

For common errors, the simulation has intelligent fallbacks:

```python
def apply_fallback_strategy(error, context):
    if isinstance(error, AgentStuckError):
        # Agent can't reach destination
        context.agent.position = find_safe_position()
        context.agent.write_to_blackboard({
            'type': 'spatial',
            'info': 'was_stuck',
            'location': context.previous_position
        })

    elif isinstance(error, TaskImpossibleError):
        # Task can't be completed (e.g., item missing)
        context.agent.abandon_task(reason='impossible')
        context.wms.reschedule_task(context.task)
        # Light penalty to agent

    elif isinstance(error, EquipmentMissingError):
        # Equipment not where expected
        context.agent.find_alternative_equipment()
        # Or proceed without equipment

    elif isinstance(error, OutOfBoundsError):
        # Agent outside warehouse bounds
        context.agent.position = clamp_to_bounds(context.agent.position)
        # Reset to valid position
```

### Common Error Types

```python
class WarehouseSimulationError(Exception):
    """Base class for all simulation errors"""
    pass

class AgentStuckError(WarehouseSimulationError):
    """Agent unable to reach target destination"""

class TaskImpossibleError(WarehouseSimulationError):
    """Task cannot be completed (missing item, blocked location, etc.)"""

class EquipmentMissingError(WarehouseSimulationError):
    """Expected equipment not found at location"""

class OutOfBoundsError(WarehouseSimulationError):
    """Agent outside valid warehouse boundaries"""

class DeadlockError(WarehouseSimulationError):
    """Multiple agents blocked in circular waiting pattern"""

class CorruptedStateError(WarehouseSimulationError):
    """Internal state inconsistency"""
```

### Error Tracking

All errors are tracked for analysis:

```python
class ErrorTracker:
    def __init__(self):
        self.errors = []

    def record_error(self, error, context):
        self.errors.append({
            'timestamp': now(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'agent_id': getattr(context, 'agent', None),
            'recovered': True  # If fallback was applied
        })

    def get_error_summary(self):
        return {
            'total_errors': len(self.errors),
            'by_type': count_by(self.errors, 'error_type'),
            'recovery_rate': percent(self.errors, 'recovered'),
            'problem_agents': identify_repeat_offenders(self.errors)
        }
```

## Checkpointing

### Full State Checkpoints

Save complete simulation state for resumption:

```python
def save_checkpoint(filepath):
    state = {
        'timestamp': current_time,
        'simulation_config': config,
        'agents': [agent.serialize() for agent in agents],
        'environment': environment.serialize(),
        'blackboard': blackboard.serialize(),
        'wms': wms.serialize(),
        'wave_manager': wave_manager.serialize(),
        'metrics': metrics.serialize(),
        'error_tracker': error_tracker.serialize()
    }

    # Compressed pickle
    with gzip.open(filepath, 'wb') as f:
        pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
```

**Checkpoint size**: ~10 MB uncompressed, ~2-3 MB compressed

**Resumption**:
```python
def load_checkpoint(filepath):
    with gzip.open(filepath, 'rb') as f:
        state = pickle.load(f)

    simulation = Simulation()
    simulation.deserialize(state)
    return simulation  # Ready to continue
```

### Configurable Checkpoint Intervals

```yaml
checkpoints:
  interval_hours: 24  # Every simulated day
  path: "checkpoints/"
  compression: gzip
  max_checkpoints: 10  # Keep only last 10
```

**Automatic cleanup**: Old checkpoints deleted to save disk space

## Experiment Versioning

### Tracking Experiments

Multiple approaches to version experiments:

#### 1. Naming Convention

```
configs/
  exp001_baseline.yaml
  exp002_more_agents.yaml
  exp003_aggressive_waves.yaml

results/
  exp001_baseline/
    metrics.db
    simulation.log
    checkpoints/
  exp002_more_agents/
    ...
```

#### 2. Database Metadata

```python
# SQLite table for experiment tracking
CREATE TABLE experiments (
    id INTEGER PRIMARY KEY,
    name TEXT,
    config_hash TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_hours REAL,
    final_metrics JSON,
    status TEXT  # running | completed | failed
);
```

#### 3. Git-Based

```bash
# Commit config with description
git add exp001.yaml
git commit -m "Exp 001: Baseline with 100 agents"

# Tag results
git tag exp001-results

# Compare experiments
git diff exp001.yaml exp002.yaml
```

### Recommended Approach: Hybrid

1. **Config files in version control** (git)
2. **Database metadata** (SQLite `experiments.db`)
3. **Result directories** named by experiment ID

```python
def run_experiment(config_path, experiment_name):
    # Load config
    config = load_config(config_path)

    # Create result directory
    result_dir = f"results/{experiment_name}"
    os.makedirs(result_dir, exist_ok=True)

    # Log to database
    db.execute(
        "INSERT INTO experiments (name, config_hash, started_at) VALUES (?, ?, ?)",
        (experiment_name, hash_config(config), now())
    )

    # Run simulation
    sim = Simulation.from_config(config)
    sim.run()

    # Save results
    sim.save_metrics(f"{result_dir}/metrics.db")
    sim.save_logs(f"{result_dir}/simulation.log")
```

## Performance Profiling

### Built-in Profiling

```python
import cProfile
import pstats

# Profile simulation run
profiler = cProfile.Profile()
profiler.enable()

sim.run()

profiler.disable()

# Save stats
stats = pstats.Stats(profiler)
stats.dump_stats('simulation.prof')
```

### Analysis

```bash
# View profile stats
python -m pstats simulation.prof

# Sort by cumulative time
> sort cumtime

# Top 20 functions
> top 20
```

**Focus areas**:
- Agent decision-making
- Q-value updates
- Blackboard access
- Environment queries
