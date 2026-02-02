# Layered Architecture

## Overview

The warehouse simulation framework uses a **layered architecture** that separates domain entities from technical infrastructure. This keeps the domain simple while leveraging powerful simulation capabilities.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  User Code / Scripts / Jupyter Notebooks                    │
│  - Simulation scenarios                                     │
│  - Digital twin setup                                       │
│  - Analysis and visualization                              │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                     Domain Layer                             │
│  Core Entities: Warehouse, Agent, Product, Location, Task   │
│  - Business logic and behavior                              │
│  - Domain events                                            │
│  - Entity relationships                                     │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                   Simulation Layer                           │
│  Simulation, Clock, EventManager, Orchestrator             │
│  - Coordinates time and events                              │
│  - Manages execution flow                                   │
│  - Collects metrics                                         │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                    Learning Layer                           │
│  QTable, QLearning, Blackboard, KnowledgeBase              │
│  - Agent intelligence and learning                           │
│  - Knowledge management                                     │
│  - Experience tracking                                      │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                  Infrastructure Layer                         │
│  Config, Logging, Metrics, Checkpoint, Persistence          │
│  - Technical capabilities                                    │
│  - Cross-cutting concerns                                  │
└─────────────────────────────────────────────────────────────┘
```

## Layer Responsibilities

### 1. Application Layer

**Purpose**: User-facing code that uses the framework

**Contains**:
- User scripts
- Simulation scenarios
- Analysis notebooks
- Digital twin configurations

**Example**:
```python
# user_scenario.py
from waresim import Warehouse, Agent, Simulation

# Setup domain
warehouse = Warehouse("Paris_DC")
warehouse.add_agent(Agent("A001", role="picker"))

# Configure simulation
sim = Simulation(warehouse, config="config.yaml")

# Run and analyze
sim.run(days=7)
results = sim.analyze()
results.plot_orders_per_day()
```

**Interface**: Simple, declarative, high-level

---

### 2. Domain Layer

**Purpose**: Core business entities and logic

**Contains**:
- Warehouse, Agent, Product, Location, Task, Order
- Domain events (OrderShipped, AgentPicked, etc.)
- Business rules (low stock triggers replenishment)

**Example**:
```python
# Domain entities
warehouse = Warehouse("Paris_DC")
agent = Agent("A001", role="picker")
location = warehouse.get_location("A-1-2")
task = Task(type="pick", product=product, from_location=location)

# Domain logic
agent.assign(task)           # Business logic in entity
agent.pick(product, location)  # Rich behavior
```

**Key Principle**: Domain entities are **self-contained** and **rich in behavior** but have **no technical dependencies**.

**Location**: `waresim/domain/`

---

### 3. Simulation Layer

**Purpose**: Orchestrates domain entities over time

**Contains**:
- `Simulation`: Main orchestrator
- `Clock`: Manages simulation time
- `EventManager`: Handles event queue
- `TaskManager`: Distributes tasks to agents
- `WaveManager`: Groups orders into waves

**Example**:
```python
# Simulation layer coordinates domain
class Simulation:
    def __init__(self, warehouse, config):
        self.warehouse = warehouse  # Domain
        self.clock = Clock(time_scale=60)
        self.events = EventManager()
        self.metrics = Metrics()

    def run(self, duration):
        while self.clock.elapsed < duration:
            # Get next event
            event = self.events.next()

            # Execute in domain
            event.execute(self.warehouse)

            # Update time
            self.clock.tick()
```

**Key Principle**: Simulation layer **coordinates** but **doesn't contain business logic**.

**Location**: `waresim/simulation/`

---

### 4. Learning Layer

**Purpose**: Agent intelligence and knowledge management

**Contains**:
- `QTable`: Stores learned Q-values
- `QLearning`: Learning algorithm
- `Blackboard`: Shared knowledge base
- `AgentMemory`: Episodic memory for agents

**Example**:
```python
# Learning layer used by domain entities
class Agent:
    def __init__(self, id, **kwargs):
        self.q_table = QTable()      # From learning layer
        self.memory = AgentMemory()    # From learning layer
        self.epsilon = 0.5            # Exploration rate

    def decide(self, state):
        # Use learning layer
        if random() < self.epsilon:
            return explore()
        else:
            return self.q_table.get_best_action(state)

    def learn(self, state, action, reward):
        # Delegate to learning layer
        QLearning.update(self.q_table, state, action, reward)
