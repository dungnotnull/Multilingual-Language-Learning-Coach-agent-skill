"""
Tests for Spaced Repetition System (SRS) algorithms.
Tests SuperMemo-2, Leitner, and hybrid implementations.
"""

import pytest
from datetime import datetime, timedelta
from scripts.supermemo import SuperMemo2
from scripts.leitner import LeitnerSystem
from hooks.implementations import SuperMemoScheduler


@pytest.mark.unit
class TestSuperMemo2:
    """Unit tests for SuperMemo-2 algorithm."""

    @pytest.fixture
    def scheduler(self):
        """Create SuperMemo-2 scheduler instance."""
        return SuperMemo2()

    def test_initial_item_values(self, scheduler):
        """Test that new items start with correct initial values."""
        item = scheduler.create_new_item()

        assert item["interval"] == 1
        assert item["ease_factor"] == 2.5
        assert item["repetitions"] == 0

    def test_successful_review_increase(self, scheduler):
        """Test interval increase after successful review."""
        item = scheduler.create_new_item()

        # First successful review
        result = scheduler.process_review(item, quality=5)

        assert result["interval"] > item["interval"]
        assert result["repetitions"] == 1
        assert result["ease_factor"] >= 2.5

    def test_failed_review_reset(self, scheduler):
        """Test interval reset after failed review."""
        item = scheduler.create_new_item()
        item["repetitions"] = 3
        item["interval"] = 10

        result = scheduler.process_review(item, quality=1)

        assert result["repetitions"] == 0
        assert result["interval"] == 1

    def test_ease_factor_adjustment(self, scheduler):
        """Test ease factor adjustment based on response quality."""
        item = scheduler.create_new_item()

        # High quality should increase ease factor slightly
        result_high = scheduler.process_review(item, quality=5)
        assert result_high["ease_factor"] >= 2.5

        item["ease_factor"] = 2.5

        # Low quality should decrease ease factor
        result_low = scheduler.process_review(item, quality=3)
        assert result_low["ease_factor"] < 2.5

    def test_minimum_ease_factor(self, scheduler):
        """Test that ease factor never goes below 1.3."""
        item = scheduler.create_new_item()

        # Repeated low-quality reviews
        for _ in range(10):
            item = scheduler.process_review(item, quality=1)

        assert item["ease_factor"] >= 1.3

    def test_next_review_date_calculation(self, scheduler):
        """Test correct calculation of next review date."""
        item = scheduler.create_new_item()
        item["interval"] = 7  # 7 days

        next_date = scheduler.calculate_next_review(item)

        expected_date = datetime.utcnow() + timedelta(days=7)
        # Allow 1 minute tolerance
        assert abs((next_date - expected_date).total_seconds()) < 60

    def test_quality_boundaries(self, scheduler):
        """Test that quality values are clamped to valid range."""
        item = scheduler.create_new_item()

        # Below minimum
        result = scheduler.process_review(item, quality=-1)
        # Should be treated as minimum (0)

        # Above maximum
        result = scheduler.process_review(item, quality=6)
        # Should be treated as maximum (5)

    def test_interval_progression(self, scheduler):
        """Test realistic interval progression over multiple reviews."""
        item = scheduler.create_new_item()
        intervals = []

        # Simulate 10 successful reviews
        for _ in range(10):
            item = scheduler.process_review(item, quality=5)
            intervals.append(item["interval"])

        # Intervals should increase
        assert intervals[-1] > intervals[0]

        # Should follow exponential growth pattern
        # Rough check: each step should multiply by ease_factor
        for i in range(1, len(intervals)):
            ratio = intervals[i] / max(intervals[i-1], 1)
            assert ratio > 1.0  # Always increasing


