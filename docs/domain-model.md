# Domain Model: Core Entities

## Overview

The warehouse simulation uses a **Domain-Driven Design** approach where core business concepts are represented as simple, intuitive entities. These entities mirror real-world warehouse objects, making the codebase understandable to both developers and domain experts.

## Philosophy

**"Code as Domain Documentation"**

The code should read like a description of warehouse operations:
```python
# This reads like a warehouse description
warehouse = Warehouse("Paris_DC")
location = warehouse.get_location("A-1-2")
product = Product("ABC123", "Widget Pro", weight=1.5)
agent = Agent("A001", "Jean", "picker")
agent.pick(product, from_location=location)
```

**Key Principles**:
1. **Ubiquitous Language**: Code uses the same terms as warehouse experts
2. **Entity-Centric**: Core objects are domain entities, not technical abstractions
3. **Simple Models**: Rich behavior with simple structure
4. **Real-World Mapping**: Each entity maps to something tangible

## Core Entities

### Warehouse

Represents a physical warehouse facility.

```python
warehouse = Warehouse(
    name="Paris_DC",
    address="123 Rue de la Paix, Paris",
    dimensions=Dimensions(length=100, width=50, height=10)  # meters
)

warehouse.add_location(Location(aisle="A", shelf="1", level="2"))
warehouse.add_agent(Agent(id="A001", name="Jean", role="picker"))
warehouse.add_equipment(Equipment(type="forklift", id="F001"))
```

**Responsibilities**:
- Contains Locations, Agents, Products, Equipment
- Manages spatial layout
- Tracks inventory across Locations
- Coordinates Agent activities

**Key Methods**:
```python
warehouse.get_location("A-1-2")              # Find location
warehouse.get_available_agents("picker")     # Find agents by role
warehouse.get_product_inventory(product_sku)  # Check stock
warehouse.add_agent(agent)                    # Register new agent
warehouse.remove_agent(agent_id)              # Unregister agent
```

### Location

Represents a specific storage position within the warehouse.

```python
location = Location(
    aisle="A",
    shelf="5",
    level="2",
    position=(5, 3, 2),  # (x, y, z) in meters
    type="shelf"        # shelf, floor, dock, charging_station, etc.
)

# Store products at location
location.store(Product("ABC123"), quantity=10)
location.store(Product("DEF456"), quantity=5)

# Check what's stored
products = location.products
# {"ABC123": 10, "DEF456": 5}
```

**Responsibilities**:
- Stores Products (inventory)
- Tracks occupancy (which agent is here)
- Knows its spatial position
- Has equipment (if any)

**Key Methods**:
```python
location.store(product, quantity)
location.remove(product, quantity)
location.get_available_capacity()
location.is_occupied()
location.get_nearby_locations(radius=5)
```

### Agent

Represents a worker or vehicle in the warehouse.

```python
# Human agent
agent = Agent(
    id="A001",
    name="Jean Dupont",
    role="picker",           # picker, stocker, forklift, receiver, return_handler
    location=warehouse.get_location("RECEPTION")
)

# Vehicle agent
forklift = Agent(
    id="F001",
    role="forklift",
    agent_type="vehicle",
    max_capacity=1000,       # kg
    max_speed=2.0            # m/s
)

# Agent performs tasks
task = Task(type="pick", product=product, from_location=location)
agent.assign(task)
agent.complete_task()
```

**State**:
```python
agent.location          # Current Location
agent.fatigue           # 0.0 to 1.0 (for humans)
agent.energy            # 0.0 to 1.0 (for vehicles)
agent.load              # Products currently carrying
agent.equipment          # Equipment in use (if any)
agent.current_task      # Task being performed
agent.task_queue        # Pending tasks
```

**Responsibilities**:
- Performs Tasks (pick, replenish, receive, ship, return)
- Moves through Warehouse
- Uses Equipment
- Learns through experience (Q-learning)
- Shares knowledge via Blackboard

**Key Methods**:
```python
agent.assign(task)
agent.complete_task()
agent.move_to(location)
agent.pick(product, quantity, from_location)
agent.place(product, quantity, to_location)
agent.take_equipment(equipment)
agent.drop_equipment()
agent.take_break()
```

### Product

Represents an item stored in the warehouse.

```python
product = Product(
    sku="ABC123",           # Stock Keeping Unit
    name="Widget Pro",
    description="Premium widget",
    weight=1.5,             # kg
    volume=0.003,           # m³
    category="electronics",  # For grouping
    tags=["fragile", "high_value"]
)
```

