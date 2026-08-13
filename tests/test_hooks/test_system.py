"""
Tests for the Hook System.
Tests hook registration, execution, priorities, and lifecycle.
"""

import pytest
from hooks import HookRegistry, HookContext, HookResult, HookPriority
from hooks.implementations import (
    load_learner_profile_hook,
    update_level_hook,
    affective_filter_hook
)


@pytest.mark.unit
@pytest.mark.hooks
class TestHookRegistry:
    """Tests for hook registration and management."""

    @pytest.fixture
    def registry(self):
        """Create clean registry for each test."""
        return HookRegistry()

    def test_register_hook(self, registry):
        """Test hook registration."""
        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def test_hook(context: HookContext) -> HookResult:
            return HookResult(success=True, data={}, message="Test passed")

        assert "test_event" in registry._hooks
        assert len(registry._hooks["test_event"]) == 1

    def test_hook_priority_ordering(self, registry):
        """Test that hooks execute in priority order."""
        execution_order = []

        @registry.register_hook("test_event", priority=HookPriority.LOW)
        def low_priority(context: HookContext) -> HookResult:
            execution_order.append("low")
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.HIGH)
        def high_priority(context: HookContext) -> HookResult:
            execution_order.append("high")
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def normal_priority(context: HookContext) -> HookResult:
            execution_order.append("normal")
            return HookResult(success=True)

        # Execute hooks
        context = HookContext(event_name="test_event", data={})
        registry.execute_hooks("test_event", context)

        # Should execute in priority order: HIGH, NORMAL, LOW
        assert execution_order == ["high", "normal", "low"]

    def test_multiple_hooks_same_priority(self, registry):
        """Test that hooks with same priority execute FIFO."""
        execution_order = []

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def first_hook(context: HookContext) -> HookResult:
            execution_order.append("first")
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def second_hook(context: HookContext) -> HookResult:
            execution_order.append("second")
            return HookResult(success=True)

        context = HookContext(event_name="test_event", data={})
        registry.execute_hooks("test_event", context)

        assert execution_order == ["first", "second"]

    def test_hook_execution_stops_on_failure(self, registry):
        """Test that failed hooks can stop execution chain."""
        execution_order = []

        @registry.register_hook("test_event", priority=HookPriority.HIGH)
        def first_hook(context: HookContext) -> HookResult:
            execution_order.append("first")
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.NORMAL, stop_on_failure=True)
        def failing_hook(context: HookContext) -> HookResult:
            execution_order.append("failing")
            return HookResult(success=False, error="Intentional failure")

        @registry.register_hook("test_event", priority=HookPriority.LOW)
        def last_hook(context: HookContext) -> HookResult:
            execution_order.append("last")
            return HookResult(success=True)

        context = HookContext(event_name="test_event", data={})
        results = registry.execute_hooks("test_event", context)

        # Last hook should not execute
        assert execution_order == ["first", "failing"]
        assert results["failing"].success is False

    def test_hook_context_mutation(self, registry):
        """Test that hooks can modify shared context."""
        @registry.register_hook("test_event", priority=HookPriority.HIGH)
        def add_data(context: HookContext) -> HookResult:
            context.data["added"] = "value"
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def use_data(context: HookContext) -> HookResult:
            # Should have access to data added by previous hook
            assert context.data.get("added") == "value"
            return HookResult(success=True)

        context = HookContext(event_name="test_event", data={})
        registry.execute_hooks("test_event", context)

    def test_hook_statistics_tracking(self, registry):
        """Test that registry tracks execution statistics."""
        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def successful_hook(context: HookContext) -> HookResult:
            return HookResult(success=True)

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        def failing_hook(context: HookContext) -> HookResult:
            return HookResult(success=False, error="Test failure")

        context = HookContext(event_name="test_event", data={})
        registry.execute_hooks("test_event", context)

        stats = registry.get_statistics("test_event")

        assert stats["total_executions"] == 2
        assert stats["success_count"] == 1
        assert stats["failure_count"] == 1


@pytest.mark.unit
@pytest.mark.hooks
class TestLearnerProfileHooks:
    """Tests for learner profile management hooks."""

    @pytest.mark.asyncio
    async def test_load_learner_profile_hook(self, db_session, sample_learner):
        """Test loading learner profile data."""
        context = HookContext(
            event_name="session_start",
            data={"learner_id": sample_learner.learner_id}
        )

        result = await load_learner_profile_hook(context, db_session)

        assert result.success is True
        assert "profile" in result.data
        assert result.data["profile"]["learner_id"] == sample_learner.learner_id

    @pytest.mark.asyncio
    async def test_load_profile_invalid_learner(self, db_session):
        """Test loading profile for non-existent learner."""
        from uuid import uuid4

        context = HookContext(
            event_name="session_start",
            data={"learner_id": uuid4()}  # Random UUID
        )

        result = await load_learner_profile_hook(context, db_session)

        assert result.success is False
        assert "not found" in result.error.lower()


