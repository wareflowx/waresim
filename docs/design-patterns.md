# Design Patterns

## Overview

The warehouse simulation framework uses proven **design patterns** to keep the codebase minimal while providing powerful capabilities. These patterns enable complex behaviors with simple, reusable code.

## Core Patterns

### 1. Entity Pattern (Domain Model)

**Purpose**: Represent real-world warehouse objects as first-class entities

**Structure**:
```python
class Warehouse:
    """Represents a physical warehouse facility"""
    def __init__(self, name):
        self.name = name
        self._locations = {}
        self._agents = {}
        self._equipment = {}

    def add_location(self, location):
        self._locations[location.id] = location

    def get_location(self, location_id):
        return self._locations[location_id]

class Agent:
    """Represents a worker or vehicle"""
    def __init__(self, id, name, role):
        self.id = id
        self.name = name
        self.role = role
        self._location = None
        self._load = []

    def move_to(self, location):
        self._location = location

    def pick(self, product, quantity, from_location):
        from_location.remove(product, quantity)
        self._load.append((product, quantity))
```

**Benefits**:
- Intuitive (maps to real world)
- Encapsulates behavior with data
- Easy to test and debug

---

### 2. Strategy Pattern (Agent Behavior)

**Purpose**: Encapsulate different decision-making strategies

**Structure**:
```python
# Strategy interface
class DecisionStrategy(ABC):
    def choose_action(self, agent, state):
        pass

# Concrete strategies
class QLearningStrategy(DecisionStrategy):
    def choose_action(self, agent, state):
        return agent.q_table.get_best_action(state)

class RandomStrategy(DecisionStrategy):
    def choose_action(self, agent, state):
        return random.choice(agent.possible_actions())

class GreedyStrategy(DecisionStrategy):
    def choose_action(self, agent, state):
        return agent.get_highest_priority_task()

# Agent uses strategy
class Agent:
    def __init__(self, id, strategy: DecisionStrategy):
        self.id = id
        self.decision_strategy = strategy

    def decide(self):
        state = self.get_state()
        action = self.decision_strategy.choose_action(self, state)
        return action
```

**Benefits**:
- Easy to switch decision algorithms
- Test different strategies
- Add new strategies without changing Agent

---

### 3. Observer Pattern (Domain Events)

**Purpose**: Entities emit events that other components observe

**Structure**:
```python
# Event
class TaskCompleted:
    def __init__(self, agent, task, timestamp):
        self.agent = agent
        self.task = task
        self.timestamp = timestamp

# Subject (emits events)
class Agent:
    def __init__(self, id):
        self.id = id
        self._observers = []

    def add_observer(self, observer):
        self._observers.append(observer)

    def complete_task(self, task):
        # Do work
        self.current_task = None
        # Emit event
        self._notify(TaskCompleted(self, task, now()))

    def _notify(self, event):
        for observer in self._observers:
            observer.on_event(event)

# Observer
class MetricsCollector:
    def on_event(self, event):
        if isinstance(event, TaskCompleted):
            self.record_task_completion(event.agent, event.task)

# Usage
agent = Agent("A001")
metrics = MetricsCollector()
agent.add_observer(metrics)
agent.complete_task(task)  # metrics automatically updated
```

