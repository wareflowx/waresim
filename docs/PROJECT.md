# Waresim - Warehouse Digital Twin & Simulation Framework

## Overview

**Waresim** is a **Python package** for warehouse simulation and digital twin creation. It provides a simple yet powerful framework for modeling warehouse operations, simulating autonomous agents, and discovering innovative operational strategies through reinforcement learning.

The goal is to create an **exceptional tool** for warehouse optimization while keeping the package **minimal in size** and **simple to use**.

## Project Vision

### Core Concept

Waresim is a **domain-driven framework** where warehouse concepts are first-class objects:

```python
# Simple, intuitive usage
warehouse = Warehouse("Paris_DC")
agent = Agent("A001", name="Jean", role="picker")
product = Product("ABC123", "Widget Pro", weight=1.5)
location = Location(aisle="A", shelf="1", level="2")

agent.pick(product, from_location=location)
order.ship()  # All agents rewarded
```

### Key Capabilities

- **Digital Twin**: Import real warehouse data and simulate scenarios
- **Autonomous Agents**: ~100 intelligent agents that learn and adapt
- **Reinforcement Learning**: Agents discover optimal strategies through Q-learning
- **Long-term Simulations**: Run accelerated simulations (months/years)
- **Scenario Testing**: Black Friday, peak seasons, supply chain disruptions
- **Optimization Discovery**: AI discovers patterns humans might miss

### Target Use Cases

1. **Warehouse Optimization**: Test layouts, staffing, and processes
2. **Digital Twin**: Import real warehouse data and simulate changes
3. **Strategy Discovery**: AI discovers innovative operational patterns
4. **Training**: Train warehouse managers in risk-free environment
5. **Planning**: Test "what-if" scenarios before implementation

### Key Principles

1. **Domain-Driven**: Code reads like warehouse domain language
2. **Entity-Centric**: Simple objects (Warehouse, Agent, Product, Location)
3. **Exceptional, Minimal**: Powerful core with < 7,000 lines of Python
4. **Extensible**: Easy to add new entities, strategies, capabilities
5. **Production-Ready**: Robust, tested, well-documented

## Architecture

### Domain-Driven Entity Model

```
┌─────────────────────────────────────────────────────────────┐
│                     Domain Entities                          │
│  Warehouse, Agent, Product, Location, Task, Order, Equipment    │
│  (Simple, intuitive, business-focused)                      │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                   Simulation Layer                           │
│  Simulation, Clock, EventManager, WaveManager              │
│  (Orchestrates entities over time)                           │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                    Learning Layer                           │
│  QTable, QLearning, Blackboard, AgentMemory                 │
│  (Agent intelligence and knowledge sharing)                    │
└─────────────────────────────────────────────────────────────┘
                              ↓ uses
┌─────────────────────────────────────────────────────────────┐
│                  Infrastructure Layer                         │
│  Config, Logging, Metrics, Checkpoint, Persistence          │
│  (Cross-cutting technical capabilities)                        │
└─────────────────────────────────────────────────────────────┘
```

### Core Entities

| Entity | Purpose | Example |
|--------|---------|---------|
| **Warehouse** | Container/facility | `Warehouse("Paris_DC")` |
| **Location** | Storage position | `Location(aisle="A", shelf="1", level="2")` |
| **Agent** | Worker/vehicle | `Agent("A001", name="Jean", role="picker")` |
| **Product** | Item | `Product(sku="ABC123", name="Widget", weight=1.5)` |
| **Task** | Unit of work | `Task(type="pick", product=product, quantity=2)` |
| **Order** | Customer request | `CustomerOrder(id="ORD-001", customer="Acme")` |
| **Equipment** | Tools/vehicles | `Equipment(type="forklift", id="F001")` |

## Documentation

### Conceptual Design (Complete)

**Domain & Architecture**:
- [`domain-model.md`](./domain-model.md) - Core entities (Warehouse, Agent, Product, Location, Task, Order)
- [`layered-architecture.md`](./layered-architecture.md) - Layer structure and responsibilities
- [`design-patterns.md`](./design-patterns.md) - Patterns used in the framework