```

**Key Principle**: Learning layer **provides intelligence** but domain entities **decide when to use it**.

**Location**: `waresim/learning/`

---

### 5. Infrastructure Layer

**Purpose**: Cross-cutting technical capabilities

**Contains**:
- `Config`: YAML configuration loading
- `Logging`: Structured logging
- `Metrics`: Performance tracking
- `Checkpoint`: Save/load simulation state
- `Persistence`: Database operations

**Example**:
```python
# Infrastructure used everywhere
class Simulation:
    def __init__(self, config_path):
        # Infrastructure
        self.config = Config.load(config_path)
        self.logger = Logger.get("simulation")
        self.metrics = Metrics(config.metrics_db)

    def run(self):
        self.logger.info("Starting simulation")
        with self.metrics.track("simulation"):
            # Domain and simulation logic here
            pass
        self.logger.info("Simulation complete")
```

**Key Principle**: Infrastructure **provides services** that all layers use.

**Location**: `waresim/infrastructure/`

## Layer Dependencies

### Dependency Rules

**Downward dependencies only**:
```
Application ↓
    Domain ↓
        Simulation ↓
            Learning ↓
                Infrastructure
```

**No upward dependencies**:
- Domain does NOT know about Simulation
- Simulation does NOT know about Learning
- Learning does NOT know about Config

**Benefits**:
- Can test layers independently
- Can swap implementations
- Can understand each layer in isolation

### Example: Clean Dependencies

```python
# ✅ Correct: Domain uses Infrastructure
class Agent:
    def __init__(self, id):
        self.id = id
        self.logger = Logger.get(f"agent.{id}")  # From infrastructure

# ❌ Wrong: Domain depends on Simulation
class Agent:
    def complete_task(self, task):
        simulation.notify_task_complete(self, task)  # Bad!
```

## Layer Interactions

### Interaction 1: Domain + Learning

```python
# Domain entity uses learning layer
class Agent:
    def decide(self):
        state = self.get_state()  # Domain method

        # Use learning layer
        action = self.q_learning.choose_action(
            state,
            self.epsilon,
            self.q_table
        )

        return action
```

**Flow**: Domain (Agent) → asks Learning (QLearning) → returns Action

### Interaction 2: Simulation + Domain

```python
# Simulation layer coordinates domain
class Simulation:
    def tick(self):
        # Get next event
        event = self.event_queue.next()

        # Execute in domain
        if event.type == "MOVE_AGENT":
            agent = self.warehouse.get_agent(event.agent_id)
            location = self.warehouse.get_location(event.location_id)
            agent.move_to(location)  # Domain logic
```

**Flow**: Simulation (orchestrator) → commands Domain (Agent) → Agent executes

### Interaction 3: All Layers + Infrastructure

```python
# All layers use infrastructure
class Agent(Domain):              # Domain
    def __init__(self, id):
        self.logger = Logger.get(f"agent.{id}")    # Infrastructure

class Simulation:                 # Simulation
    def __init__(self, config):
        self.config = Config.load(config)          # Infrastructure
        self.logger = Logger.get("simulation")     # Infrastructure

class QLearning:                  # Learning
    def update(self):
        self.logger.debug(f"Updated Q-table")      # Infrastructure