**Responsibilities**:
- Has physical properties (weight, volume)
- Belongs to a Category
- Part of Orders
- Stored in Locations

**Key Methods**:
```python
product.can_be_carried_by(agent)  # Check capacity
product.get_storage_requirements()
product.requires_equipment()       # Hand truck? Forklift?
```

### Task

Represents a unit of work to be performed.

```python
task = Task(
    id="TASK-001",
    type="pick",              # pick, replenish, receive, ship, return
    product=product,
    quantity=2,
    from_location=warehouse.get_location("A-1-2"),
    to_location=warehouse.get_location("PACKING"),
    priority=0.8,            # 0.0 to 1.0
    created_at=time.now(),
    deadline=time.now() + timedelta(hours=2)
)

# Assign to agent
agent.assign(task)

# Agent completes
agent.complete_task()
# Task marked as complete, agent rewarded
```

**Responsibilities**:
- Represents work to be done
- Can be assigned to Agents
- Has priority and deadline
- Generates rewards on completion

**Lifecycle**:
```
Created → Assigned → In Progress → Completed → Archived
            ↓
         Abandoned
```

### Order (CustomerOrder)

Represents a customer order that needs fulfillment.

```python
order = CustomerOrder(
    id="ORD-001",
    customer="Acme Corp",
    created_at=time.now(),
    deadline=time.now() + timedelta(hours=24),
    priority="standard"      # express, standard, bulk
)

# Add products to order
order.add_product(product=product, quantity=2)
order.add_product(product=product2, quantity=1)

# Order decomposes into tasks
tasks = order.create_tasks()
# Generates pick tasks for each product
```

**Responsibilities**:
- Contains Products to fulfill
- Decomposes into Tasks
- Has priority and deadline
- Generates rewards when Shipped

**Lifecycle**:
```
Created → Picking → Picking → Packing → Shipped
                    ↓
                Partially Completed
```

### Equipment

Represents tools and vehicles used by agents.

```python
equipment = Equipment(
    id="E001",
    type="forklift",         # hand_truck, forklift, pallet_jack, scanner
    location=warehouse.get_location("ZONE_EQUIPMENT"),
    speed_modifier=0.4,       # 40% of walking speed
    capacity_modifier=50.0,   # 50× carrying capacity
    battery_level=0.85
)
```

**Responsibilities**:
- Modifies Agent capabilities when used
- Has a Location
- Can degrade (battery, condition)
- Can be used by one Agent at a time

## Relationships

### Entity-Relationship Diagram

```
Warehouse (1)
    ├── (N) Location
    │   ├── (N) Product (inventory)
    │   └── (0-1) Equipment
    ├── (N) Agent
    │   ├── (0-1) Equipment (using)
    │   ├── (0-N) Product (carrying)
    │   └── (0-1) Location (at)
    └── (N) Equipment

Product (1)
    ├── (N) Order (part of)
    └── (N) Location (stored in)

Order (1)
    ├── (N) Product (contains)
    └── (N) Task (decomposes into)

Task (1)
    ├── (1) Product (involves)
    ├── (2) Location (from/to)
    └── (0-1) Agent (assigned to)

Agent (1)
    ├── (1) Warehouse (works in)
    ├── (0-1) Location (at)
    ├── (0-1) Equipment (using)
    ├── (0-N) Product (carrying)
    └── (0-N) Task (queue)
```

## Entity Interactions

### Picking Flow

```python
# 1. Order arrives
order = CustomerOrder(id="ORD-001", customer="Acme")
order.add_product(product="ABC123", quantity=2)

# 2. Order decomposes to tasks
tasks = order.create_tasks()
# Task: Pick 2× ABC123 from Location A-1-2

# 3. Agent assigned
agent = warehouse.get_agent("A001")
agent.assign(task)

# 4. Agent moves and picks
agent.move_to(task.from_location)
agent.pick(task.product, task.quantity, task.from_location)

# 5. Order progresses
order.update_status("picking_complete")

# 6. Eventually shipped
order.ship()
# All agents receive reward
```

### Replenishment Flow