**Conceptual Guides**:
- [`concepts/01-agents.md`](./concepts/01-agents.md) - Agent types, capabilities, lifecycle
- [`concepts/02-environment.md`](./concepts/02-environment.md) - 3D Grid, physics, zones, time
- [`concepts/03-knowledge-management.md`](./concepts/03-knowledge-management.md) - Memory, Blackboard, learning
- [`concepts/04-decision-making.md`](./concepts/04-decision-making.md) - Q-learning, rewards, state representation
- [`concepts/05-warehouse-operations.md`](./concepts/05-warehouse-operations.md) - WMS, tasks, operations
- [`concepts/06-metrics-and-evaluation.md`](./concepts/06-metrics-and-evaluation.md) - Success metrics and analysis
- [`concepts/07-architecture-overview.md`](./concepts/07-architecture-overview.md) - High-level architecture summary
- [`concepts/08-order-management.md`](./concepts/08-order-management.md) - Order generation and wave management
- [`concepts/09-configuration-and-debugging.md`](./concepts/09-configuration-and-debugging.md) - Configuration, debugging, error handling
- [`concepts/10-architecture-and-extensibility.md`](./concepts/10-architecture-and-extensibility.md) - Extensibility and technical design
- [`concepts/README.md`](./concepts/README.md) - Guide to all concept documents

## Package Structure

```
waresim/
├── __init__.py                 # Public API exports
├── domain/                     # Domain Layer (~2,000 lines)
│   ├── warehouse.py
│   ├── agent.py
│   ├── products.py
│   ├── locations.py
│   ├── tasks.py
│   ├── orders.py
│   └── equipment.py
├── simulation/                 # Simulation Layer (~1,500 lines)
│   ├── simulation.py
│   ├── clock.py
│   ├── events.py
│   └── task_manager.py
├── learning/                   # Learning Layer (~1,000 lines)
│   ├── q_learning.py
│   ├── q_table.py
│   ├── blackboard.py
│   └── memory.py
├── infrastructure/             # Infrastructure Layer (~1,000 lines)
│   ├── config.py
   ├── logging.py
   ├── metrics.py
│   └── checkpoint.py
└── cli/                        # CLI tool (~500 lines)
    └── main.py

**Total**: ~6,000 lines of Python code
```

## Usage Examples

### Simple Simulation

```python
from waresim import Warehouse, Agent, Simulation

# Create warehouse
warehouse = Warehouse("Paris_DC")
warehouse.add_location(Location(aisle="A", shelf="1", level="2"))

# Add agent
agent = Agent("A001", name="Jean", role="picker")
warehouse.add_agent(agent)

# Run simulation
sim = Simulation(warehouse, config="config.yaml")
sim.run(days=7)

# Results
print(f"Orders completed: {sim.metrics.orders_completed}")
```

### Digital Twin from Real Data

```python
from waresim import DigitalTwin

# Import from real warehouse
warehouse = DigitalTwin.from_csv_files(
    layout="warehouse_layout.csv",
    inventory="inventory.csv",
    staff="staffing.csv"
)

# Simulate Black Friday scenario
orders = OrderGenerator.from_history("black_friday_2023.csv")

sim = Simulation(warehouse)
sim.add_orders(orders)
sim.run(days=1)

# Analysis
analysis = sim.analyze()
analysis.get_bottlenecks()
analysis.suggest_improvements()
```

## Target Metrics

### Package Quality

| Metric | Target |
|--------|--------|
| **Lines of Code** | < 7,000 lines |
| **Public Classes** | < 20 entities |
| **Dependencies** | < 10 external packages |
| **Test Coverage** | > 80% |
| **Documentation** | 100% public API documented |

### Usage Goals

| Goal | Target |
|------|--------|
| **Simple scenario** | < 20 lines of code |
| **Advanced scenario** | < 100 lines of code |
| **Installation** | `pip install waresim` |
| **Learning curve** | < 1 hour for basics |

## Next Steps

1. ✅ **Conceptual Design** - COMPLETE
   - All domain entities defined
   - Architecture finalized
   - Patterns selected
   - Decisions documented

2. **Technical Design** (IN PROGRESS)
   - Define module structure
   - Specify class APIs
   - Design data structures
   - Plan testing strategy

3. **Core Implementation**
   - Domain layer (entities)
   - Simulation layer (orchestration)
   - Learning layer (Q-learning)
   - Infrastructure (config, logging, metrics)

4. **Documentation**
   - API documentation
   - Tutorials and examples
   - User guide
   - Developer guide

5. **Testing & Refinement**
   - Unit tests
   - Integration tests
   - Performance optimization
   - Real-world validation

---

**Status**: Conceptual design COMPLETE. Ready for technical design and implementation phase.

**Last updated**: 2026-01-23
**Version**: 0.1.0-conceptual