```

**Flow**: All layers ← use Infrastructure (services)

## Module Structure

```
waresim/
├── __init__.py                 # Public API exports
├── domain/                     # Domain Layer
│   ├── __init__.py
│   ├── warehouse.py            # Warehouse entity
│   ├── agent.py                # Agent entity (base)
│   ├── products.py             # Product entity
│   ├── locations.py            # Location entity
│   ├── tasks.py                # Task entity
│   ├── orders.py               # Order entity
│   └── equipment.py            # Equipment entity
├── simulation/                 # Simulation Layer
│   ├── __init__.py
│   ├── simulation.py           # Main orchestrator
│   ├── clock.py                # Time management
│   ├── events.py               # Event system
│   └── task_manager.py         # Task distribution
├── learning/                   # Learning Layer
│   ├── __init__.py
│   ├── q_learning.py           # Q-learning algorithm
│   ├── q_table.py              # Q-table storage
│   ├── blackboard.py           # Shared knowledge
│   └── memory.py               # Agent memory
├── infrastructure/             # Infrastructure Layer
│   ├── __init__.py
│   ├── config.py               # YAML configuration
│   ├── logging.py              # Logging system
│   ├── metrics.py              # Metrics collection
│   ├── checkpoint.py           # Save/load state
│   └── database.py             # Persistence
└── cli/                        # Application Layer (CLI tool)
    ├── __init__.py
    └── main.py                 # Command-line interface
```

## Data Flow

### Simulation Execution Flow

```
1. Application Layer
   user_script.py
   └─ sim.run(days=7)

2. Simulation Layer
   Simulation.run()
   ├─ Clock.tick()
   ├─ EventManager.process_events()
   └─ Domain interactions

3. Domain Layer
   Agent.decide()
   ├─ get_state()                    # Domain method
   ├─ QLearning.choose_action()      # Learning layer
   └─ execute(action)                # Domain method
       ├─ move_to()                   # Domain logic
       ├─ pick()                      # Domain logic
       └─ place()                     # Domain logic

4. Learning Layer
   QLearning.update()
   ├─ QTable.update()                # Update learned values
   └─ Blackboard.write()             # Share knowledge

5. Infrastructure Layer
   ├─ Metrics.record()                # Track performance
   ├─ Logger.info()                   # Log events
   └─ Checkpoint.save()               # Periodic save
```

### Reward Flow

```
1. Domain Layer
   Agent completes Task
   └─ Order.shipped()

2. Simulation Layer
   Simulation observes Order.shipped
   └─ Calculates rewards

3. Learning Layer
   Agent receives reward
   └─ QLearning.update(QTable)

4. Infrastructure Layer
   Metrics.record("order_shipped")
   Logger.info("Order ORD-001 shipped")
```

## Public API Design

### What Users See

The public API should expose **domain entities** primarily:

```python
# Public API (waresim/__init__.py)
from waresim.domain import Warehouse, Agent, Location, Product, Task, Order
from waresim.simulation import Simulation
from waresim.infrastructure import Config

# Users interact with domain entities
warehouse = Warehouse("MyWarehouse")
agent = Agent("A001", role="picker")
simulation = Simulation(warehouse)
```

### What's Hidden

Technical details are hidden from users:

```python
# ✅ Public (simple)
agent.pick(product, location)

# ❌ Private (complex)
# agent.decide()  # Uses QLearning
#   ├─ state = agent.get_state()
#   ├─ action = q_learning.choose_action(state, q_table)
#   └─ agent.execute_action(action)
#       ├─ movement_system.move(agent, location)
#       └─ inventory_system.remove(product, location)
```

## Layer Advantages

### 1. Separation of Concerns

Each layer has ONE job:
- **Application**: User scenarios
- **Domain**: Business logic
- **Simulation**: Orchestration
- **Learning**: Intelligence
- **Infrastructure**: Technical services

### 2. Testability

Test each layer independently:

```python
# Test Domain (no simulation needed)
agent = Agent("A001", role="picker")
location = Location("A", "1", "2")
agent.move_to(location)
assert agent.location == location

# Test Simulation (mock domain)
mock_warehouse = Mock()
sim = Simulation(mock_warehouse)
sim.tick()
assert sim.clock.elapsed == 1

# Test Learning (no domain)
q_table = QTable()
state = {"position": (0, 0), "fatigue": 0.5}
action = "pick"
q_table.update(state, action, reward=10)
assert q_table.get(state, action) == 10
```

### 3. Extensibility

Extend one layer without touching others:

```python
# Add new domain entity
class Drone(Agent):
    def fly_to(self, location):
        # New behavior
        pass

