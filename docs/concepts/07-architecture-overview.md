# Architecture Overview

## System Purpose

This project builds a **warehouse simulation core** where autonomous agents discover optimal operational strategies through reinforcement learning. The goal is to observe emergent behaviors and transfer innovations to real-world warehouses.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Simulation Engine                         │
│  - Time management (continuous, 60× accelerated)            │
│  - Event scheduling and processing                          │
│  - Data collection and metrics                              │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Fake WMS      │  │  3D Environment │  │ Shared          │
│                 │  │                 │  │ Knowledge Base  │
│ - Task gen      │  │ - Grid 3D       │  │                 │
│ - Priorities    │  │ - Physics       │  │ - Spatial facts │
│ - Demand patterns│  │ - Collisions    │  │ - Task patterns │
└─────────────────┘  └─────────────────┘  │ - Product info  │
                            │              │ - Agent info    │
                            └──────────────┴─────────────────┘
                                      │
                            ┌─────────▼─────────┐
                            │   Agent Manager   │
                            │                   │
                            │  ~100 agents      │
                            │  - Lifecycle      │
                            │  - Communication  │
                            │  - Scheduling     │
                            └───────────────────┘
                                      │
         ┌────────────────────────────┼────────────────────────────┐
         ▼                            ▼                            ▼
┌─────────────────┐          ┌─────────────────┐          ┌─────────────────┐
│   Pickers       │          │  Stockers       │          │  Forklifts      │
│                 │          │                 │          │                 │
│ - Q-learning    │          │ - Q-learning    │          │ - Q-learning    │
│ - Local memory  │          │ - Local memory  │          │ - Local memory  │
│ - Task queue    │          │ - Task queue    │          │ - Task queue    │
│ - Fatigue       │          │ - Fatigue       │          │ - Battery       │
└─────────────────┘          └─────────────────┘          └─────────────────┘
```

## Core Components

### 1. Simulation Engine

**Responsibilities**:
- Manage continuous time flow
- Schedule and execute events
- Coordinate all components
- Collect metrics and logs
- Handle save/load functionality

**Key features**:
- Continuous time (not tick-based)
- Event-driven architecture
- Configurable time acceleration (default 60×)
- Long-running support (months/years of simulation)

### 2. Fake WMS (Warehouse Management System)

**Responsibilities**:
- Generate realistic tasks (picking, replenishment, etc.)
- Assign task priorities
- Manage order lifecycle
- Simulate demand patterns

**Key features**:
- Non-binding recommendations (agents can ignore)
- Temporal patterns (daily, weekly, seasonal)
- Random events (spikes, lulls, disruptions)
- Configurable strategies (FIFO, LIFO, priority-based)

### 3. 3D Environment

**Responsibilities**:
- Represent warehouse layout (Grid 3D)
- Manage physical objects (items, equipment)
- Handle movement and collisions
- Track agent positions

**Key features**:
- Grid-based spatial data structure
- Realistic physics (speed, acceleration)
- Zone management (receiving, picking, shipping, etc.)
- Equipment locations and availability

### 4. Shared Knowledge Base (Blackboard)

**Responsibilities**:
- Store collective knowledge
- Enable knowledge sharing
- Maintain fact confidence scores
- Handle knowledge lifecycle (create, reinforce, decay)

**Key features**:
- Structured knowledge categories
- Confidence-weighted facts
- Automatic decay of stale knowledge
- Persistent across agent generations

### 5. Agent Manager

**Responsibilities**:
- Create and destroy agents
- Schedule agent updates
- Handle agent communication
- Manage agent lifecycle

**Key features**:
- Supports ~100 concurrent agents
- Continuous agent birth/death (rotation)
- Agent observation (for learning)
- No direct agent-to-agent messaging

### 6. Agents

**Each agent has**:
- **Decision system**: Q-learning with exploration/exploitation
- **Local memory**: Episodic experiences
- **Physical state**: Position, load, fatigue, energy
- **Task queue**: Personal WMS-assigned tasks
- **Equipment access**: Can use/pickup/drop equipment

**Agent types**:
- Pickers (order fulfillment)
- Stockers (replenishment)
- Receivers (incoming goods)
- Shippers (outbound orders)
- Return handlers (returns processing)
- Coordinators (optional, high-level decisions)

## Data Flow

### Task Flow

```
WMS generates task
    ↓
Task added to agent queues
    ↓
Agent observes task (in state)
    ↓
Agent decides: accept, defer, or ignore
    ↓
If accepted: Agent plans and executes
    ↓
Agent completes task (or abandons)
    ↓
Agent receives reward (local + global)
    ↓
Agent updates Q-values
    ↓
Agent may write to Blackboard
```

### Learning Flow

```
Agent acts
    ↓
Observes outcome
    ↓
Receives reward
    ↓
