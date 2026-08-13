"""
Hook Implementations for Multilingual Language Tutor
Specific implementations of all lifecycle hooks.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from hooks import (
    HookContext, HookResult, HookType, register_hook, HookPriority,
    execute_hooks, hook_registry
)
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import json


# ============================================================================
# SESSION MANAGEMENT HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.ON_SESSION_START,
    name="load_learner_profile",
    priority=HookPriority.CRITICAL
)
def load_learner_profile(context: HookContext) -> HookResult:
    """
    Load learner profile at session start.
    Critical hook - must execute successfully.
    """
    try:
        learner_id = context.learner_id

        # In production, this would load from database
        # For now, simulate loading
        profile_data = {
            "learner_id": learner_id,
            "target_language": context.language,
            "current_level": context.current_level,
            "last_session": None,
            "total_study_time": 0
        }

        return HookResult(
            success=True,
            data={"profile_loaded": True, "learner_profile": profile_data},
            message="Learner profile loaded successfully",
            modified_context={"learner_profile": profile_data}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to load learner profile: {str(e)}"
        )


@register_hook(
    hook_type=HookType.ON_SESSION_START,
    name="initialize_session_state",
    priority=HookPriority.HIGH
)
def initialize_session_state(context: HookContext) -> HookResult:
    """Initialize session tracking state"""
    session_data = {
        "session_start": datetime.now().isoformat(),
        "activities_completed": [],
        "srs_items_reviewed": 0,
        "srs_items_added": 0,
        "errors_encountered": []
    }

    return HookResult(
        success=True,
        data={"session_initialized": True},
        message="Session state initialized",
        modified_context={"session_data": session_data}
    )


@register_hook(
    hook_type=HookType.ON_SESSION_END,
    name="save_session_data",
    priority=HookPriority.CRITICAL
)
def save_session_data(context: HookContext) -> HookResult:
    """Save session data at end"""
    try:
        session_data = context.data.get("session_data", {})
        session_data["session_end"] = datetime.now().isoformat()

        # Calculate session duration
        if "session_start" in session_data:
            start = datetime.fromisoformat(session_data["session_start"])
            end = datetime.fromisoformat(session_data["session_end"])
            duration_minutes = (end - start).total_seconds() / 60
            session_data["duration_minutes"] = duration_minutes

        return HookResult(
            success=True,
            data={"session_saved": True, "session_data": session_data},
            message="Session data saved successfully"
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to save session data: {str(e)}"
        )


# ============================================================================
# ASSESSMENT HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.BEFORE_ASSESSMENT,
    name="check_assessment_prerequisites",
    priority=HookPriority.HIGH
)
def check_assessment_prerequisites(context: HookContext) -> HookResult:
    """Check if learner is ready for assessment"""
    profile = context.data.get("learner_profile", {})

    # Check if assessment was done recently (within 2 weeks)
    last_assessment = profile.get("last_assessment_date")
    if last_assessment:
        last_date = datetime.fromisoformat(last_assessment)
        days_since = (datetime.now() - last_date).days

        if days_since < 14:
            return HookResult(
                success=True,
                data={
                    "can_assess": True,
                    "note": "Recent assessment found, will proceed with update"
                },
                message=f"Assessment done {days_since} days ago, proceeding"
            )

    return HookResult(
        success=True,
        data={"can_assess": True, "note": "Ready for assessment"},
        message="Assessment prerequisites met"
    )


@register_hook(
    hook_type=HookType.AFTER_ASSESSMENT,
    name="update_learner_level",
    priority=HookPriority.CRITICAL
)
def update_learner_level(context: HookContext) -> HookResult:
    """Update learner's CEFR level after assessment"""
    try:
        assessment_result = context.data.get("assessment_result", {})
        new_level = assessment_result.get("assigned_level")

        if not new_level:
            return HookResult(
                success=False,
                data={},
                error="No level assigned in assessment result"
            )

        # Update profile
        profile = context.data.get("learner_profile", {})
        old_level = profile.get("current_level")
        profile["current_level"] = new_level
        profile["last_assessment_date"] = datetime.now().isoformat()

        return HookResult(
            success=True,
            data={
                "level_updated": True,
                "old_level": old_level,
                "new_level": new_level,
                "change": old_level != new_level
            },
            message=f"Level updated from {old_level} to {new_level}",
            modified_context={"learner_profile": profile}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to update level: {str(e)}"
        )