@pytest.mark.unit
@pytest.mark.hooks
class TestAssessmentHooks:
    """Tests for assessment-related hooks."""

    @pytest.mark.asyncio
    async def test_update_level_hook(self, db_session, sample_learner):
        """Test level update after assessment."""
        # Create profile
        profile = LearnerProfile(
            learner_id=sample_learner.learner_id,
            target_language="JP",
            overall_level="A1"
        )
        db_session.add(profile)
        await db_session.commit()

        context = HookContext(
            event_name="assessment_completed",
            data={
                "learner_id": sample_learner.learner_id,
                "language": "JP",
                "assessed_level": "A2",
                "skill_scores": {
                    "listening": "A1",
                    "reading": "A2",
                    "speaking": "A1",
                    "writing": "A2"
                }
            }
        )

        result = await update_level_hook(context, db_session)

        assert result.success is True
        assert result.data["previous_level"] == "A1"
        assert result.data["new_level"] == "A2"

    @pytest.mark.asyncio
    async def test_level_downgrade(self, db_session, sample_learner):
        """Test that levels can be downgraded."""
        # Create profile at higher level
        profile = LearnerProfile(
            learner_id=sample_learner.learner_id,
            target_language="JP",
            overall_level="B1"
        )
        db_session.add(profile)
        await db_session.commit()

        context = HookContext(
            event_name="assessment_completed",
            data={
                "learner_id": sample_learner.learner_id,
                "language": "JP",
                "assessed_level": "A2"
            }
        )

        result = await update_level_hook(context, db_session)

        assert result.success is True
        assert result.data["downgraded"] is True


@pytest.mark.unit
@pytest.mark.hooks
class TestAffectiveFilterHooks:
    """Tests for affective filter management hooks."""

    @pytest.mark.asyncio
    async def test_affective_filter_detection(self, db_session, sample_learner):
        """Test detection of high affective filter."""
        context = HookContext(
            event_name="lesson_progress",
            data={
                "learner_id": sample_learner.learner_id,
                "recent_failures": 8,
                "response_time": 15.5,  # Very slow
                "session_duration": 45,
                "errors": ["anxiety", "frustration"]
            }
        )

        result = await affective_filter_hook(context, db_session)

        assert result.success is True
        assert result.data["filter_state"] in ["high", "very_high"]

    @pytest.mark.asyncio
    async def test_affective_filter_intervention(self, db_session, sample_learner):
        """Test affective filter intervention suggestions."""
        context = HookContext(
            event_name="lesson_progress",
            data={
                "learner_id": sample_learner.learner_id,
                "recent_failures": 10,
                "filter_state": "high"
            }
        )

        result = await affective_filter_hook(context, db_session)

        assert result.success is True
        assert "interventions" in result.data
        assert len(result.data["interventions"]) > 0


@pytest.mark.integration
@pytest.mark.hooks
class TestHookIntegration:
    """Integration tests for complete hook workflows."""

    @pytest.mark.asyncio
    async def test_complete_session_workflow(self, db_session, sample_learner):
        """Test hooks executing through complete session lifecycle."""
        registry = HookRegistry()

        # Register lifecycle hooks
        @registry.register_hook("session_start", priority=HookPriority.HIGH)
        async def load_profile(context: HookContext) -> HookResult:
            return await load_learner_profile_hook(context, db_session)

        @registry.register_hook("session_start", priority=HookPriority.NORMAL)
        async def check_readiness(context: HookContext) -> HookResult:
            profile = context.data.get("profile", {})
            ready = profile.get("overall_confidence", 0) > 0.3
            return HookResult(
                success=ready,
                data={"ready": ready},
                message="Learner ready" if ready else "Learner needs preparation"
            )

        @registry.register_hook("session_end", priority=HookPriority.HIGH)
        async def save_progress(context: HookContext) -> HookResult:
            # Simulate saving progress
            return HookResult(success=True, data={"saved": True})

        # Execute session start hooks
        start_context = HookContext(
            event_name="session_start",
            data={"learner_id": sample_learner.learner_id}
        )

        start_results = await registry.execute_hooks_async("session_start", start_context)

        assert start_results["load_profile"].success is True
        assert "profile" in start_context.data

        # Execute session end hooks
        end_context = HookContext(
            event_name="session_end",
            data={
                "learner_id": sample_learner.learner_id,
                "session_data": start_context.data
            }
        )

        end_results = await registry.execute_hooks_async("session_end", end_context)

        assert end_results["save_progress"].success is True

    @pytest.mark.asyncio
    async def test_hook_error_recovery(self, db_session, sample_learner):
        """Test system recovery from hook failures."""
        registry = HookRegistry()

        @registry.register_hook("test_event", priority=HookPriority.HIGH)
        async def failing_hook(context: HookContext) -> HookResult:
            return HookResult(success=False, error="Simulated failure")

        @registry.register_hook("test_event", priority=HookPriority.NORMAL)
        async def recovery_hook(context: HookContext) -> HookResult:
            # Should execute despite previous failure
            return HookResult(success=True, data={"recovered": True})

        context = HookContext(event_name="test_event", data={})
        results = await registry.execute_hooks_async("test_event", context)

        assert results["failing_hook"].success is False
        assert results["recovery_hook"].success is True
        assert results["recovery_hook"].data["recovered"] is True


@pytest.mark.unit
@pytest.mark.hooks
class TestHookContext:
    """Tests for HookContext functionality."""

    def test_context_data_access(self):
        """Test accessing and modifying context data."""
        context = HookContext(
            event_name="test_event",
            data={"key1": "value1"}
        )

        assert context.data["key1"] == "value1"

        # Modify data
        context.data["key2"] = "value2"
        assert context.data["key2"] == "value2"

    def test_context_metadata(self):
        """Test context metadata tracking."""
        context = HookContext(
            event_name="test_event",
            data={},
            metadata={"source": "test", "priority": "high"}
        )

        assert context.metadata["source"] == "test"
        assert context.metadata["priority"] == "high"

    def test_context_clone(self):
        """Test cloning context for isolation."""
        original = HookContext(
            event_name="test_event",
            data={"key": "value"}
        )

        clone = original.clone()

        # Modify clone
        clone.data["key"] = "modified"
        clone.metadata["added"] = True

        # Original should be unchanged
        assert original.data["key"] == "value"
        assert "added" not in original.metadata
