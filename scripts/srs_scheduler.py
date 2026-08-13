#!/usr/bin/env python3
"""
Spaced Repetition System (SRS) Scheduler
Implements SuperMemo-2 algorithm with Leitner fallback for vocabulary and grammar scheduling.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import json


class Quality(Enum):
    """Response quality ratings (0-5 scale)"""
    PERFECT = 5
    CORRECT_HESITATION = 4
    CORRECT_EFFORT = 3
    INCORRECT_FAMILIAR = 2
    INCORRECT_UNFAMILIAR = 1
    COMPLETE_FAILURE = 0


class ItemType(Enum):
    """Types of items that can be scheduled"""
    VOCABULARY = "vocabulary"
    GRAMMAR = "grammar"
    PHRASE = "phrase"
    PHONETIC = "phonetic"
    PRAGMATIC = "pragmatic"


@dataclass
class SRSItem:
    """Single item in the spaced repetition system"""
    item_id: str
    type: ItemType
    language: str
    item: str
    translation: str
    context: str
    created: str
    last_reviewed: Optional[str] = None
    next_review: Optional[str] = None
    interval_days: int = 0
    ease_factor: float = 2.5
    repetitions: int = 0
    box: int = 1
    total_reviews: int = 0
    success_rate: float = 0.0
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class SRSScheduler:
    """
    Spaced Repetition System Scheduler using SuperMemo-2 algorithm.
    """

    # Algorithm parameters
    MIN_INTERVAL = 1  # days
    MAX_INTERVAL = 365  # days
    DEFAULT_EASE_FACTOR = 2.5
    MIN_EASE_FACTOR = 1.3

    # Leitner box intervals (days)
    LEITNER_INTERVALS = {
        1: 1,
        2: 2,
        3: 4,
        4: 7,
        5: 14,
        6: 30
    }

    def __init__(self, use_fallback: bool = False):
        """
        Initialize scheduler.

        Args:
            use_fallback: If True, use Leitner system instead of SuperMemo-2
        """
        self.use_fallback = use_fallback
        self.items: Dict[str, SRSItem] = {}

    def add_item(self, item: SRSItem) -> str:
        """
        Add a new item to the system.

        Args:
            item: SRSItem to add

        Returns:
            item_id of the added item
        """
        # Set initial review time
        if item.next_review is None:
            item.next_review = (datetime.now() + timedelta(days=1)).isoformat()

        self.items[item.item_id] = item
        return item.item_id

    def calculate_next_review_sm2(
        self,
        quality: int,
        previous_interval: int,
        ease_factor: float,
        repetitions: int
    ) -> Tuple[int, float, int]:
        """
        Calculate next review interval using SuperMemo-2 algorithm.

        Args:
            quality: User's response quality (0-5)
            previous_interval: Current interval in days
            ease_factor: Current ease factor
            repetitions: Number of successful repetitions

        Returns:
            Tuple of (interval, ease_factor, repetitions)
        """
        if quality >= 3:
            # Successful recall
            if repetitions == 0:
                interval = 1
            elif repetitions == 1:
                interval = 6
            else:
                interval = round(previous_interval * ease_factor)

            # Update ease factor
            ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
            ease_factor = max(self.MIN_EASE_FACTOR, ease_factor)

            repetitions += 1
        else:
            # Failed recall - reset
            repetitions = 0
            interval = 1
            # Ease factor remains unchanged on failure

        # Apply interval caps
        interval = max(self.MIN_INTERVAL, min(interval, self.MAX_INTERVAL))

        return interval, ease_factor, repetitions

    def calculate_next_review_leitner(
        self,
        quality: int,
        current_box: int
    ) -> int:
        """
        Calculate next review using Leitner box system.

        Args:
            quality: User's response quality (0-5)
            current_box: Current Leitner box

        Returns:
            Next box number
        """
        if quality >= 3:
            # Successful recall - promote
            new_box = min(current_box + 1, 6)
        else:
            # Failed recall - reset
            new_box = 1

        return new_box

    def process_review(
        self,
        item_id: str,
        quality: int,
        review_time: Optional[str] = None
    ) -> SRSItem:
        """
        Process a review result and update item scheduling.

        Args:
            item_id: ID of item being reviewed
            quality: Response quality (0-5)
            review_time: ISO timestamp of review (defaults to now)

        Returns:
            Updated SRSItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]

        # Set review time
        if review_time is None:
            review_time = datetime.now().isoformat()

        item.last_reviewed = review_time
        item.total_reviews += 1

        # Update success rate
        if quality >= 3:
            item.success_rate = (
                (item.success_rate * (item.total_reviews - 1) + 1) / item.total_reviews
            )
        else:
            item.success_rate = (
                item.success_rate * (item.total_reviews - 1)
            ) / item.total_reviews

        # Calculate next review
        if self.use_fallback:
            # Use Leitner system
            new_box = self.calculate_next_review_leitner(quality, item.box)
            item.box = new_box
            interval = self.LEITNER_INTERVALS.get(new_box, 1)
            item.interval_days = interval
        else:
            # Use SuperMemo-2
            interval, ease_factor, reps = self.calculate_next_review_sm2(
                quality,
                item.interval_days,
                item.ease_factor,
                item.repetitions
            )
            item.interval_days = interval
            item.ease_factor = ease_factor
            item.repetitions = reps

        # Calculate next review time
        review_datetime = datetime.fromisoformat(review_time)
        next_review = review_datetime + timedelta(days=interval)
        item.next_review = next_review.isoformat()

        return item

    def generate_review_queue(
        self,
        current_time: Optional[str] = None,
        max_items: int = 20
    ) -> List[SRSItem]:
        """
        Generate queue of items due for review.

        Priority order:
        1. Items overdue (next_review < current_time)
        2. Items due today (next_review = current_time)
        3. New items (never reviewed)

        Args:
            current_time: ISO timestamp (defaults to now)
            max_items: Maximum number of items to return

        Returns:
            List of SRSItems due for review
        """
        if current_time is None:
            current_time = datetime.now().isoformat()

        current_datetime = datetime.fromisoformat(current_time)

        # Separate items
        overdue = []
        new_items = []

        for item in self.items.values():
            if item.next_review is None:
                # New item
                new_items.append(item)
            else:
                next_datetime = datetime.fromisoformat(item.next_review)
                if next_datetime <= current_datetime:
                    overdue.append(item)

        # Sort overdue by next_review time
        overdue.sort(key=lambda x: datetime.fromisoformat(x.next_review))

        # Build queue
        queue = overdue[:max_items]

        # Add new items if queue not full
        if len(queue) < max_items:
            queue.extend(new_items[:max_items - len(queue)])

        return queue

    def get_item(self, item_id: str) -> Optional[SRSItem]:
        """Get an item by ID."""
        return self.items.get(item_id)

    def get_items_by_tag(self, tag: str) -> List[SRSItem]:
        """Get all items with a specific tag."""
        return [item for item in self.items.values() if tag in item.tags]

    def get_items_by_type(self, item_type: ItemType) -> List[SRSItem]:
        """Get all items of a specific type."""
        return [item for item in self.items.values() if item.type == item_type]

    def calculate_retention_rate(
        self,
        days: int = 30,
        current_time: Optional[str] = None
    ) -> float:
        """
        Calculate retention rate over past N days.

        Args:
            days: Number of days to look back
            current_time: ISO timestamp (defaults to now)

        Returns:
            Retention rate (0.0-1.0)
        """
        if current_time is None:
            current_time = datetime.now()
        else:
            current_time = datetime.fromisoformat(current_time)

        cutoff = current_time - timedelta(days=days)

        reviewed_items = []
        for item in self.items.values():
            if item.last_reviewed:
                last_review = datetime.fromisoformat(item.last_reviewed)
                if last_review >= cutoff:
                    reviewed_items.append(item)

        if not reviewed_items:
            return 0.0

        successful = sum(1 for item in reviewed_items if item.success_rate > 0.7)
        return successful / len(reviewed_items)

    def export_state(self) -> str:
        """Export scheduler state as JSON string."""
        data = {
            'use_fallback': self.use_fallback,
            'items': {
                item_id: asdict(item) if isinstance(item, SRSItem) else item
                for item_id, item in self.items.items()
            }
        }
        # Convert enums to strings
        for item_data in data['items'].values():
            if 'type' in item_data and isinstance(item_data['type'], ItemType):
                item_data['type'] = item_data['type'].value

        return json.dumps(data, indent=2)

    def import_state(self, json_string: str) -> None:
        """Import scheduler state from JSON string."""
        data = json.loads(json_string)
        self.use_fallback = data.get('use_fallback', False)
        self.items = {}

        for item_id, item_data in data.get('items', {}).items():
            # Convert type string back to enum
            if 'type' in item_data and isinstance(item_data['type'], str):
                item_data['type'] = ItemType(item_data['type'])

            item = SRSItem(**item_data)
            self.items[item_id] = item

    def get_statistics(self) -> Dict:
        """Get overall statistics about the SRS system."""
        if not self.items:
            return {
                'total_items': 0,
                'total_reviews': 0,
                'average_success_rate': 0.0,
                'items_by_box': {},
                'items_by_type': {}
            }

        total_reviews = sum(item.total_reviews for item in self.items.values())
        avg_success = sum(item.success_rate for item in self.items.values()) / len(self.items)

        # Count by box
        by_box = {}
        for item in self.items.values():
            box = item.box
            by_box[box] = by_box.get(box, 0) + 1

        # Count by type
        by_type = {}
        for item in self.items.values():
            t = item.type.value if isinstance(item.type, ItemType) else item.type
            by_type[t] = by_type.get(t, 0) + 1

        return {
            'total_items': len(self.items),
            'total_reviews': total_reviews,
            'average_success_rate': round(avg_success, 3),
            'items_by_box': by_box,
            'items_by_type': by_type
        }