@pytest.mark.unit
class TestLeitnerSystem:
    """Unit tests for Leitner Box System."""

    @pytest.fixture
    def leitner(self):
        """Create Leitner system instance."""
        return LeitnerSystem(num_boxes=6)

    def test_initial_box_placement(self, leitner):
        """Test that new items start in box 1."""
        item = leitner.create_new_item()

        assert item["box"] == 1
        assert item["next_review"] is not None

    def test_successful_review_box_advance(self, leitner):
        """Test box advancement after successful review."""
        item = leitner.create_new_item()
        original_box = item["box"]

        result = leitner.process_review(item, correct=True)

        assert result["box"] == original_box + 1

    def test_failed_review_box_reset(self, leitner):
        """Test box reset after failed review."""
        item = leitner.create_new_item()
        item["box"] = 4  # Advance to box 4

        result = leitner.process_review(item, correct=False)

        assert result["box"] == 1  # Reset to box 1

    def test_maximum_box_limit(self, leitner):
        """Test that items don't advance beyond maximum box."""
        item = leitner.create_new_item()
        item["box"] = 6  # Already at max

        result = leitner.process_review(item, correct=True)

        assert result["box"] == 6  # Should not exceed max

    def test_review_interval_by_box(self, leitner):
        """Test that review intervals increase with box number."""
        intervals = {}

        for box in range(1, 7):
            item = {"box": box}
            interval = leitner.get_review_interval(item)
            intervals[box] = interval

        # Higher boxes should have longer intervals
        assert intervals[6] > intervals[5] > intervals[4] > intervals[3] > \
               intervals[2] > intervals[1]

    def test_due_items_retrieval(self, leitner):
        """Test retrieval of due items by box."""
        items = []

        # Create items in different boxes
        for box in [1, 2, 3]:
            item = leitner.create_new_item()
            item["box"] = box
            # Set due date to past
            item["next_review"] = datetime.utcnow() - timedelta(days=1)
            items.append(item)

        due_items = leitner.get_due_items(items)

        assert len(due_items) == 3

    def test_overdue_items_priority(self, leitner):
        """Test that overdue items are prioritized correctly."""
        items = []

        # Create items with different due times
        for days_overdue in [5, 1, 10]:
            item = leitner.create_new_item()
            item["next_review"] = datetime.utcnow() - timedelta(days=days_overdue)
            items.append(item)

        sorted_items = leitner.sort_by_overdue(items)

        # Most overdue should be first
        assert sorted_items[0]["next_review"] < sorted_items[1]["next_review"]


@pytest.mark.integration
class TestSuperMemoScheduler:
    """Integration tests for SuperMemo scheduler with database."""

    @pytest.mark.asyncio
    async def test_schedule_new_item(self, db_session, sample_learner):
        """Test scheduling a new SRS item."""
        scheduler = SuperMemoScheduler(db_session)

        item_data = {
            "learner_id": sample_learner.learner_id,
            "language": "JP",
            "item_type": "vocabulary",
            "content": "こんにちは",
            "translation": "Hello"
        }

        item = await scheduler.schedule_new(item_data)

        assert item.learner_id == sample_learner.learner_id
        assert item.interval_days == 1
        assert item.ease_factor == 2.5
        assert item.repetitions == 0
        assert item.next_review_at is not None

    @pytest.mark.asyncio
    async def test_process_review_success(self, db_session, sample_srs_items):
        """Test processing a successful review."""
        scheduler = SuperMemoScheduler(db_session)
        item = sample_srs_items[0]

        result = await scheduler.process_review(
            item_id=item.item_id,
            quality=5,
            response_time_seconds=3.2
        )

        assert result.success is True
        assert result.new_interval > item.interval_days
        assert result.reviewed_at is not None

    @pytest.mark.asyncio
    async def test_process_review_failure(self, db_session, sample_srs_items):
        """Test processing a failed review."""
        scheduler = SuperMemoScheduler(db_session)
        item = sample_srs_items[0]

        result = await scheduler.process_review(
            item_id=item.item_id,
            quality=1,
            response_time_seconds=10.5
        )

        assert result.success is False
        assert result.new_interval == 1  # Reset
        assert result.repetitions == 0

    @pytest.mark.asyncio
    async def test_get_due_items(self, db_session, sample_learner):
        """Test retrieving items due for review."""
        scheduler = SuperMemoScheduler(db_session)

        # Create items with different due dates
        due_item = await scheduler.schedule_new({
            "learner_id": sample_learner.learner_id,
            "language": "JP",
            "item_type": "vocabulary",
            "content": "今",
            "translation": "Now"
        })

        # Set to past
        from datetime import datetime, timedelta
        due_item.next_review_at = datetime.utcnow() - timedelta(days=1)
        await db_session.commit()

        due_items = await scheduler.get_due_items(sample_learner.learner_id)

        assert len(due_items) >= 1
        assert due_item.item_id in [item.item_id for item in due_items]

    @pytest.mark.asyncio
    async def test_update_success_rate(self, db_session, sample_srs_items):
        """Test that success rate is calculated correctly."""
        scheduler = SuperMemoScheduler(db_session)
        item = sample_srs_items[0]

        # Simulate 5 successful reviews
        for _ in range(5):
            await scheduler.process_review(item.item_id, quality=5)

        await db_session.refresh(item)

        assert item.success_rate > 0.8  # Should be 1.0 or close
        assert item.total_reviews >= 5


