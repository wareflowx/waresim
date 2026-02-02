# Concepts Documentation

This directory contains conceptual documentation for the Warehouse Simulation Core project. These documents explain the reasoning, design decisions, and architecture without going into implementation details.

## Document Overview

### [01-agents.md](./01-agents.md)
Explores the autonomous agents that operate in the warehouse environment.
- Agent types and capabilities
- Physical and cognitive attributes
- Agent lifecycle (birth, learning, death)
- Decision-making processes
- Fatigue, energy, and autonomy
- Communication constraints

**Key insight**: Agents are autonomous entities that learn through experience, balancing personal objectives with collective warehouse goals.

### [02-environment.md](./02-environment.md)
Describes the 3D warehouse environment where agents operate.
- Grid 3D spatial structure
- Physical simulation (movement, collisions)
- Continuous time model
- Random events and disruptions
- Equipment distribution
- Warehouse zones

**Key insight**: The environment is a realistic 3D space with physics, not a graph or abstract representation. This creates genuine spatial and temporal constraints.

### [03-knowledge-management.md](./03-knowledge-management.md)
Explains how agents learn, remember, and share information.
- Local episodic memory (Q-learning)
- Shared knowledge base (Blackboard pattern)
- Knowledge categories (spatial, task, product, agent)
- Knowledge lifecycle (create, reinforce, decay)
- Learning mechanisms (Blackboard, observation, mentorship)

**Key insight**: Dual memory system—individual learning dies with agents, but collective knowledge persists. Enables both personal expertise and organizational memory.

### [04-decision-making.md](./04-decision-making.md)
Details how agents make decisions and learn.
- Q-learning fundamentals
- State and action representations
- Dual reward functions (local + global)
- Exploration vs exploitation strategies
- Task selection autonomy
- Long-term learning dynamics

**Key insight**: Agents use reinforcement learning to optimize both personal performance and warehouse success. They can ignore WMS orders and discover their own strategies.

### [05-warehouse-operations.md](./05-warehouse-operations.md)
Describes warehouse operations and the Fake WMS.
- Fake WMS task generation
- Task types (picking, replenishment, receiving, shipping, returns)
- Order lifecycle and task decomposition
- Demand patterns (temporal, seasonal)
- Equipment management
- Work zones and specialization

**Key insight**: The Fake WMS generates tasks but agents are autonomous—they can ignore, prioritize differently, or invent their own approaches.

### [06-metrics-and-evaluation.md](./06-metrics-and-evaluation.md)
Defines success metrics and evaluation approaches.
- Primary metric: Orders shipped per day
- Secondary metrics (cycle time, utilization, distance)
- Learning metrics (convergence, exploration)
- Emergent behavior patterns
- Comparative analysis
- Success criteria

**Key insight**: Metrics drive agent behavior. The primary metric (orders/day) aligns individual goals with collective success, enabling emergent cooperation.

### [07-architecture-overview.md](./07-architecture-overview.md)
High-level system architecture and data flows.
- Component responsibilities
- Data flows (task, learning, knowledge)
- Time and scale considerations
- Key design principles
- Expected emergent behaviors
- Success criteria and open questions

**Key insight**: The system combines autonomous agents, a shared environment, and collective knowledge to discover innovative warehouse strategies.

### [08-order-management.md](./08-order-management.md)
Advanced order and wave management system.
- Order Generator (customer orders, arrival patterns)
- Wave Manager (grouping orders into waves)
- Wave generation strategies (time-based, zone-based, hybrid)
- Adaptive wave management
- Feedback loops (agents → Blackboard → Wave Manager)
- Task decomposition and prioritization
- Replenishment management

**Key insight**: Wave management is a critical component that creates realistic work patterns. Agents learn to anticipate waves and optimize their behavior accordingly.

### [09-configuration-and-debugging.md](./09-configuration-and-debugging.md)
Configuration, debugging, error handling, and checkpointing.
- YAML-based configuration
- Three-level debugging (logs, 2D visualization, JSON snapshots)
- Configurable error modes (strict, tolerant, debug)
- Fallback strategies for common errors
- Full state checkpointing (save/load)
- Experiment versioning and tracking
- Performance profiling

**Key insight**: Comprehensive tooling for development, debugging, and running long simulations with recovery capabilities.

### [10-architecture-and-extensibility.md](./10-architecture-and-extensibility.md)
System architecture, extensibility, and technical design.
- Asynchronous event-driven architecture
- Agent class hierarchy and extensibility
- Mixins for code reuse
- Adding new agent types, knowledge types, task types
- Plugin system (optional)
- Simulation isolation and parallelism
- Data storage strategies
- Technology stack and design principles

