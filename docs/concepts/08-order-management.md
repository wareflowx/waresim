# Order and Wave Management

## Overview

Warehouse operations are driven by customer orders that arrive continuously. To manage this complexity, the simulation uses a **three-tier architecture**: Order Generator → Wave Manager → Fake WMS. This system creates realistic patterns of work that agents must navigate.

## Order Generator

### Purpose

The Order Generator creates **customer orders** that arrive continuously over time, mimicking real-world demand patterns.

### Order Structure

```python
order = {
    'id': 'ORD-2024-001234',
    'type': 'express' | 'standard' | 'bulk' | 'priority',
    'customer_tier': 'gold' | 'silver' | 'bronze',
    'created_at': timestamp,
    'deadline': timestamp,  # Express = 2h, Standard = 24h, Bulk = 48h
    'items': [
        {'product_id': 'ABC', 'qty': 2, 'location': (x1, y1, z1)},
        {'product_id': 'DEF', 'qty': 1, 'location': (x2, y2, z2)}
    ],
    'shipping_region': region,  # For geographic prioritization
    'value': amount  # Order value for VIP prioritization
}
```

### Order Types

**Express Orders**:
- Deadline: 2 hours
- High priority
- Small quantities (1-5 items)
- Gold/Silver customers

**Standard Orders**:
- Deadline: 24 hours
- Normal priority
- Medium quantities (5-20 items)
- All customer tiers

**Bulk Orders**:
- Deadline: 48 hours
- Lower priority
- Large quantities (20+ items)
- Bronze customers typically

**Priority Orders**:
- VIP customers
- Rush deliveries
- Can interrupt normal flow

### Arrival Patterns

**Continuous Arrival**:
- Orders arrive continuously in real-time
- Not batched (that's the Wave Manager's job)
- Creates natural variability

**Temporal Patterns**:
- **Daily patterns**: Morning receiving (overnight deliveries), midday picking, afternoon shipping
- **Weekly patterns**: Monday high receiving, Friday urgent shipping
- **Seasonal patterns**: Holiday peaks, slow periods
- **Random events**: Sudden spikes, lulls, urgent VIP orders

```python
# Example arrival rate
base_rate = 20  # orders per hour
morning_multiplier = 1.5  # 9 AM-12 PM peak
evening_multiplier = 0.6  # After dinner lull
friday_multiplier = 1.3  # End-of-week rush
holiday_multiplier = 2.5  # Black Friday
```

## Wave Manager

### Purpose

The Wave Manager **groups orders into waves** to optimize warehouse operations. Waves are released to the WMS, which then decomposes them into tasks.

This is a **critical component** - real warehouses use wave management systems to balance workload, prioritize urgent orders, and optimize agent efficiency.

### Wave Structure

```python
wave = {
    'id': 'WAVE-2024-01-23-09:00',
    'released_at': timestamp,
    'orders': [order_ids],
    'wave_type': 'express' | 'standard' | 'mixed',
    'priority': 0.9,
    'zones': ['picking_A', 'picking_B'],  # Zones this wave targets
    'estimation': {
        'total_tasks': 150,
        'est_duration': '2 hours',
        'required_agents': 8
    }
}
```

### Wave Generation Strategies

#### 1. Time-Based Waves

```python
# Release a wave every hour
if current_time % 60 == 0:  # Every hour
    create_wave_from_pending_orders()
```

**Rationale**: Predictable, easy to plan for. Agents learn "wave comes at 9:00 AM".

#### 2. Zone-Based Waves

```python
# When enough orders accumulate for one zone
if count_orders_in_zone('picking_A') >= threshold:
    create_wave_for_zone('picking_A')
```

**Rationale**: Focuses work geographically. Reduces agent travel between zones.

#### 3. Deadline-Based Waves

```python
# Urgent orders approaching deadline
urgent_orders = get_orders_near_deadline()
if urgent_orders:
    create_express_wave(urgent_orders)
```

**Rationale**: Prioritizes time-sensitive orders. Prevents late shipments.

#### 4. Hybrid Approach (Recommended)

```python
create_wave(
    max_orders=100,
    max_time=2_hours,
    zones=['A', 'B'],
    include_express=True,
    balance_workload=True
)
```