```python
# 1. Low stock detected
location = warehouse.get_location("A-1-2")
if location.get_quantity("ABC123") < 5:
    # Trigger replenishment

    # 2. Create replenishment task
    task = Task(
        type="replenish",
        product="ABC123",
        quantity=50,
        from_location=warehouse.get_location("RESERVE"),
        to_location=location
    )

    # 3. Agent performs replenishment
    agent.assign(task)
    agent.pick(task.product, task.quantity, task.from_location)
    agent.move_to(task.to_location)
    agent.place(task.product, task.quantity, task.to_location)
```

## Entity States

### Agent States

```python
agent.state
├─ IDLE (no task, waiting)
├─ ASSIGNED (has task, not started)
├─ MOVING (en route to location)
├─ WORKING (performing task)
├─ BREAK (resting)
└─ CHARGING (recharging energy/battery)
```

### Order States

```python
order.state
├─ PENDING (created, not processed)
├─ PICKING (items being picked)
├─ PICKED (all items picked)
├─ PACKING (being packed)
├─ PACKED (ready to ship)
├─ SHIPPED (out the door)
└─ CANCELLED (rare, but possible)
```

### Task States

```python
task.state
├─ CREATED (just created)
├─ ASSIGNED (given to agent)
├─ IN_PROGRESS (agent working on it)
├─ COMPLETED (done)
├─ ABANDONED (agent gave up)
└─ FAILED (error, couldn't complete)
```

## Domain Events

Entities emit events when important things happen:

```python
# Agent events
AgentMoved(agent, from_location, to_location, timestamp)
AgentPicked(agent, product, quantity, location, timestamp)
AgentDropped(agent, product, location, timestamp)
AgentTookBreak(agent, timestamp)
AgentCompletedTask(agent, task, timestamp)

# Order events
OrderCreated(order, timestamp)
OrderPicked(order, timestamp)
OrderPacked(order, timestamp)
OrderShipped(order, timestamp)  # Generates global reward!

# Task events
TaskAssigned(task, agent, timestamp)
TaskCompleted(task, agent, timestamp)
TaskAbandoned(task, agent, reason, timestamp)

# Inventory events
StockLow(product, location, quantity, threshold, timestamp)
Stockout(product, location, timestamp)
Replenished(product, location, quantity, timestamp)
```

These events are used by:
- **Simulation Engine**: Track what's happening
- **Metrics System**: Measure performance
- **Q-Learning**: Generate rewards
- **Blackboard**: Record patterns

## Example Usage

### Simple Scenario

```python
# Create warehouse
warehouse = Warehouse("Paris_DC")

# Configure layout
warehouse.add_location(Location("A", "1", "1", position=(5, 5, 0)))
warehouse.add_location(Location("A", "1", "2", position=(5, 5, 1)))
warehouse.add_location(Location("PACKING", "-", "-", position=(20, 10, 0)))

# Add products
widget = Product("ABC123", "Widget", weight=1.0)
warehouse.get_location("A-1-1").store(widget, quantity=50)

# Add agents
agent = Agent("A001", role="picker")
warehouse.add_agent(agent)

# Create order
order = CustomerOrder("ORD-001")
order.add_product(widget, quantity=2)

# Simulate
simulation = Simulation(warehouse)
simulation.add_order(order)
simulation.run(duration=hours(1))

# Results
print(f"Orders completed: {simulation.metrics.orders_completed}")
print(f"Agent distance: {agent.total_distance}m")
```

### Advanced Scenario (Digital Twin)

```python
# Import from real warehouse data
warehouse = DigitalTwin.from_real_warehouse(
    name="Paris_DC",
    layout_file="warehouse_layout.csv",
    inventory_file="inventory.csv",
    agent_config="staffing.yaml"
)

# Simulate Black Friday
black_friday_orders = OrderGenerator.from_history(
    file="black_friday_2023.csv"
)

simulation = Simulation(warehouse)
simulation.add_orders(black_friday_orders)

# Add observers
simulation.observe(OptimizationObserver())
simulation.observe(BottleneckDetector())

# Run and analyze
simulation.run(duration=days(1))
analysis = simulation.analyze()

analysis.get_bottlenecks()
# → "Zone A-3: 40% of delays"

analysis.suggest_improvements()
# → "Add 2 pickers to Zone A during 14:00-16:00"
# → "Relocate packing station to reduce travel"
```

## Benefits of Domain-Driven Entities

### 1. Readability

Code reads like warehouse operations:
```python
agent.pick(product, from_location)  # Clear
agent.move_to(location)              # Clear
order.ship()                         # Clear
```

