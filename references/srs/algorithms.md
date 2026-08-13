# Spaced Repetition Algorithms

## Overview

This document details the spaced repetition algorithms used for optimal vocabulary and grammar retention.

## SuperMemo-2 Algorithm

The primary algorithm used is SuperMemo-2 (SM-2), developed by Piotr Woźniak, with enhancements for robustness.

### Core Algorithm

```python
def supermemo_2(quality, previous_interval, ease_factor, repetitions):
    """
    Calculate next review interval using SuperMemo-2 algorithm.
    
    Parameters:
    - quality: User's response quality (0-5 scale)
    - previous_interval: Current interval in days
    - ease_factor: Current ease factor (starts at 2.5)
    - repetitions: Number of successful repetitions
    
    Returns:
    - (interval, ease_factor, repetitions) tuple
    """
    
    # Response quality threshold for successful recall
    if quality >= 3:
        # Successful recall - advance to next interval
        if repetitions == 0:
            # First review
            interval = 1
        elif repetitions == 1:
            # Second review
            interval = 6
        else:
            # Subsequent reviews
            interval = round(previous_interval * ease_factor)
        
        # Update ease factor based on response quality
        # Lower ease factor if quality was poor
        ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        
        # Ensure ease_factor doesn't drop below 1.3
        ease_factor = max(1.3, ease_factor)
        
        # Increment successful repetition counter
        repetitions += 1
    else:
        # Failed recall - reset to beginning
        repetitions = 0
        interval = 1
        # Ease factor remains unchanged on failure
    
    return interval, ease_factor, repetitions
```

### Quality Rating Scale

| Rating | Description | Memory State | Example |
|--------|-------------|--------------|---------|
| **5** | Perfect response | Strong memory | Instant recall, no hesitation |
| **4** | Correct with hesitation | Good memory | Brief pause, then correct |
| **3** | Correct with effort | Fuzzy memory | Significant effort, but correct |
| **2** | Incorrect, seemed familiar | Weak memory | Close, but not quite right |
| **1** | Incorrect, unfamiliar | Forgotten | No recognition |
| **0** | Complete failure | No memory | Blackout, no clue |

### Ease Factor Adjustment

The ease factor determines how quickly intervals grow:

- **High ease factor (2.5-3.0):** Intervals grow quickly (for easy items)
- **Medium ease factor (2.0-2.5):** Standard growth
- **Low ease factor (1.3-2.0):** Intervals grow slowly (for difficult items)

**Adjustment Formula:**
```
new_ease = old_ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
```

**Effect:**
- Quality = 5: ease increases by 0.10 (item gets easier)
- Quality = 4: ease increases by ~0.06
- Quality = 3: ease increases by ~0.02
- Quality = 2: ease decreases by ~0.08
- Quality = 1: ease decreases by ~0.14

## Leitner Box System (Fallback)

For users who prefer simpler systems or when SM-2 parameters aren't available, the Leitner system provides reliable spacing.

### Box Structure

```
Box 1 (New/Failed): Review every 1 day
Box 2 (Easy): Review every 2 days
Box 3 (Medium): Review every 4 days
Box 4 (Hard): Review every 7 days
Box 5 (Mastered): Review every 14 days
Box 6 (Veteran): Review every 30 days
```

### Promotion Rules

```
If quality >= 3:
    Promote to next box
    If in Box 6, stay in Box 6 but double interval to 60 days
If quality < 3:
    Demote to Box 1
```

### Implementation

```python
def leitner_system(quality, current_box):
    """
    Calculate next box using Leitner system.
    """
    if quality >= 3:
        # Successful recall - promote
        new_box = min(current_box + 1, 6)
    else:
        # Failed recall - reset
        new_box = 1
    
    return new_box
```

## Enhanced Algorithm: SuperMemo-2+

This implementation includes several enhancements over the basic SM-2:

### 1. Interval Caps

Prevent intervals from becoming too long:

```python
interval = min(interval, MAX_INTERVAL)  # Default: 365 days
```

### 2. Minimum Interval

Prevent items from being reviewed too frequently:

```python
interval = max(interval, MIN_INTERVAL)  # Default: 1 day
```

### 3. Fuzziness

Add randomness to prevent items from bunching together:

```python
import random

interval = interval * random.uniform(0.9, 1.1)
interval = round(interval)
```

### 4. Item Weighting

Weight items by difficulty/importance:

```python
def weighted_interval(base_interval, item_type, user_performance):
    """
    Adjust interval based on item characteristics.
    """
    multiplier = 1.0
    
    # Item type weighting
    if item_type == "core_vocabulary":
        multiplier *= 1.2  # More frequent review
    elif item_type == "advanced_vocabulary":
        multiplier *= 0.9  # Less frequent review
    elif item_type == "grammar":
        multiplier *= 1.1  # Standard
    
    # Performance weighting
    if user_performance < 0.7:
        multiplier *= 0.8  # Struggling - shorter intervals
    elif user_performance > 0.9:
        multiplier *= 1.2  # Excelling - longer intervals
    
    return round(base_interval * multiplier)
```

## Card Data Structure

Each item in the SRS has the following structure:

```json
{
  "item_id": "v_00123",
  "type": "vocabulary",
  "language": "EN",
  "item": "ephemeral",
  "translation": "lasting for a very short time",
  "context": "The ephemeral nature of trends...",
  "created": "2024-08-01T10:00:00Z",
  "last_reviewed": "2024-08-04T15:30:00Z",
  "next_review": "2024-08-07T15:30:00Z",
  "interval_days": 3,
  "ease_factor": 2.5,
  "repetitions": 2,
  "box": 2,
  "total_reviews": 3,
  "success_rate": 0.83,
  "tags": ["academic", "B2", "adjectives"]
}
```