def create_item_from_text(
    item_id: str,
    item_type: str,
    language: str,
    item: str,
    translation: str,
    context: str,
    tags: List[str] = None
) -> SRSItem:
    """
    Factory function to create SRSItem from text input.

    Args:
        item_id: Unique identifier for the item
        item_type: Type of item (vocabulary, grammar, etc.)
        language: Target language code
        item: The item to learn
        translation: Translation of the item
        context: Example sentence showing usage
        tags: Optional list of tags for categorization

    Returns:
        SRSItem object
    """
    return SRSItem(
        item_id=item_id,
        type=ItemType(item_type) if isinstance(item_type, str) else item_type,
        language=language,
        item=item,
        translation=translation,
        context=context,
        created=datetime.now().isoformat(),
        tags=tags or []
    )


# CLI interface for standalone usage
if __name__ == '__main__':
    import sys

    scheduler = SRSScheduler()

    # Example usage
    print("SRS Scheduler initialized")
    print("Commands: add, review, queue, stats")

    while True:
        try:
            command = input("> ").strip().split()
            if not command:
                continue

            cmd = command[0].lower()

            if cmd == 'add':
                # Add new item (simplified)
                item_id = f"v_{len(scheduler.items) + 1:05d}"
                item = create_item_from_text(
                    item_id=item_id,
                    item_type="vocabulary",
                    language="EN",
                    item=command[1],
                    translation=command[2],
                    context=f"Example with {command[1]}"
                )
                scheduler.add_item(item)
                print(f"Added {item_id}")

            elif cmd == 'review':
                # Process a review
                item_id = command[1]
                quality = int(command[2])
                updated = scheduler.process_review(item_id, quality)
                print(f"Next review: {updated.next_review}")

            elif cmd == 'queue':
                # Get review queue
                queue = scheduler.generate_review_queue()
                print(f"Items due: {len(queue)}")
                for item in queue[:5]:
                    print(f"  {item.item_id}: {item.item}")

            elif cmd == 'stats':
                # Get statistics
                stats = scheduler.get_statistics()
                print(json.dumps(stats, indent=2))

            elif cmd in ['exit', 'quit']:
                break

            else:
                print("Unknown command")

        except (EOFError, KeyboardInterrupt):
            break
        except Exception as e:
            print(f"Error: {e}")

    sys.exit(0)