**Key insight**: The system is designed for extensibility. New agent types, capabilities, and behaviors can be added without modifying the core system.

### [11-pathfinding.md](./11-pathfinding.md) (NEW)
Advanced pathfinding algorithms for efficient agent navigation.
- A* algorithm implementation
- Dynamic replanning and local repair
- Congestion-aware pathfinding
- Hierarchical pathfinding for large warehouses
- Path caching strategies
- Integration with agent decision-making
- Performance optimization and testing

**Key insight**: A* pathfinding dramatically improves agent efficiency by finding optimal routes, avoiding obstacles, and minimizing distance traveled—directly impacting the primary metric (orders/day).

## ⚠️ Critical Analysis

### [architecture-analysis.md](../architecture-analysis.md) (NEW - MUST READ)
**Critical gap analysis before implementation begins.**

This document identifies **10 critical gaps** in the current architecture that MUST be addressed before implementation:

**Critical Gaps (Must Fix)**:
1. ❌ Simulation loop not fully defined (non-deterministic behavior risk)
2. ❌ Event system not implemented (no way to distribute rewards/metrics)
3. ❌ State management undefined (crashes and corruption risk)
4. ❌ DigitalTwin import not specified (blocks key use case)
5. ❌ Reward distribution logic undefined (Q-learning cannot work)

**Important Gaps**:
6. ⚠️ A* integration unclear (A* cannot be used)
7. ⚠️ State representation underspecified (Q-learning undefined)
8. ⚠️ Blackboard read/write patterns undefined (social learning broken)

**Recommendation**: Read this document BEFORE starting implementation. Fixing these gaps during design costs ~18 days. Fixing during implementation costs 3-5× more.

**Impact**: Without addressing these gaps, the system will be non-deterministic, broken, or require significant rework.

## Design Philosophy

### Autonomy First
Agents are not rule-followers. They are autonomous decision-makers that can ignore the WMS, set their own priorities, and discover novel approaches.

### Realistic Constraints
Agents face genuine physical constraints (time, space, fatigue, equipment contention). This creates interesting optimization problems, not trivial solutions.

### Collective Intelligence
Individual learning + shared knowledge = organizational intelligence. Like real companies, the system knows more than any single agent.

### Emergent Innovation
We don't program optimal strategies. We create conditions where agents discover them. The goal is observing and transferring emergent innovations.

## How to Read These Documents

### For Understanding the Project
Read in order: 01 → 02 → 03 → 04 → 05 → 06 → 07

This follows the logical flow: agents → environment → learning → decision-making → operations → metrics → architecture

### For Reference
Each document is self-contained. Jump to any topic of interest.

### For Implementation
These documents provide the conceptual foundation. Implementation details will be in separate technical documentation.

### Recommended Reading Path

**Beginner** (Understand the system):
1. 07-architecture-overview.md (big picture)
2. 01-agents.md (who operates in the warehouse)
3. 02-environment.md (where they operate)
4. 08-order-management.md (what work they do)

**Intermediate** (Deep dive into learning):
5. 04-decision-making.md (how agents decide - UPDATED with rewards, Q-learning, state representation, memory management)
6. 03-knowledge-management.md (how they learn - UPDATED with initialization)

**Advanced** (Implementation and operations):
7. 05-warehouse-operations.md (operational details)
8. 06-metrics-and-evaluation.md (measuring success)
9. 09-configuration-and-debugging.md (running simulations - UPDATED with config vs code)
10. 10-architecture-and-extensibility.md (extending the system)
11. 11-pathfinding.md (NEW - A* pathfinding for optimal navigation)

**Key Updates**:
- 04-decision-making.md: Complete reward system with exact values, tabular Q-learning, compact state representation, Q-table memory management
- 03-knowledge-management.md: Three-phase agent initialization (instincts + blackboard + observation)
- 09-configuration-and-debugging.md: Configuration vs code boundary (3 levels)