vs technical approach:
```python
agent.execute_action(PICK_ACTION, state)  # Abstract
agent.transition(POSITION_STATE, location)  # Technical
order.mark_status(SHIPPED_STATUS)          # Generic
```

### 2. Debuggability

When something goes wrong:
```python
# Check entity state
agent.location          # Where is agent?
agent.current_task      # What is agent doing?
agent.fatigue           # Is agent tired?
agent.load              # Is agent overloaded?

# Check warehouse state
warehouse.get_location("A-1-2").products  # What's stored?
warehouse.get_available_agents("picker")  # Who's available?
```

### 3. Testability

Test business logic directly:
```python
def test_agent_cannot_carry_over_capacity():
    agent = Agent("A001", max_capacity=10)
    product = Product("Heavy", weight=15)

    assert not agent.can_carry(product)
    assert product.requires_equipment()

def test_low_stock_triggers_replenishment():
    warehouse = Warehouse("Test")
    location = warehouse.get_location("A-1-2")
    location.store(Product("ABC123"), quantity=2)  # Below threshold

    tasks = warehouse.check_replenishment()
    assert len(tasks) == 1
    assert tasks[0].type == "replenish"
```

### 4. Extensibility

Add new entity types easily:
```python
class Drone(Agent):
    def __init__(self, id, **kwargs):
        super().__init__(id, role="drone", **kwargs)
        self.flight_height = 5.0

    def fly_to(self, location):
        # Drone-specific logic
        pass

warehouse.add_agent(Drone("D001"))
```

### 5. Documentation as Code

Entity definitions serve as documentation:
```python
class Agent:
    """A person or vehicle that performs work in the warehouse.

    An Agent can be human (picker, stocker) or mechanical (forklift, drone).
    Agents have capabilities, location, load, and learn through experience.

    Attributes:
        id: Unique identifier
        name: Human-readable name
        role: Job function (picker, stocker, forklift, etc.)
        location: Current Location
        load: Products currently carrying
        fatigue: Energy level (0-1) for humans
        energy: Battery level (0-1) for vehicles

    Example:
        >>> agent = Agent("A001", name="Jean", role="picker")
        >>> agent.assign(task)
        >>> agent.complete_task()
    """
```

## Design Principles

### 1. Single Responsibility

Each entity has ONE clear purpose:
- **Warehouse**: Container and coordinator
- **Location**: Storage space
- **Agent**: Worker/Actor
- **Product**: Item
- **Task**: Unit of work
- **Order**: Customer request

### 2. Rich Behavior, Simple State

Entities are **behavior-rich** but have **simple state**:
```python
# Simple state (just data)
agent.location      # Position
agent.fatigue       # 0-1 float
agent.load          # List[Product]

# Rich behavior (methods)
agent.pick(product, location)       # Complex logic
agent.plan_route(to_location)        # Complex logic
agent.decide()                       # Complex Q-learning
```

### 3. Real-World Mapping

Every entity maps to something real:
```python
Warehouse  → Real building
Location   → Physical shelf/bin
Agent      → Employee or vehicle
Product    → Real SKU
Task       → Work order
Order      → Customer order
```

This makes the codebase intuitive for domain experts.

### 4. Testable in Isolation

Each entity can be tested independently:
```python
# Test Location without Warehouse
location = Location("A", "1", "2", position=(5, 3, 2))
assert location.is_empty()

# Test Product without Warehouse
product = Product("ABC123", weight=1.5)
assert product.volume == 0.003

# Test Agent without Warehouse
agent = Agent("A001", role="picker")
task = Task(type="pick", product=product)
agent.assign(task)
assert agent.current_task == task
```

## Summary

The Domain Model uses **warehouse entities as first-class objects**:

| Entity | Purpose | Key Behavior |
|--------|---------|--------------|
| **Warehouse** | Container | manage(layout, agents, inventory) |
| **Location** | Storage | store(), remove(), is_occupied() |
| **Agent** | Worker | pick(), move(), take_break() |
| **Product** | Item | properties, requirements |
| **Task** | Work | assign(), complete() |
| **Order** | Request | create_tasks(), ship() |
| **Equipment** | Tool | use_by(agent), degrade() |

**Benefits**:
- ✅ Intuitive (domain language)
- ✅ Simple (few classes)
- ✅ Powerful (rich behavior)
- ✅ Extensible (easy to add entities)
- ✅ Testable (isolated testing)
- ✅ Documented (self-documenting)

This Domain Model is the foundation for the entire simulation framework.