# Works with existing Simulation, Learning, Infrastructure
sim = Simulation(warehouse)
sim.add_agent(Drone("D001"))
```

### 4. Reusability

Layers can be reused in different contexts:

```python
# Domain entities used in different simulations
warehouse = Warehouse("Paris_DC")
sim1 = Simulation(warehouse, mode="normal")
sim2 = Simulation(warehouse, mode="fast_forward")
sim3 = Simulation(warehouse, mode="digital_twin")

# Same domain, different simulation strategies
```

### 5. Maintainability

Change one layer without breaking others:

```python
# Replace Q-learning with DQN (only affects Learning layer)
class DeepQLearning:
    def choose_action(self, state, model):
        return model.predict(state)

# Domain doesn't care
agent.decide()  # Works with any learning layer
```

## Layer Communication

### Synchronous (Direct Calls)

Most communication is synchronous:

```python
# Domain → Learning
action = q_learning.choose_action(state, q_table)

# Domain → Infrastructure
logger.info("Task completed")

# Simulation → Domain
agent.move_to(location)
```

### Asynchronous (Events)

Some communication is event-driven:

```python
# Domain emits event
class Agent:
    def complete_task(self, task):
        # Do work
        self.current_task = None
        # Emit event
        self.emit(TaskCompleted(self, task))

# Simulation listens
class Simulation:
    def on_task_completed(self, event):
        # Update metrics
        self.metrics.record_task_completion(event.agent)
        # Check if order complete
        if event.agent.agent.order_is_complete():
            self.emit(OrderShipped(event.order))
```

## Benefits Summary

| Layer | Responsibility | Dependencies | Size |
|-------|---------------|--------------|------|
| **Application** | User scenarios | Domain, Simulation | User code |
| **Domain** | Business entities | Infrastructure (only) | ~2,000 lines |
| **Simulation** | Orchestration | Domain, Infrastructure | ~1,500 lines |
| **Learning** | Intelligence | Infrastructure (only) | ~1,000 lines |
| **Infrastructure** | Technical services | None | ~1,000 lines |

**Total**: ~6,000 lines for entire framework

## Example: End-to-End Flow

```python
# ===== Application Layer =====
from waresim import Warehouse, Agent, Simulation

# Setup domain (Domain Layer)
warehouse = Warehouse("Paris_DC")
warehouse.add_location(Location("A", "1", "2"))
warehouse.add_product(Product("ABC123"), quantity=50)
warehouse.add_agent(Agent("A001", role="picker"))

# Create simulation (Simulation Layer)
sim = Simulation(warehouse, config="config.yaml")

# Run (Application Layer calls Simulation)
sim.run(days=7)

# ===== Inside Simulation.run() =====
# Simulation Layer orchestrates
while clock.elapsed < duration:
    # Get next domain event
    event = events.next()

    if event.type == "TASK_ASSIGNED":
        agent = warehouse.get_agent(event.agent_id)

        # Domain Layer decides
        agent.decide()  # Uses Learning Layer internally
            └─ q_learning.choose_action(state, q_table)
                └─ infrastructure.logger.debug(...)

        # Domain Layer acts
        agent.execute(action)
            └─ infrastructure.metrics.record(...)

        # Domain Layer emits event
        agent.emit(TaskCompleted(self, task))

    # Infrastructure Layer tracks everything
    infrastructure.checkpoint.save_if_needed()
```

## Summary

The layered architecture provides:

✅ **Simplicity**: Each layer has one clear job
✅ **Power**: Rich capabilities from layered composition
✅ **Flexibility**: Change one layer, keep others
✅ **Testability**: Test layers independently
✅ **Usability**: Clean API, simple user code
✅ **Maintainability**: ~6K lines for entire framework

The **Domain Layer** (Warehouse, Agent, Product, Location, Task, Order) is the heart of the system, wrapped by supporting layers that provide simulation, learning, and infrastructure.