# ============================================================================
# LESSON HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.BEFORE_LESSON,
    name="check_prerequisites",
    priority=HookPriority.HIGH
)
def check_lesson_prerequisites(context: HookContext) -> HookResult:
    """Check if learner meets lesson prerequisites"""
    lesson_plan = context.data.get("lesson_plan", {})
    required_level = lesson_plan.get("required_level", "A1")
    current_level = context.current_level

    level_order = ["A1", "A2", "B1", "B2", "C1", "C2"]

    try:
        current_idx = level_order.index(current_level)
        required_idx = level_order.index(required_level)
    except ValueError:
        return HookResult(
            success=False,
            data={},
            error=f"Invalid CEFR level: {current_level} or {required_level}"
        )

    if current_idx < required_idx:
        return HookResult(
            success=True,
            data={
                "prerequisites_met": False,
                "recommendation": f"Complete {required_level} prerequisites first"
            },
            message="Prerequisites not met, lesson adjusted",
            modified_context={"lesson_adjusted": True}
        )

    return HookResult(
        success=True,
        data={"prerequisites_met": True},
        message="Lesson prerequisites met"
    )


@register_hook(
    hook_type=HookType.AFTER_LESSON,
    name="update_srs_schedule",
    priority=HookPriority.HIGH
)
def update_srs_after_lesson(context: HookContext) -> HookResult:
    """Update SRS schedule with new items from lesson"""
    try:
        new_vocabulary = context.data.get("lesson_vocabulary", [])

        srs_updates = []
        for vocab_item in new_vocabulary:
            srs_updates.append({
                "item": vocab_item["word"],
                "type": "vocabulary",
                "scheduled": datetime.now() + timedelta(days=1),
                "interval": 1,
                "ease_factor": 2.5
            })

        return HookResult(
            success=True,
            data={
                "srs_updated": True,
                "items_added": len(srs_updates),
                "items": srs_updates
            },
            message=f"Added {len(srs_updates)} items to SRS schedule",
            modified_context={"srs_updates": srs_updates}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to update SRS: {str(e)}"
        )


@register_hook(
    hook_type=HookType.AFTER_LESSON,
    name="update_progress_metrics",
    priority=HookPriority.NORMAL
)
def update_progress_metrics(context: HookContext) -> HookResult:
    """Update progress tracking metrics after lesson"""
    try:
        session_data = context.data.get("session_data", {})

        # Update session data
        session_data["lessons_completed"] = session_data.get("lessons_completed", 0) + 1

        lesson_type = context.data.get("lesson_type", "general")
        activities = session_data.get("activities_completed", [])
        activities.append(lesson_type)
        session_data["activities_completed"] = activities

        return HookResult(
            success=True,
            data={
                "progress_updated": True,
                "lessons_completed": session_data.get("lessons_completed", 1)
            },
            message="Progress metrics updated",
            modified_context={"session_data": session_data}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to update progress: {str(e)}"
        )


# ============================================================================
# SRS HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.BEFORE_SRS_UPDATE,
    name="validate_srs_update",
    priority=HookPriority.NORMAL
)
def validate_srs_update(context: HookContext) -> HookResult:
    """Validate SRS update data before processing"""
    try:
        quality = context.data.get("quality")
        item_id = context.data.get("item_id")

        if quality is None:
            return HookResult(
                success=False,
                data={},
                error="Quality rating not provided"
            )

        if not isinstance(quality, int) or quality < 0 or quality > 5:
            return HookResult(
                success=False,
                data={},
                error=f"Invalid quality rating: {quality}. Must be 0-5."
            )

        return HookResult(
            success=True,
            data={"validation_passed": True},
            message="SRS update validated"
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Validation failed: {str(e)}"
        )