Updates Q-value (personal learning)
    ↓
If valuable: writes to Blackboard (shared learning)
    ↓
Other agents read Blackboard (social learning)
    ↓
Other agents observe successful agents (imitation)
```

### Knowledge Flow

```
Agent discovers pattern
    ↓
Writes fact to Blackboard
    ↓
Other agents read fact
    ↓
Other agents validate fact
    ↓
If confirmed: confidence increases
    ↓
If contradicted: confidence decreases
    ↓
Old facts decay over time
    ↓
Very low confidence facts removed
```

## Time and Scale

### Time Management

- **Continuous time**: Events at precise timestamps
- **Acceleration**: 1 real second = 1 simulated minute (60×)
- **Adjustable**: Can increase for faster simulation
- **Long-running**: Months/years of simulated time

### Scale

- **Agents**: ~100 concurrent agents
- **Warehouse**: 50×100m typical (configurable)
- **Duration**: 6-12 month agent lifespans
- **Tasks**: Thousands per day (depends on warehouse size)

### Performance Targets

- **Single machine**: No distributed computing needed
- **Python**: Full Python stack
- **Manageable complexity**: Not a massive project

## Key Design Principles

### 1. Agent Autonomy

Agents are **free to ignore WMS orders**. They can:
- Choose which tasks to perform
- Decide their own priorities
- Take breaks when appropriate
- Switch activities mid-task
- Help other agents voluntarily

**Why**: True autonomy enables discovery of novel strategies. Agents may find better approaches than programmed WMS rules.

### 2. Dual Objectives

Each agent optimizes **both**:
- **Local objectives**: Personal performance (tasks completed, efficiency)
- **Global objectives**: Warehouse performance (orders/day)

**Why**: Creates realistic tension between self-interest and collective good. Enables emergent cooperation.

### 3. Continuous Learning

Agents learn **continuously** through:
- **Reinforcement learning**: Q-values update with experience
- **Social learning**: Observation of other agents
- **Collective memory**: Reading/writing Blackboard
- **Lifelong learning**: No fixed convergence point

**Why**: Warehouses change over time. Agents must adapt, not just converge once.

### 4. Knowledge Persistence

**Individual knowledge dies with agents** (Q-values, local memory)
**Collective knowledge persists** (Blackboard facts)

**Why**: Mirrors real organizations. Corporate knowledge survives employee turnover. But new employees bring fresh perspectives (innovation).

### 5. Realistic Constraints

Agents face **realistic physical constraints**:
- Movement takes time (no teleportation)
- Fatigue and energy limits
- Equipment contention
- Collision avoidance
- Break requirements

**Why**: Constraints create interesting optimization problems. Unconstrained agents would discover trivial but unrealistic strategies.

## Emergent Behaviors We Expect

### Specialization

Agents may develop specializations:
- "I'm a picker (focus on picking tasks)"
- "I work zone A (know it well)"
- "I use forklifts (prefer heavy tasks)"

### Cooperation

Agents may implicitly cooperate:
- Avoiding interference (different agents work different zones)
- Task handoffs (agent A picks, agent B packs)
- Load balancing (agents self-assign to reduce backlog)

### Innovation

Agents may discover novel strategies:
- Task grouping (do multiple picks in one trip)
- Strategic breaks (rest during slow periods)
- Equipment optimization (use equipment only when worth it)
- Route optimization (discover shortcuts)

### Adaptation

Agents adapt to:
- Demand patterns (anticipate peaks)
- Disruptions (reroute around blockages)
- Equipment failures (work without equipment)
- New agent arrivals (share knowledge)

## Success Criteria

### Technical Success

- Simulation runs stably for months of simulated time
- Agents learn and improve over time
- System is manageable (not overly complex)

### Behavioral Success

- Agents complete tasks reliably
- Orders ship at acceptable rate
- Emergent specialization visible
- Agents outperform simple baselines

### Innovation Success

- Agents discover novel strategies
- Strategies are interpretable
- Strategies beat conventional approaches
- Strategies transferable to real warehouses

## Open Questions and Future Work

### Architecture

1. **Exact Q-learning implementation**: Tabular or function approximation?
2. **State representation granularity**: How detailed?
3. **Action space size**: Full set or simplified?
4. **Collision detection**: Predictive or reactive?

### Behavior

1. **Exploration strategy**: Pure random or informed?
2. **Knowledge sharing**: What exactly is shared?
3. **Agent lifespan**: How long? How frequently replaced?
4. **Reward weights**: How to balance local vs global?

### Evaluation

1. **Baseline definition**: What are we comparing against?
2. **Transfer criteria**: When is a strategy ready for real world?
3. **Metric importance**: Secondary vs primary metric trade-offs?
4. **Behavior interpretation**: How do we explain what agents learned?

These questions will be answered through implementation and experimentation.