**Combines**:
- Time constraints (don't wait too long)
- Size constraints (not too big/small)
- Zone optimization (focus geographically)
- Priority handling (always include express)
- Load balancing (distribute across agents)

### Wave Manager Learning

**Adaptive Parameters** (not full RL):

```python
class WaveManager:
    wave_size_target = 100        # Orders per wave
    wave_interval = 1.0           # Hours between waves
    express_threshold = 10        # Trigger express wave
    zone_saturation_threshold = 0.8

    def adjust_parameters(self):
        recent_performance = get_metrics()

        if recent_performance.throughput < target:
            self.wave_interval *= 0.95  # More frequent

        if recent_performance.backlog growing:
            self.wave_size_target *= 1.1  # Larger waves

        if recent_performance.agent_idle_rate high:
            self.wave_interval *= 1.05  # Less frequent
```

**Why not full RL?**
- Simpler rules with adaptive parameters
- More stable and predictable
- Easier to debug
- Still adapts to conditions

### Feedback Loop

**Agents → Blackboard → Wave Manager**:

```python
# Agent observes congestion
if agent.sees_congestion_in_zone('picking_A'):
    agent.write_to_blackboard({
        'type': 'spatial',
        'location': 'zone_picking_A',
        'info': 'congested',
        'severity': 0.9
    })

# Wave Manager reads Blackboard
if blackboard says 'zone_A congested':
    wave_manager.next_wave.exclude_zones(['zone_picking_A'])
    wave_manager.next_wave.focus_on(['zone_picking_B'])
```

**Why via Blackboard?**
- Consistent with architecture (no direct communication)
- Multiple agents can contribute (aggregated signal)
- Wave Manager reads like any other agent
- Bidirectional (Wave Manager can also write upcoming wave info)

## Fake WMS (Warehouse Management System)

### Purpose

The WMS receives waves and **decomposes them into atomic tasks** that agents can perform. It emits tasks to agent queues, but agents are **not obligated** to perform them.

### Task Generation

```python
# WMS receives wave
wave = Wave(id='WAVE-001', orders=[ORD1, ORD2, ORD3])

# Decompose each order into atomic tasks
for order in wave.orders:
    for item in order.items:
        task = {
            'id': f'TASK-{order.id}-{item.product_id}',
            'order_id': order.id,
            'wave_id': wave.id,
            'type': 'pick',
            'product_id': item.product_id,
            'qty': item.qty,
            'from_location': item.location,
            'to_location': assign_packing_station(),
            'priority': calculate_priority(order, wave),
            'deadline': order.deadline
        }
        emit_task_to_agents(task)
```

### Task Types

**Atomic Tasks** (smallest unit):

1. **Pick**: Retrieve one item from a location
2. **Replenish**: Restock one product at a location
3. **Receive**: Process incoming goods at dock
4. **Ship**: Move packed order to shipping dock
5. **Return**: Process one returned item

**Granularity**: One task = one item (or one action)

**Rationale**: Fine-grained tasks enable flexible agent behavior. Agents can group tasks intelligently, optimize routes, and develop their own strategies.

### Task Prioritization

```python
priority = (
    order_type_weight * 0.4 +      # Express > Standard
    customer_tier_weight * 0.2 +   # Gold > Bronze
    urgency_weight * 0.3 +         # Close to deadline
    wave_priority * 0.1            # Wave importance
)
```

**Standard priorities**:
- Shipping: 0.8-1.0 (critical)
- Picking: 0.6-0.9 (important)
- Receiving: 0.5-0.7 (time-sensitive)
- Replenishment: 0.3-0.6 (preventive)
- Returns: 0.2-0.5 (deferrable)

**Agent Autonomy**: Agents can completely ignore WMS priorities and make their own judgments.

### Replenishment Management

**Trigger: Low Stock Threshold**

```python
# Configurable threshold
replenishment_threshold = 5  # Trigger if stock < 5

# When stock drops below threshold
if cell['items']['ABC123'] < replenishment_threshold:
    wms.create_replenishment_task(
        product='ABC123',
        from_location='reserve_storage_R2',
        to_location=cell['location'],
        qty=restock_to_level  # Bring back up to 50 units
    )
```

**Stockout Handling**:

When agent arrives to pick item that's not there:
1. **Task fails** → Agent receives penalty
2. **Agent signals on Blackboard** → "Product ABC123 out of stock at location (5,3,2)"
3. **WMS reschedules task** → Task goes back in queue with updated info
4. **Replenishment triggered** → If not already pending

**Rationale**: Stockouts are realistic errors. Agents learn to check Blackboard before going to locations, avoid wasting trips to empty locations.

## Agent Interaction

### Personal Task Queues

Each agent maintains their own priority queue of WMS-assigned tasks:

```python
my_tasks = [
    {'id': 1, 'type': 'pick', 'priority': 0.9, 'age': 120},
    {'id': 2, 'type': 'stock', 'priority': 0.5, 'age': 45},
    {'id': 3, 'type': 'pick', 'priority': 0.7, 'age': 200}
]
```

### Task Selection Autonomy

Agents decide:
- **Which task** to accept from their queue
- **When** to accept (or defer)
- **Whether** to ignore WMS priority entirely
- **How** to group tasks (do multiple picks in one trip)

**Emergent Behaviors**:
- Agents may group picks geographically (efficient route)
- Agents may defer low-priority tasks during busy periods
- Agents may develop specializations (only picking, only replenishing)
- Agents may ignore WMS priorities for better global outcomes

## Expected Emergent Patterns

### Wave Anticipation

Agents learn wave patterns:
- "It's 8:55 AM, express wave coming in 5 minutes"
- "Monday morning = big receiving wave"
- Agents position themselves strategically

### Zone Specialization

Waves target specific zones:
- Agents who prefer picking zone A self-assign when wave A comes
- Natural division of labor emerges

### Load Balancing

Wave Manager adjusts based on Blackboard:
- Zone A congested → Wave Manager focuses on zone B
- Agents follow the waves → workload balances

### Strategic Task Acceptance

Agents learn to optimize:
- Accept tasks that match current location
- Group tasks from same wave together
- Ignore tasks that would require crossing congested zones

## Configuration

All wave management is configurable:

```yaml
wms:
  order_generation:
    mean_orders_per_hour: 20
    std_orders_per_hour: 5
    patterns: daily | weekly | seasonal

  wave_management:
    strategy: time_based | zone_based | deadline_based | hybrid
    wave_interval_hours: 1.0
    wave_size_target: 100
    express_threshold: 10
    adaptive: true  # Adjust parameters based on performance

  replenishment:
    threshold: 5
    restock_to_level: 50
    trigger_on_stockout: true
```
