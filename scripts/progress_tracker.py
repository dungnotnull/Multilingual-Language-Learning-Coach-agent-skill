#!/usr/bin/env python3
"""
Progress Tracker for Language Learning
Monitors learning trajectory, progress metrics, and generates adaptation recommendations.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import json


class CEFRLevel(Enum):
    """CEFR proficiency levels"""
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class Skill(Enum):
    """Language skills"""
    LISTENING = "listening"
    READING = "reading"
    SPEAKING = "speaking"
    WRITING = "writing"


class MetricType(Enum):
    """Types of progress metrics"""
    SRS_RETENTION = "srs_retention"
    LESSON_COMPLETION = "lesson_completion"
    TIME_ON_TASK = "time_on_task"
    ERROR_PATTERNS = "error_patterns"
    VOCABULARY_GROWTH = "vocabulary_growth"
    GRAMMAR_MASTERY = "grammar_mastery"


@dataclass
class SkillLevel:
    """Proficiency level for a specific skill"""
    skill: Skill
    level: CEFRLevel
    confidence: float  # 0.0-1.0
    last_assessed: str


@dataclass
class LearningSession:
    """Record of a learning session"""
    session_id: str
    start_time: str
    end_time: str
    duration_minutes: int
    lesson_type: str
    activities: List[str]
    skills_practiced: List[Skill]
    srs_items_reviewed: int
    srs_items_new: int
    errors_encountered: List[str]
    achievements: List[str]
    learner_satisfaction: int  # 1-5 scale
    perceived_difficulty: int  # 1-5 scale


@dataclass
class ProgressMetric:
    """A single progress measurement"""
    metric_type: MetricType
    value: float
    timestamp: str
    context: Optional[str] = None


@dataclass
class ErrorPattern:
    """Recurring error pattern observed"""
    pattern_id: str
    description: str
    error_type: str  # grammar, vocabulary, pronunciation, pragmatic
    frequency: int  # number of occurrences
    first_observed: str
    last_observed: str
    severity: str  # global, local, minor
    status: str  # active, improving, resolved


@dataclass
class AdaptationRecommendation:
    """Recommendation for learning adaptation"""
    category: str  # difficulty, practice_type, frequency, focus
    recommendation: str
    rationale: str
    priority: str  # high, medium, low
    generated: str


@dataclass
class LearnerProfile:
    """Complete learner profile"""
    learner_id: str
    target_language: str
    native_language: str
    current_level: CEFRLevel
    skill_levels: List[SkillLevel]
    learning_goals: List[str]
    time_commitment_weekly: int  # minutes
    start_date: str
    last_active: str
    total_study_time: int  # minutes
    sessions: List[LearningSession]
    metrics: List[ProgressMetric]
    error_patterns: List[ErrorPattern]
    recommendations: List[AdaptationRecommendation]
    notes: List[str]


class ProgressTracker:
    """
    Tracks learner progress and generates adaptation recommendations.
    """

    # Plateau detection thresholds
    PLATEAU_DAYS = 14
    PLATEAU_IMPROVEMENT_THRESHOLD = 0.05  # 5% improvement

    # Breakthrough indicators
    BREAKTHROUGH_IMPROVEMENT = 0.15  # 15% improvement in short time
    BREAKTHROUGH_WINDOW_DAYS = 7

    def __init__(self):
        self.profiles: Dict[str, LearnerProfile] = {}

    def create_profile(
        self,
        learner_id: str,
        target_language: str,
        native_language: str,
        initial_level: CEFRLevel,
        learning_goals: List[str],
        time_commitment_weekly: int
    ) -> LearnerProfile:
        """Create a new learner profile."""
        profile = LearnerProfile(
            learner_id=learner_id,
            target_language=target_language,
            native_language=native_language,
            current_level=initial_level,
            skill_levels=[
                SkillLevel(
                    skill=skill,
                    level=initial_level,
                    confidence=0.7,
                    last_assessed=datetime.now().isoformat()
                )
                for skill in Skill
            ],
            learning_goals=learning_goals,
            time_commitment_weekly=time_commitment_weekly,
            start_date=datetime.now().isoformat(),
            last_active=datetime.now().isoformat(),
            total_study_time=0,
            sessions=[],
            metrics=[],
            error_patterns=[],
            recommendations=[],
            notes=[]
        )

        self.profiles[learner_id] = profile
        return profile

    def record_session(
        self,
        learner_id: str,
        session: LearningSession
    ) -> None:
        """Record a completed learning session."""
        if learner_id not in self.profiles:
            raise ValueError(f"Learner {learner_id} not found")

        profile = self.profiles[learner_id]
        profile.sessions.append(session)
        profile.total_study_time += session.duration_minutes
        profile.last_active = session.end_time

        # Update metrics
        self._update_session_metrics(learner_id, session)

        # Check for adaptations needed
        recommendations = self._analyze_progress(learner_id)
        profile.recommendations = recommendations

    def update_skill_level(
        self,
        learner_id: str,
        skill: Skill,
        new_level: CEFRLevel,
        confidence: float
    ) -> None:
        """Update proficiency level for a specific skill."""
        if learner_id not in self.profiles:
            raise ValueError(f"Learner {learner_id} not found")

        profile = self.profiles[learner_id]

        # Update existing skill level or add new one
        for skill_level in profile.skill_levels:
            if skill_level.skill == skill:
                skill_level.level = new_level
                skill_level.confidence = confidence
                skill_level.last_assessed = datetime.now().isoformat()
                break
        else:
            profile.skill_levels.append(SkillLevel(
                skill=skill,
                level=new_level,
                confidence=confidence,
                last_assessed=datetime.now().isoformat()
            ))

        # Recalculate overall level
        self._update_overall_level(learner_id)

    def add_error_pattern(
        self,
        learner_id: str,
        error_description: str,
        error_type: str,
        severity: str
    ) -> None:
        """Record or update an error pattern."""
        if learner_id not in self.profiles:
            raise ValueError(f"Learner {learner_id} not found")

        profile = self.profiles[learner_id]
        now = datetime.now().isoformat()

        # Check if pattern already exists
        for pattern in profile.error_patterns:
            if pattern.description == error_description:
                pattern.frequency += 1
                pattern.last_observed = now
                return

        # Create new pattern
        pattern_id = f"error_{len(profile.error_patterns) + 1:03d}"
        profile.error_patterns.append(ErrorPattern(
            pattern_id=pattern_id,
            description=error_description,
            error_type=error_type,
            frequency=1,
            first_observed=now,
            last_observed=now,
            severity=severity,
            status="active"
        ))

    def _update_session_metrics(
        self,
        learner_id: str,
        session: LearningSession
    ) -> None:
        """Update metrics based on completed session."""
        profile = self.profiles[learner_id]
        now = datetime.now().isoformat()

        # SRS retention metric
        if session.srs_items_reviewed > 0:
            # This would come from actual SRS performance
            # Placeholder for now
            pass

        # Lesson completion metric
        completion_metric = ProgressMetric(
            metric_type=MetricType.LESSON_COMPLETION,
            value=1.0,  # Completed
            timestamp=now,
            context=session.lesson_type
        )
        profile.metrics.append(completion_metric)

        # Time on task metric
        time_metric = ProgressMetric(
            metric_type=MetricType.TIME_ON_TASK,
            value=session.duration_minutes,
            timestamp=now,
            context=session.lesson_type
        )
        profile.metrics.append(time_metric)

    def _analyze_progress(
        self,
        learner_id: str
    ) -> List[AdaptationRecommendation]:
        """Analyze progress and generate recommendations."""
        if learner_id not in self.profiles:
            return []

        profile = self.profiles[learner_id]
        recommendations = []
        now = datetime.now()

        # Check for plateau
        plateau_detected, plateau_type = self._detect_plateau(learner_id)
        if plateau_detected:
            recommendations.append(AdaptationRecommendation(
                category="difficulty",
                recommendation=f"Adjust difficulty - learner plateaued in {plateau_type}",
                rationale="No significant progress in past 14 days",
                priority="high",
                generated=now.isoformat()
            ))

        # Check for breakthrough
        breakthrough = self._detect_breakthrough(learner_id)
        if breakthrough:
            recommendations.append(AdaptationRecommendation(
                category="difficulty",
                recommendation="Increase difficulty - breakthrough detected",
                rationale="Rapid improvement suggests readiness for next level",
                priority="medium",
                generated=now.isoformat()
            ))

        # Analyze error patterns
        error_recommendations = self._analyze_error_patterns(learner_id)
        recommendations.extend(error_recommendations)

        # Check practice balance
        balance_recommendations = self._check_practice_balance(learner_id)
        recommendations.extend(balance_recommendations)

        # Check time alignment
        time_recommendations = self._check_time_alignment(learner_id)
        recommendations.extend(time_recommendations)

        return recommendations

    def _detect_plateau(
        self,
        learner_id: str
    ) -> Tuple[bool, str]:
        """Detect if learner has plateaued."""
        profile = self.profiles[learner_id]
        cutoff = datetime.now() - timedelta(days=self.PLATEAU_DAYS)

        # Get recent metrics
        recent_metrics = [
            m for m in profile.metrics
            if datetime.fromisoformat(m.timestamp) >= cutoff
        ]

        if not recent_metrics:
            return False, ""

        # Check for improvement in key metrics
        # Simplified: check session satisfaction trends
        recent_sessions = [
            s for s in profile.sessions
            if datetime.fromisoformat(s.start_time) >= cutoff
        ]

        if len(recent_sessions) < 3:
            return False, ""

        # Check satisfaction trend
        avg_satisfaction = sum(s.learner_satisfaction for s in recent_sessions) / len(recent_sessions)
        if avg_satisfaction < 3.0:
            return True, "engagement"

        # Check perceived difficulty
        avg_difficulty = sum(s.perceived_difficulty for s in recent_sessions) / len(recent_sessions)
        if avg_difficulty > 4.5:  # Too easy
            return True, "proficiency (too easy)"
        elif avg_difficulty < 2.5:  # Too hard
            return True, "proficiency (too hard)"

        return False, ""

    def _detect_breakthrough(
        self,
        learner_id: str
    ) -> bool:
        """Detect if learner has made a breakthrough."""
        profile = self.profiles[learner_id]
        cutoff = datetime.now() - timedelta(days=self.BREAKTHROUGH_WINDOW_DAYS)

        # Get recent sessions
        recent_sessions = [
            s for s in profile.sessions
            if datetime.fromisoformat(s.start_time) >= cutoff
        ]

        if len(recent_sessions) < 3:
            return False

        # Check for rapid improvement in satisfaction or decreased difficulty perception
        first_half = recent_sessions[:len(recent_sessions)//2]
        second_half = recent_sessions[len(recent_sessions)//2:]

        first_sat = sum(s.learner_satisfaction for s in first_half) / len(first_half)
        second_sat = sum(s.learner_satisfaction for s in second_half) / len(second_half)

        first_diff = sum(s.perceived_difficulty for s in first_half) / len(first_half)
        second_diff = sum(s.perceived_difficulty for s in second_half) / len(second_half)

        sat_improvement = (second_sat - first_sat) / first_sat
        diff_decrease = (first_diff - second_diff) / first_diff if first_diff > 0 else 0

        return (sat_improvement > self.BREAKTHROUGH_IMPROVEMENT or
                diff_decrease > self.BREAKTHROUGH_IMPROVEMENT)

    def _analyze_error_patterns(
        self,
        learner_id: str
    ) -> List[AdaptationRecommendation]:
        """Analyze error patterns and generate recommendations."""
        profile = self.profiles[learner_id]
        recommendations = []

        # Group errors by type
        error_types = {}
        for pattern in profile.error_patterns:
            if pattern.status == "active":
                if pattern.error_type not in error_types:
                    error_types[pattern.error_type] = []
                error_types[pattern.error_type].append(pattern)

        # Check for dominant error types
        for error_type, patterns in error_types.items():
            total_freq = sum(p.frequency for p in patterns)
            if total_freq >= 5:
                recommendations.append(AdaptationRecommendation(
                    category="focus",
                    recommendation=f"Target practice: {error_type} errors",
                    rationale=f"High frequency ({total_freq} occurrences) suggests need for focused practice",
                    priority="high" if error_type == "grammar" else "medium",
                    generated=datetime.now().isoformat()
                ))

        return recommendations

    def _check_practice_balance(
        self,
        learner_id: str
    ) -> List[AdaptationRecommendation]:
        """Check if practice is balanced across skills."""
        profile = self.profiles[learner_id]
        recommendations = []

        if not profile.sessions:
            return recommendations

        # Count practice by skill
        skill_counts = {skill.value: 0 for skill in Skill}
        for session in profile.sessions:
            for skill in session.skills_practiced:
                skill_counts[skill.value] += 1

        total = sum(skill_counts.values())
        if total == 0:
            return recommendations

        # Check for imbalance (any skill < 15% or > 40%)
        for skill, count in skill_counts.items():
            percentage = count / total
            if percentage < 0.15:
                recommendations.append(AdaptationRecommendation(
                    category="practice_type",
                    recommendation=f"Increase {skill} practice",
                    rationale=f"{skill} represents only {percentage:.0%} of practice",
                    priority="medium",
                    generated=datetime.now().isoformat()
                ))
            elif percentage > 0.40:
                recommendations.append(AdaptationRecommendation(
                    category="practice_type",
                    recommendation=f"Balance with more skill variety",
                    rationale=f"{skill} dominates practice at {percentage:.0%}",
                    priority="low",
                    generated=datetime.now().isoformat()
                ))

        return recommendations

    def _check_time_alignment(
        self,
        learner_id: str
    ) -> List[AdaptationRecommendation]:
        """Check if actual study time aligns with commitment."""
        profile = self.profiles[learner_id]
        recommendations = []

        if not profile.sessions:
            return recommendations

        # Calculate actual weekly average over past 4 weeks
        cutoff = datetime.now() - timedelta(weeks=4)
        recent_sessions = [
            s for s in profile.sessions
            if datetime.fromisoformat(s.start_time) >= cutoff
        ]

        if not recent_sessions:
            return recommendations

        weekly_actual = sum(s.duration_minutes for s in recent_sessions) / 4
        target = profile.time_commitment_weekly

        ratio = weekly_actual / target if target > 0 else 0

        if ratio < 0.5:
            recommendations.append(AdaptationRecommendation(
                category="frequency",
                recommendation="Increase study frequency to meet goals",
                rationale=f"Studying {ratio:.0%} of committed time",
                priority="high",
                generated=datetime.now().isoformat()
            ))
        elif ratio > 1.2:
            recommendations.append(AdaptationRecommendation(
                category="frequency",
                recommendation="Consider adjusting goals or maintaining pace",
                rationale=f"Exceeding committed time by {ratio:.0%} - excellent momentum",
                priority="low",
                generated=datetime.now().isoformat()
            ))

        return recommendations

    def _update_overall_level(self, learner_id: str) -> None:
        """Update overall CEFR level based on skill levels."""
        profile = self.profiles[learner_id]

        if not profile.skill_levels:
            return

        # Simple approach: median of skill levels
        level_order = [CEFRLevel.A1, CEFRLevel.A2, CEFRLevel.B1,
                      CEFRLevel.B2, CEFRLevel.C1, CEFRLevel.C2]

        level_values = []
        for skill_level in profile.skill_levels:
            idx = level_order.index(skill_level.level)
            level_values.append(idx)

        if level_values:
            median_idx = sorted(level_values)[len(level_values) // 2]
            profile.current_level = level_order[median_idx]

    def get_profile_summary(self, learner_id: str) -> Dict:
        """Get summary of learner profile."""
        if learner_id not in self.profiles:
            return {}

        profile = self.profiles[learner_id]

        return {
            'learner_id': profile.learner_id,
            'target_language': profile.target_language,
            'current_level': profile.current_level.value,
            'skill_levels': {
                sl.skill.value: {
                    'level': sl.level.value,
                    'confidence': round(sl.confidence, 2)
                }
                for sl in profile.skill_levels
            },
            'total_study_hours': round(profile.total_study_time / 60, 1),
            'total_sessions': len(profile.sessions),
            'active_error_patterns': len([p for p in profile.error_patterns if p.status == 'active']),
            'pending_recommendations': len(profile.recommendations),
            'last_active': profile.last_active
        }

    def export_profile(self, learner_id: str) -> str:
        """Export learner profile as JSON."""
        if learner_id not in self.profiles:
            raise ValueError(f"Learner {learner_id} not found")

        profile = self.profiles[learner_id]

        # Convert dataclasses to dicts and handle enums
        data = asdict(profile)

        # Convert enums to strings
        def convert_enum(obj):
            if isinstance(obj, Enum):
                return obj.value
            elif isinstance(obj, list):
                return [convert_enum(item) for item in obj]
            elif isinstance(obj, dict):
                return {k: convert_enum(v) for k, v in obj.items()}
            return obj

        data = convert_enum(data)

        return json.dumps(data, indent=2)


# CLI interface for standalone usage
if __name__ == '__main__':
    import sys

    tracker = ProgressTracker()

    print("Progress Tracker initialized")
    print("Commands: create, session, summary, export")

    while True:
        try:
            command = input("> ").strip().split()
            if not command:
                continue

            cmd = command[0].lower()

            if cmd == 'create':
                learner_id = command[1]
                profile = tracker.create_profile(
                    learner_id=learner_id,
                    target_language=command[2],
                    native_language=command[3],
                    initial_level=CEFRLevel(command[4]),
                    learning_goals=[],
                    time_commitment_weekly=int(command[5])
                )
                print(f"Created profile for {learner_id}")

            elif cmd == 'summary':
                learner_id = command[1]
                summary = tracker.get_profile_summary(learner_id)
                print(json.dumps(summary, indent=2))

            elif cmd in ['exit', 'quit']:
                break

            else:
                print("Unknown command")

        except (EOFError, KeyboardInterrupt):
            break
        except Exception as e:
            print(f"Error: {e}")

    sys.exit(0)