## Key Decisions Made

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| **Learning algorithm** | Tabular Q-Learning with state hashing | Simple, proven, interpretable, no DL dependencies |
| **State representation** | Bucketized compact state (~20 features) | Reduces 90M theoretical states to 1-10M practical |
| **Q-table memory** | LRU + frequency filter + age filter (2M max) | Prevents unbounded growth, removes noise and stale states |
| **Reward values** | Exact numeric values defined | Local: ±10 range, Global: ±20, 1.0:0.5 ratio |
| **Spatial structure** | Grid 3D with physical inventory | Natural fit for warehouses, simple, efficient |
| **Time model** | Continuous asynchronous | Realistic, enables natural agent behavior |
| **Agent communication** | Blackboard only | Simple, enables social learning without complexity |
| **Agent lifespan** | Limited (6-12 months), no transfer on death | Prevents stagnation, enables innovation, forces relearning |
| **Task granularity** | Fine-grained (one item = one task) | Enables flexible behavior and grouping |
| **Exploration** | Adaptive epsilon (age + performance) | Young explore, old exploit, struggling re-explore |
| **Knowledge persistence** | Individual dies, collective survives | Mirrors real organizations, enables evolution |
| **Agent vision** | 5-cell radius, obstacles block vision | Realistic perception, enables anticipation |
| **Equipment placement** | Agents free to place anywhere | Creates emergent optimization problems |
| **Equipment finding** | Vision only (no global broadcast) | Creates search behavior, spatial memory value |
| **Position conflicts** | First-come-first-served | Simple, fair, creates natural queuing |
| **Inventory** | Physical items in cells, decrement on pick | Realistic stock management, stockouts possible |
| **Replenishment** | Threshold-based (configurable) | Triggered by low stock (default < 5) |
| **Wave management** | Hybrid strategies + adaptive parameters | Balances multiple optimization goals |
| **Wave feedback** | Via Blackboard (agents write, WM reads) | Consistent architecture, aggregated signals |
| **Blackboard storage** | In-memory + periodic JSON save (every 5 min) | Performance + persistence balance |
| **Checkpointing** | Full state, compressed pickle (~2-3 MB) | Complete recovery, manageable size |
| **Simulation execution** | Asynchronous event-driven | Natural continuous time, efficient |
| **Configuration** | YAML files | Human-readable, versionable, reproducible |
| **Config vs Code** | 3 levels: Fixed (code) + Configurable (YAML) + Extensible (hooks) | Clear separation, easy extension |
| **Debugging** | 3-level (logs + 2D viz + JSON snapshots) | Progressive complexity, flexible analysis |
| **Error handling** | Configurable modes + fallbacks | Dev (strict/debug) vs prod (tolerant) |
| **Experiment tracking** | Naming + database + git | Multi-faceted tracking and comparison |
| **Extensibility** | Abstract base class + mixins | Open for extension, closed for modification |
| **Simulation isolation** | Complete independence | Parallel execution, no interference |
| **Agent initialization** | 3-phase: Instincts + Blackboard + Observation | Accelerates learning while preserving potential |

## Open Questions

These documents capture the current design direction. Most conceptual decisions are complete. Remaining questions that will be answered during technical design and implementation include:

1. **Exact Q-table implementation details**: Data structures for efficient lookup and updates
2. **Action space finalization**: Complete list of all possible actions per agent type
3. **Performance optimization**: Profiling and tuning for 100+ agents
4. **Blackboard schema refinement**: Exact data structures for each knowledge category
5. **Wave Manager parameter tuning**: Optimal initial values for adaptive parameters
6. **Initial instinct coverage**: Complete list of pre-wired behaviors

**Note**: These are implementation details, not conceptual decisions. The architecture and design are complete.

## Implementation Status

### ✅ Complete (Conceptual Design)

- **Architecture**: All major components defined
- **Agents**: Types, capabilities, lifecycle, learning
- **Environment**: 3D Grid, physics, time, zones
- **Knowledge Management**: Blackboard, learning, sharing
- **Decision Making**: Q-learning, rewards, exploration, state representation
- **Operations**: WMS, waves, tasks, replenishment
- **Metrics**: Success criteria, evaluation
- **Configuration**: YAML structure, debugging, error handling
- **Extensibility**: Agent classes, plugins, hooks

### 🔄 Next Steps (Technical Design & Implementation)

1. **Technical Design**:
   - Define data structures (classes, schemas)
   - Specify APIs and interfaces
   - Design module architecture
   - Plan testing strategy

2. **Core Implementation**:
   - Environment (Grid 3D, physics)
   - Agent base class and Q-learning
   - Blackboard and knowledge management
   - Simulation engine (event-driven)

3. **Operations Implementation**:
   - WMS and wave manager
   - Order generator
   - Task system
   - Equipment management

4. **Tooling Implementation**:
   - Configuration loader (YAML)
   - Logging and metrics
   - Checkpointing
   - Debugging tools

5. **Testing and Refinement**:
   - Unit tests
   - Integration tests
   - Initial simulations
   - Performance optimization
   - Behavior observation and tuning

---

**Last updated**: 2026-01-23
**Status**: ✅ Conceptual design COMPLETE - All major decisions made
**Ready for**: Technical design and implementation phase

**Documentation**: 11 concept documents covering all aspects of the warehouse simulation system
**Total decisions**: 50+ design decisions documented and justified
**Advanced algorithms**: A* pathfinding with dynamic replanning and congestion awareness