@register_hook(
    hook_type=HookType.AFTER_SRS_UPDATE,
    name="update_retention_metrics",
    priority=HookPriority.NORMAL
)
def update_retention_metrics(context: HookContext) -> HookResult:
    """Update retention metrics after SRS update"""
    try:
        quality = context.data.get("quality", 0)

        # Track success/failure
        success = quality >= 3

        # Get current retention metrics
        retention_data = context.data.get("retention_metrics", {})
        retention_data["total_reviews"] = retention_data.get("total_reviews", 0) + 1
        retention_data["successful_reviews"] = retention_data.get("successful_reviews", 0) + (1 if success else 0)

        # Calculate retention rate
        total = retention_data["total_reviews"]
        successful = retention_data["successful_reviews"]
        retention_rate = successful / total if total > 0 else 0

        retention_data["retention_rate"] = retention_rate

        return HookResult(
            success=True,
            data={
                "retention_updated": True,
                "retention_rate": retention_rate,
                "total_reviews": total
            },
            message=f"Retention rate: {retention_rate:.2%}",
            modified_context={"retention_metrics": retention_data}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to update retention: {str(e)}"
        )


# ============================================================================
# ERROR HANDLING HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.ON_ERROR_TRIGGERED,
    name="log_error_context",
    priority=HookPriority.CRITICAL
)
def log_error_context(context: HookContext) -> HookResult:
    """Log detailed context when error is triggered"""
    try:
        error_data = {
            "timestamp": datetime.now().isoformat(),
            "session_id": context.session_id,
            "learner_id": context.learner_id,
            "language": context.language,
            "current_level": context.current_level,
            "activity": context.data.get("current_activity"),
            "context_snapshot": dict(context.data)
        }

        # In production, this would go to structured logging system
        return HookResult(
            success=True,
            data={"error_logged": True},
            message="Error context logged"
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to log error: {str(e)}"
        )


@register_hook(
    hook_type=HookType.ON_ERROR_TRIGGERED,
    name="determine_error_recovery_strategy",
    priority=HookPriority.HIGH
)
def determine_error_recovery_strategy(context: HookContext) -> HookResult:
    """Determine appropriate recovery strategy for error"""
    error_type = context.data.get("error_type", "unknown")
    severity = context.data.get("severity", "medium")

    strategies = {
        "affective_filter_high": {
            "strategy": "simplify_and_encourage",
            "actions": ["reduce_difficulty", "increase_scaffolding", "positive_feedback"]
        },
        "comprehension_failure": {
            "strategy": "rephrase_and_simplify",
            "actions": ["use_different_words", "visual_support", "check_understanding"]
        },
        "technical_error": {
            "strategy": "graceful_degradation",
            "actions": ["use_cached_content", "simplify_activity", "notify_user"]
        }
    }

    strategy = strategies.get(error_type, strategies["technical_error"])

    return HookResult(
        success=True,
        data={
            "recovery_strategy": strategy,
            "error_type": error_type,
            "severity": severity
        },
        message=f"Recovery strategy: {strategy['strategy']}",
        modified_context={"recovery_strategy": strategy}
    )


# ============================================================================
# SPECIALIZED HOOKS
# ============================================================================

@register_hook(
    hook_type=HookType.ON_AFFECTIVE_FILTER_HIGH,
    name="apply_affective_filter_interventions",
    priority=HookPriority.CRITICAL
)
def apply_affective_filter_interventions(context: HookContext) -> HookResult:
    """Apply interventions when learner's affective filter is high"""
    try:
        interventions = {
            "immediate": [
                "acknowledge_feelings",
                "normalize_struggle",
                "reduce_complexity"
            ],
            "ongoing": [
                "increase_positive_feedback_ratio",
                "lower_stakes",
                "more_scaffolding"
            ]
        }

        # Modify lesson parameters
        modified_lesson = context.data.get("lesson_plan", {})
        modified_lesson["complexity_reduction"] = 0.5  # Reduce by half CEFR level
        modified_lesson["positive_feedback_ratio"] = 4  # 4:1 instead of 3:1
        modified_lesson["scaffolding_level"] = "high"

        return HookResult(
            success=True,
            data={
                "interventions_applied": True,
                "interventions": interventions
            },
            message="Affective filter interventions applied",
            modified_context={"lesson_plan": modified_lesson}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to apply interventions: {str(e)}"
        )