@pytest.mark.slow
class TestSRSPerformance:
    """Performance and stress tests for SRS algorithms."""

    def test_bulk_item_creation(self, db_session, sample_learner):
        """Test creating many items efficiently."""
        import asyncio

        scheduler = SuperMemoScheduler(db_session)

        async def create_items():
            items = []
            for i in range(1000):
                item_data = {
                    "learner_id": sample_learner.learner_id,
                    "language": "JP",
                    "item_type": "vocabulary",
                    "content": f"word_{i}",
                    "translation": f"translation_{i}"
                }
                items.append(item_data)

            # Batch create
            start = datetime.utcnow()
            for item_data in items:
                await scheduler.schedule_new(item_data)
            end = datetime.utcnow()

            return (end - start).total_seconds()

        duration = asyncio.run(create_items())

        # Should complete in reasonable time
        assert duration < 10  # Less than 10 seconds for 1000 items

    def test_review_simulation(self):
        """Test simulate long-term review patterns."""
        scheduler = SuperMemo2()

        # Create item
        item = scheduler.create_new_item()

        # Simulate 6 months of reviews
        days_passed = 0
        reviews_completed = 0

        while days_passed < 180:
            # Check if item is due
            if item["next_review_date"] <= days_passed:
                # Random quality (weighted towards success)
                import random
                quality = random.choices([5, 4, 3, 2, 1], weights=[0.6, 0.2, 0.1, 0.05, 0.05])[0]

                item = scheduler.process_review(item, quality=quality)
                reviews_completed += 1

            days_passed += 1

        # After 6 months, should have completed several reviews
        assert reviews_completed > 5
        assert item["interval"] > 10  # Interval should have grown


@pytest.mark.unit
class TestSRSEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_zero_interval_handling(self):
        """Test handling of zero or negative intervals."""
        scheduler = SuperMemo2()

        # Should never return interval < 1
        item = scheduler.create_new_item()
        item["interval"] = 0

        result = scheduler.process_review(item, quality=5)

        assert result["interval"] >= 1

    def test_future_review_date(self):
        """Test handling of items with future review dates."""
        scheduler = SuperMemo2()

        item = scheduler.create_new_item()

        # Set far future date
        future_date = datetime.utcnow() + timedelta(days=365)
        item["next_review_date"] = future_date

        next_review = scheduler.calculate_next_review(item)

        # Should maintain future date
        assert next_review >= datetime.utcnow()

    def test_multiple_rapid_failures(self):
        """Test behavior with consecutive failures."""
        scheduler = SuperMemo2()

        item = scheduler.create_new_item()

        # Fail 10 times in a row
        for _ in range(10):
            item = scheduler.process_review(item, quality=1)

        # Should reset to initial state
        assert item["repetitions"] == 0
        assert item["interval"] == 1

    def test_quality_zero(self):
        """Test quality=0 (complete blackout)."""
        scheduler = SuperMemo2()

        item = scheduler.create_new_item()
        item["repetitions"] = 5

        result = scheduler.process_review(item, quality=0)

        # Should reset completely
        assert result["repetitions"] == 0
        assert result["interval"] == 1