## Review Queue Generation

```python
def generate_review_queue(user_items, current_time, max_items=20):
    """
    Generate queue of items due for review.
    
    Priority:
    1. Items overdue (next_review < current_time)
    2. Items due today (next_review = current_time)
    3. New items (never reviewed)
    """
    queue = []
    
    # Sort by next_review time
    overdue = [item for item in user_items 
               if item['next_review'] <= current_time]
    overdue.sort(key=lambda x: x['next_review'])
    
    # Add to queue up to max_items
    queue = overdue[:max_items]
    
    # If queue not full, add new items
    if len(queue) < max_items:
        new_items = [item for item in user_items 
                     if item['total_reviews'] == 0]
        queue.extend(new_items[:max_items - len(queue)])
    
    return queue
```

## Batch Review Processing

```python
def process_review_session(results, current_time):
    """
    Process a batch of review results and update items.
    
    results: List of (item_id, quality) tuples
    current_time: ISO timestamp of review time
    """
    updates = []
    
    for item_id, quality in results:
        item = get_item(item_id)
        
        # Calculate new interval using SM-2
        new_interval, new_ease, new_reps = supermemo_2(
            quality=quality,
            previous_interval=item['interval_days'],
            ease_factor=item['ease_factor'],
            repetitions=item['repetitions']
        )
        
        # Calculate next review time
        from datetime import timedelta
        next_review = current_time + timedelta(days=new_interval)
        
        # Update item
        item['interval_days'] = new_interval
        item['ease_factor'] = new_ease
        item['repetitions'] = new_reps
        item['last_reviewed'] = current_time
        item['next_review'] = next_review
        item['total_reviews'] += 1
        
        # Update success rate
        if quality >= 3:
            item['success_rate'] = (item['success_rate'] * item['total_reviews'] + 1) / (item['total_reviews'] + 1)
        else:
            item['success_rate'] = (item['success_rate'] * item['total_reviews']) / (item['total_reviews'] + 1)
        
        updates.append(item)
    
    return updates
```

## Statistics and Analytics

### Retention Rate

```python
def calculate_retention(user_items, days=30):
    """
    Calculate retention rate over past N days.
    """
    from datetime import timedelta
    cutoff = datetime.now() - timedelta(days=days)
    
    reviewed_items = [item for item in user_items 
                      if item['last_reviewed'] >= cutoff]
    
    if not reviewed_items:
        return 0.0
    
    successful_reviews = sum(1 for item in reviewed_items 
                            if item['success_rate'] > 0.7)
    
    return successful_reviews / len(reviewed_items)
```

### Forgetting Curve Tracking

```python
def track_forgetting_curve(user_items):
    """
    Track how well items are retained over time.
    """
    intervals = {}
    
    for item in user_items:
        interval = item['interval_days']
        if interval not in intervals:
            intervals[interval] = {'reviews': 0, 'successes': 0}
        
        intervals[interval]['reviews'] += 1
        if item['success_rate'] > 0.7:
            intervals[interval]['successes'] += 1
    
    # Calculate success rate by interval
    curve = {}
    for interval, data in intervals.items():
        curve[interval] = data['successes'] / data['reviews']
    
    return curve
```

## Integration with Lessons

SRS items are integrated into lessons as follows:

### 1. Review Section
```markdown
## Quick Review (2-3 minutes)
Let's review 3 items from your practice schedule:

1. **ephemeral** - lasting for a very short time
   [Context: "The ephemeral nature of trends..."]
   
2. **ubiquitous** - present, appearing, or found everywhere
   [Context: "Smartphones have become ubiquitous..."]
   
3. **paradigm** - a typical example or pattern of something
   [Context: "A paradigm shift in technology..."]
```

### 2. New Items
```markdown
## Today's New Words
We'll introduce 2 new items from this lesson:

1. **ephemeral** (B2) - [add to SRS]
2. **conundrum** (B2) - [add to SRS]
```

### 3. Context Integration
```markdown
## Practice with Today's Vocabulary
Use the new words in context:

1. Describe something **ephemeral** in your daily life
2. Explain a **conundrum** you've faced recently
```

## Best Practices

### For Learners
1. **Daily Review:** Review items every day, even if just a few
2. **Honest Rating:** Rate performance honestly, not optimistically
3. **Consistency:** Better to review 10 items daily than 70 once weekly
4. **Context:** Always learn items in context, not isolated

### For System Design
1. **Don't Overload:** Limit daily reviews to 20-30 items
2. **Priority:** Due items take precedence over new items
3. **Mixing:** Interleave different types of items (vocab, grammar, etc.)
4. **Context:** Include example sentences and usage notes

## Algorithm Comparison

| Algorithm | Pros | Cons | Best For |
|-----------|------|------|----------|
| **SM-2** | Optimized spacing, adaptive | Requires quality rating | Dedicated learners |
| **Leitner** | Simple, easy to understand | Less optimal spacing | Casual learners |
| **Anki (SM-15)** | Most advanced | Complex, requires tuning | Power users |
| **FSRS** | Modern, data-driven | Newer, less proven | Experimental users |

This implementation uses SM-2 as primary with Leitner as fallback.