**Benefits**:
- Decoupled (emitter doesn't know observers)
- Extensible (add observers without changing entities)
- Audit trail (events can be logged)

---

### 4. Repository Pattern (Collections)

**Purpose**: Manage access to collections of entities

**Structure**:
```python
# Repository
class AgentRepository:
    def __init__(self, warehouse):
        self._warehouse = warehouse
        self._agents = {}

    def add(self, agent):
        self._agents[agent.id] = agent

    def get(self, agent_id):
        return self._agents[agent_id]

    def find_by_role(self, role):
        return [a for a in self._agents.values() if a.role == role]

    def find_available(self, role):
        return [a for a in self.find_by_role(role) if a.is_available()]

    def find_near(self, location, radius):
        return [a for a in self._agents.values() if a.distance_to(location) <= radius]

# Usage in Warehouse
class Warehouse:
    def __init__(self, name):
        self.name = name
        self.agents = AgentRepository(self)
        self.locations = LocationRepository(self)
        self.products = ProductRepository(self)

    def get_available_pickers(self):
        return self.agents.find_available("picker")

    def get_nearby_agents(self, location, radius=5):
        return self.agents.find_near(location, radius)
```

**Benefits**:
- Encapsulates query logic
- Easy to optimize queries later
- Consistent interface for collections

---

### 5. Factory Pattern (Entity Creation)

**Purpose**: Create entities with proper initialization

**Structure**:
```python
# Factory
class AgentFactory:
    @staticmethod
    def create_picker(agent_id, name):
        return Agent(
            id=agent_id,
            name=name,
            role="picker",
            max_capacity=20,  # kg
            max_speed=1.5       # m/s
        )

    @staticmethod
    def create_forklift(agent_id):
        return Agent(
            id=agent_id,
            role="forklift",
            agent_type="vehicle",
            max_capacity=1000,
            max_speed=2.0,
            battery_level=1.0
        )

    @classmethod
    def create_from_config(cls, config):
        agents = []
        for agent_config in config.agents:
            if agent_config.role == "picker":
                agents.append(cls.create_picker(**agent_config))
            elif agent_config.role == "forklift":
                agents.append(cls.create_forklift(**agent_config))
        return agents

# Usage
warehouse = Warehouse("Paris_DC")
agents = AgentFactory.create_from_config(config.yaml)
for agent in agents:
    warehouse.add_agent(agent)
```

**Benefits**:
- Centralized creation logic
- Consistent initialization
- Easy to add new agent types

---

### 6. Command Pattern (Actions)

**Purpose**: Encapsulate actions as objects for logging, undo, queueing

**Structure**:
```python
# Command
class MoveCommand:
    def __init__(self, agent, to_location):
        self.agent = agent
        self.to_location = to_location
        self.from_location = agent.location

    def execute(self):
        self.agent.location = self.to_location

    def undo(self):
        self.agent.location = self.from_location

    def __repr__(self):
        return f"Move({self.agent.id}, {self.from_location} → {self.to_location})"

# Agent uses commands
class Agent:
    def __init__(self, id):
        self.id = id
        self.location = None
        self.command_history = []

    def move_to(self, location):
        command = MoveCommand(self, location)
        command.execute()
        self.command_history.append(command)

    def get_action_history(self):
        return self.command_history
```

**Benefits**:
- Audit trail (history of all actions)
- Potential for undo/redo
- Easy logging
- Can queue commands

---

### 7. State Pattern (Agent States)

**Purpose**: Agent behavior changes based on state

**Structure**:
```python
# State
class AgentState(ABC):
    @abstractmethod
    def update(self, agent):
        pass

class IdleState(AgentState):
    def update(self, agent):
        # Look for tasks
        task = agent.get_next_task()
        if task:
            agent.assign_task(task)
            agent.transition_to(AssignedState())

class AssignedState(AgentState):
    def update(self, agent):
        # Plan and execute task
        if not agent.current_task:
            agent.transition_to(IdleState())
        elif agent.is_tired():
            agent.transition_to(BreakState())
        else:
            agent.work_on_task()

class BreakState(AgentState):
    def update(self, agent):
        agent.recover()
        if agent.energy > 0.8:
            agent.transition_to(IdleState())

# Agent
class Agent:
    def __init__(self, id):
        self.id = id
        self.state = IdleState()

    def transition_to(self, state):
        self.state = state

    def update(self):
        self.state.update(self)

# Simulation loop
for agent in warehouse.agents:
    agent.update()  # State determines behavior
```

**Benefits**:
- Clean state transitions
- Behavior isolated in states
- Easy to add new states

---

### 8. Decorator Pattern (Capabilities)

**Purpose**: Add capabilities to agents dynamically

**Structure**:
```python
# Decorator
class LearningCapable:
    def __init__(self, agent):
        self.agent = agent
        self.q_table = QTable()

    def decide(self):
        state = self.agent.get_state()
        return self.q_table.get_best_action(state)

    def learn(self, reward):
        # Learning logic
        pass

    def __getattr__(self, name):
        # Delegate to wrapped agent
        return getattr(self.agent, name)

# Usage
agent = Agent("A001", role="picker")
learning_agent = LearningCapable(agent)

learning_agent.decide()  # Uses Q-learning
learning_agent.pick(product, location)  # Delegates to Agent
```

**Benefits**:
- Add capabilities without inheritance
- Compose multiple decorators
- Clean separation of concerns

---

### 9. Singleton Pattern (Global Services)

**Purpose**: Single instance of global services

**Structure**:
```python
# Singleton
class Clock:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._time = 0
        return cls._instance

    @property
    def time(self):
        return self._time

    def tick(self):
        self._time += 1

# Usage everywhere
clock = Clock()  # Always returns same instance
clock.tick()
```

**Benefits**:
- Global time reference
- Single point of control
- Easy to mock for testing

---

### 10. Visitor Pattern (Entity Operations)

**Purpose**: Perform operations on entities without cluttering them

**Structure**:
```python
# Visitor
class Visitor(ABC):
    @abstractmethod
    def visit_warehouse(self, warehouse):
        pass

    @abstractmethod
    def visit_agent(self, agent):
        pass

# Concrete visitor
class InventoryVisitor(Visitor):
    def visit_warehouse(self, warehouse):
        total = 0
        for location in warehouse.locations:
            total += location.total_products()
        return total

    def visit_agent(self, agent):
        return len(agent.load)

# Entity accepts visitor
class Warehouse:
    def accept(self, visitor):
        return visitor.visit_warehouse(self)

class Agent:
    def accept(self, visitor):
        return visitor.visit_agent(self)

# Usage
warehouse = Warehouse("Paris_DC")
visitor = InventoryVisitor()
total_inventory = warehouse.accept(visitor)
```

**Benefits**:
- Add new operations without changing entities
- Separate analysis logic from domain
- Easy to add new visitors

## Pattern Combinations

### Example: State + Command + Observer

```python
class Agent:
    def __init__(self, id):
        self.id = id
        self.state = IdleState()       # State pattern
        self.observers = []             # Observer pattern
        self.command_history = []       # Command pattern

    def update(self):
        # State pattern
        action = self.state.get_action(self)

        # Command pattern
        command = MoveCommand(self, action.to_location)
        command.execute()
        self.command_history.append(command)

        # Observer pattern
        self._notify(ActionPerformed(self, command))

    def transition_to(self, state):
        old_state = self.state
        self.state = state
        self._notify(StateChanged(self, old_state, state))
```

## Simplified Patterns

### Repository as Dictionary

For many cases, simple dict is enough:

```python
# Instead of complex repository
class Warehouse:
    def __init__(self, name):
        self.name = name
        self._locations = {}     # Simple dict
        self._agents = {}

    def add_agent(self, agent):
        self._agents[agent.id] = agent

    def get_agent(self, agent_id):
        return self._agents.get(agent_id)
```

**Principle**: Start simple, add complexity only when needed.

### Factory as Function

For simple creation, functions work:

```python
# Instead of complex factory class
def create_picker(agent_id, name):
    return Agent(id=agent_id, name=name, role="picker")

# Usage
agent = create_picker("A001", "Jean")
```

**Principle**: Functions over classes for simple cases.

## Anti-Patterns to Avoid

### ❌ God Object

```python
# Bad: One object does everything
class Warehouse:
    def manage_agents(self): pass
    def manage_locations(self): pass
    def manage_simulation(self): pass
    def manage_learning(self): pass
    # ... 100 methods
```

**Solution**: Split responsibilities across layers.

### ❌ Primitive Obsession

```python
# Bad: Agent using primitive types everywhere
agent.position_x = 5
agent.position_y = 3
agent.position_z = 2
agent.fatigue_level = 0.7

# Better: Rich objects
location = Location(x=5, y=3, z=2)
agent.location = location
```

**Solution**: Use domain entities.

### ❌ Feature Envy

```python
# Bad: Agent peering into other objects
class Agent:
    def decide(self):
        warehouse_state = warehouse.get_internal_state()
        learning.q_table = learning.q_table  # Breaks encapsulation
```

**Solution**: Use interfaces and methods.

## Pattern Usage Guidelines

### When to Use Each Pattern

| Pattern | Use When | Complexity |
|---------|----------|------------|
| **Entity** | Representing real-world objects | Simple |
| **Strategy** | Swappable algorithms | Medium |
| **Observer** | Events, notifications | Medium |
| **Repository** | Managing collections | Simple |
| **Factory** | Creating entities | Simple |
| **Command** | Actions, history, undo | Medium |
| **State** | State-dependent behavior | Medium |
| **Decorator** | Adding capabilities | Medium |
| **Singleton** | Global services | Simple |
| **Visitor** | Operations on entities | Complex |

### Start Simple, Add Patterns as Needed

```python
# Phase 1: Simple entities (no patterns)
class Agent:
    def move_to(self, location):
        self.location = location

# Phase 2: Add State pattern (when states get complex)
class Agent:
    def __init__(self):
        self.state = IdleState()

    def move_to(self, location):
        self.state.move_to(self, location)

# Phase 3: Add Command pattern (when history needed)
class Agent:
    def move_to(self, location):
        command = MoveCommand(self, location)
        command.execute()
        self.history.append(command)
```

## Pattern Examples in Context

### Complete Flow: Order Fulfillment

```python
# Entity pattern (domain objects)
order = CustomerOrder(id="ORD-001", customer="Acme")
product = Product("ABC123", name="Widget")

# Factory pattern (create tasks)
tasks = TaskFactory.create_for_order(order)
# [PickTask(product, location), PackTask(order)]

# Repository pattern (find agent)
agent = warehouse.agents.find_available("picker")

# Strategy pattern (agent decides how to pick)
action = agent.decide()  # Internally uses Q-learning

# Command pattern (executes action)
command = PickCommand(agent, product, location)
command.execute()

# Observer pattern (notifies listeners)
agent.emit(TaskCompleted(agent, task))

# State pattern (agent transitions)
agent.transition_to(IdleState())
```

## Summary

Design patterns keep code **minimal yet powerful**:

✅ **Entity Pattern**: Domain objects (Warehouse, Agent, Product, Location)
✅ **Strategy Pattern**: Pluggable algorithms (Q-learning, random, greedy)
✅ **Observer Pattern**: Domain events (TaskCompleted, OrderShipped)
✅ **Repository Pattern**: Collections (find_by_role, find_available)
✅ **Factory Pattern**: Entity creation (create_picker, create_forklift)
✅ **Command Pattern**: Actions (MoveCommand, PickCommand)
✅ **State Pattern**: Agent states (Idle, Assigned, Break, Charging)

**Key Principle**: Patterns enable **powerful composition** with **minimal code**.

Each pattern solves a specific problem, and together they create a framework that is:
- **Simple** (< 6K lines)
- **Powerful** (complex behaviors)
- **Maintainable** (clear structure)
- **Extensible** (easy to add features)
- **Usable** (clean API)

The patterns are the "glue" that makes the domain model work with simulation, learning, and infrastructure.