@register_hook(
    hook_type=HookType.ON_PLATEAU_DETECTED,
    name="generate_plateau_recommendations",
    priority=HookPriority.HIGH
)
def generate_plateau_recommendations(context: HookContext) -> HookResult:
    """Generate recommendations when learner plateau is detected"""
    try:
        plateau_type = context.data.get("plateau_type", "unknown")
        plateau_duration = context.data.get("plateau_duration_days", 0)

        recommendations = {
            "proficiency_plateau": [
                "Increase difficulty by 0.5 CEFR level",
                "Introduce more complex content",
                "Focus on advanced structures"
            ],
            "engagement_plateau": [
                "Vary activity types",
                "Introduce real-world applications",
                "Add gamification elements"
            ],
            "retention_plateau": [
                "Review SRS schedule",
                "Increase practice variety",
                "Focus on weaker skills"
            ]
        }

        specific_recommendations = recommendations.get(plateau_type, recommendations["proficiency_plateau"])

        return HookResult(
            success=True,
            data={
                "recommendations": specific_recommendations,
                "plateau_type": plateau_type,
                "duration": plateau_duration
            },
            message=f"Plateau detected: {plateau_type}",
            modified_context={"plateau_recommendations": specific_recommendations}
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to generate recommendations: {str(e)}"
        )


@register_hook(
    hook_type=HookType.ON_BREAKTHROUGH_DETECTED,
    name="celebrate_breakthrough",
    priority=HookPriority.NORMAL
)
def celebrate_breakthrough(context: HookContext) -> HookResult:
    """Celebrate and reinforce learner breakthrough"""
    try:
        breakthrough_type = context.data.get("breakthrough_type", "unknown")

        celebration_message = f"🎉 Great progress! You've made a breakthrough in {breakthrough_type}!"

        reinforcement = {
            "acknowledge": "Your consistent practice is paying off",
            "reinforce": "Keep this momentum going",
            "challenge": "Ready to push to the next level?"
        }

        return HookResult(
            success=True,
            data={
                "celebration": celebration_message,
                "reinforcement": reinforcement,
                "breakthrough_type": breakthrough_type
            },
            message=celebration_message
        )
    except Exception as e:
        return HookResult(
            success=False,
            data={},
            error=f"Failed to celebrate: {str(e)}"
        )


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_context(
    hook_type: HookType,
    session_id: str,
    learner_id: str,
    language: str,
    current_level: str,
    **data
) -> HookContext:
    """Utility function to create hook context"""
    return HookContext(
        hook_type=hook_type,
        timestamp=datetime.now(),
        session_id=session_id,
        learner_id=learner_id,
        language=language,
        current_level=current_level,
        data=data
    )


def execute_hook_sequence(
    session_id: str,
    learner_id: str,
    language: str,
    current_level: str,
    sequence: list[tuple[HookType, dict]]
) -> list[HookResult]:
    """Execute a sequence of hooks"""
    all_results = []

    for hook_type, hook_data in sequence:
        context = create_context(
            hook_type=hook_type,
            session_id=session_id,
            learner_id=learner_id,
            language=language,
            current_level=current_level,
            **hook_data
        )

        results = execute_hooks(hook_type, context)
        all_results.extend(results)

        # Check if any critical hook failed
        for result in results:
            if not result.success:
                # Could implement rollback logic here
                pass

    return all_results


# Example usage
if __name__ == "__main__":
    print("Hook System Initialized")

    # Test: Execute session start hooks
    context = create_context(
        hook_type=HookType.ON_SESSION_START,
        session_id="test_session_001",
        learner_id="learner_123",
        language="EN",
        current_level="B1"
    )

    results = execute_hooks(HookType.ON_SESSION_START, context)

    print(f"\nSession Start Hooks Executed: {len(results)} results")
    for result in results:
        print(f"  - {result.success}: {result.message or result.error}")

    # Get statistics
    stats = hook_registry.get_hook_statistics()
    print(f"\nHook Statistics:")
    print(f"  Total hooks: {stats['total_hooks']}")
    print(f"  Enabled hooks: {stats['enabled_hooks']}")
    print(f"  Total executions: {stats['total_executions']}")
