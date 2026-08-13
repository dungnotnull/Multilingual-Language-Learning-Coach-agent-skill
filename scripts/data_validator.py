#!/usr/bin/env python3
"""
Data Validation Script for Multilingual Language Tutor
Validates data integrity, consistency, and quality across all data stores.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
import json


class ValidationSeverity(Enum):
    """Severity levels for validation issues"""
    CRITICAL = "critical"  # Data cannot be used
    HIGH = "high"  # Data has major issues
    MEDIUM = "medium"  # Data has minor issues
    LOW = "low"  # Data has cosmetic issues
    INFO = "info"  # Informational only


@dataclass
class ValidationIssue:
    """Represents a validation issue"""
    code: str
    severity: ValidationSeverity
    message: str
    location: str
    affected_records: int
    recommendation: str
    metadata: Dict[str, Any]


class DataValidator:
    """
    Comprehensive data validation system for all data types.
    Validates integrity, consistency, quality, and research alignment.
    """

    def __init__(self):
        self.issues: List[ValidationIssue] = []
        self.validation_results: Dict[str, Any] = {}

    def validate_lesson_data(self, lesson: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate a single lesson for completeness and quality"""
        issues = []

        # Required fields check
        required_fields = [
            "language", "cefr_level", "lesson_type", "topic",
            "title", "content", "objectives"
        ]

        for field in required_fields:
            if field not in lesson:
                issues.append(ValidationIssue(
                    code="MISSING_REQUIRED_FIELD",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Missing required field: {field}",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation=f"Add the '{field}' field to the lesson data"
                ))

        # Language code validation
        if "language" in lesson:
            valid_languages = ["EN", "JP", "CN", "KR", "VN", "RU", "FR", "TH"]
            if lesson["language"] not in valid_languages:
                issues.append(ValidationIssue(
                    code="INVALID_LANGUAGE_CODE",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Invalid language code: {lesson['language']}",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation=f"Use one of: {', '.join(valid_languages)}"
                ))

        # CEFR level validation
        if "cefr_level" in lesson:
            valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
            if lesson["cefr_level"] not in valid_levels:
                issues.append(ValidationIssue(
                    code="INVALID_CEFR_LEVEL",
                    severity=ValidationSeverity.HIGH,
                    message=f"Invalid CEFR level: {lesson['cefr_level']}",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation=f"Use one of: {', '.join(valid_levels)}"
                ))

        # Content quality checks
        if "content" in lesson:
            content = lesson["content"]
            if not isinstance(content, dict):
                issues.append(ValidationIssue(
                    code="INVALID_CONTENT_TYPE",
                    severity=ValidationSeverity.HIGH,
                    message="Content must be a dictionary",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Ensure content is structured as a dictionary"
                ))
            else:
                # Check for required content sections
                required_sections = ["warm_up", "core_content", "practice"]
                for section in required_sections:
                    if section not in content:
                        issues.append(ValidationIssue(
                            code="MISSING_CONTENT_SECTION",
                            severity=ValidationSeverity.MEDIUM,
                            message=f"Missing content section: {section}",
                            location=f"lesson:{lesson.get('title', 'unknown')}",
                            affected_records=1,
                            recommendation=f"Add '{section}' section to lesson content"
                        ))

        # Objectives quality check
        if "objectives" in lesson:
            objectives = lesson["objectives"]
            if not isinstance(objectives, list) or len(objectives) == 0:
                issues.append(ValidationIssue(
                    code="INVALID_OBJECTIVES",
                    severity=ValidationSeverity.HIGH,
                    message="Objectives must be a non-empty list",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Add 2-5 specific learning objectives"
                ))
            else:
                # Check if objectives are CEFR-aligned
                for obj in objectives:
                    if isinstance(obj, str) and len(obj) < 10:
                        issues.append(ValidationIssue(
                            code="VAGUE_OBJECTIVE",
                            severity=ValidationSeverity.LOW,
                            message=f"Objective too vague: '{obj}'",
                            location=f"lesson:{lesson.get('title', 'unknown')}",
                            affected_records=1,
                            recommendation="Make objectives specific and measurable"
                        ))

        # Research methodology check
        if "methodology" not in lesson:
            issues.append(ValidationIssue(
                code="MISSING_METHODOLOGY",
                severity=ValidationSeverity.MEDIUM,
                message="No research methodology specified",
                location=f"lesson:{lesson.get('title', 'unknown')}",
                affected_records=1,
                recommendation="Add methodology field referencing SLA research (e.g., 'comprehensible_input', 'tslt')"
            ))

        # Affective filter check
        if "content" in lesson:
            content = lesson["content"]
            has_affective_support = any(
                "encouraging" in str(section).lower() or
                "anxiety" in str(section).lower() or
                "confidence" in str(section).lower()
                for section in content.values()
            )

            if not has_affective_support:
                issues.append(ValidationIssue(
                    code="MISSING_AFFECTIVE_SUPPORT",
                    severity=ValidationSeverity.LOW,
                    message="No explicit affective filter support detected",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Add encouraging elements to reduce learner anxiety"
                ))

        return issues

    def validate_srs_item(self, item: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate a single SRS item"""
        issues = []

        # Required fields
        required_fields = ["item", "translation", "item_type", "language"]
        for field in required_fields:
            if field not in item:
                issues.append(ValidationIssue(
                    code="MISSING_REQUIRED_FIELD",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Missing required field: {field}",
                    location=f"srs_item:{item.get('item_id', 'unknown')}",
                    affected_records=1,
                    recommendation=f"Add the '{field}' field"
                ))

        # SRS parameter validation
        if "ease_factor" in item:
            ef = item["ease_factor"]
            if not isinstance(ef, (int, float)) or ef < 1.3:
                issues.append(ValidationIssue(
                    code="INVALID_EASE_FACTOR",
                    severity=ValidationSeverity.HIGH,
                    message=f"Invalid ease factor: {ef} (must be ≥ 1.3)",
                    location=f"srs_item:{item.get('item_id', 'unknown')}",
                    affected_records=1,
                    recommendation="Set ease factor to 2.5 for new items"
                ))

        if "interval_days" in item:
            interval = item["interval_days"]
            if not isinstance(interval, int) or interval < 1:
                issues.append(ValidationIssue(
                    code="INVALID_INTERVAL",
                    severity=ValidationSeverity.HIGH,
                    message=f"Invalid interval: {interval} (must be ≥ 1)",
                    location=f"srs_item:{item.get('item_id', 'unknown')}",
                    affected_records=1,
                    recommendation="Set interval to 1 for new items"
                ))

        # Check for context example
        if "context_example" not in item:
            issues.append(ValidationIssue(
                code="MISSING_CONTEXT",
                severity=ValidationSeverity.LOW,
                message="No context example provided",
                location=f"srs_item:{item.get('item_id', 'unknown')}",
                affected_records=1,
                recommendation="Add example sentence showing usage"
            ))

        return issues

    def validate_assessment(self, assessment: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate an assessment definition"""
        issues = []

        # Required fields
        required_fields = ["title", "sections", "questions", "scoring_rubric"]
        for field in required_fields:
            if field not in assessment:
                issues.append(ValidationIssue(
                    code="MISSING_REQUIRED_FIELD",
                    severity=ValidationSeverity.CRITICAL,
                    message=f"Missing required field: {field}",
                    location=f"assessment:{assessment.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation=f"Add the '{field}' field"
                ))

        # Duration validation
        if "duration_minutes" in assessment:
            duration = assessment["duration_minutes"]
            if duration < 5 or duration > 120:
                issues.append(ValidationIssue(
                    code="INVALID_DURATION",
                    severity=ValidationSeverity.MEDIUM,
                    message=f"Assessment duration unusual: {duration} minutes (recommended: 15-45)",
                    location=f"assessment:{assessment.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Set duration between 15-45 minutes"
                ))

        # Question quality check
        if "questions" in assessment:
            questions = assessment["questions"]
            if len(questions) < 5:
                issues.append(ValidationIssue(
                    code="TOO_FEW_QUESTIONS",
                    severity=ValidationSeverity.HIGH,
                    message=f"Too few questions: {len(questions)} (minimum 5 recommended)",
                    location=f"assessment:{assessment.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Add more questions for reliable assessment"
                ))

            if len(questions) > 50:
                issues.append(ValidationIssue(
                    code="TOO_MANY_QUESTIONS",
                    severity=ValidationSeverity.MEDIUM,
                    message=f"Too many questions: {len(questions)} (maximum 50 recommended)",
                    location=f"assessment:{assessment.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Consider splitting into multiple sections"
                ))

        # Scoring rubric validation
        if "scoring_rubric" in assessment:
            rubric = assessment["scoring_rubric"]
            if not isinstance(rubric, dict) or not rubric:
                issues.append(ValidationIssue(
                    code="INVALID_SCORING_RUBRIC",
                    severity=ValidationSeverity.HIGH,
                    message="Scoring rubric must be a non-empty dictionary",
                    location=f"assessment:{assessment.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Define clear scoring criteria with levels"
                ))

        return issues

    def validate_learner_profile(self, profile: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate learner profile data"""
        issues = []

        # CEFR level consistency
        if "overall_level" in profile:
            overall = profile["overall_level"]
            valid_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]

            if overall not in valid_levels:
                issues.append(ValidationIssue(
                    code="INVALID_CEFR_LEVEL",
                    severity=ValidationSeverity.HIGH,
                    message=f"Invalid overall level: {overall}",
                    location="learner_profile",
                    affected_records=1,
                    recommendation=f"Use one of: {', '.join(valid_levels)}"
                ))
            else:
                # Check skill levels against overall
                level_order = ["A1", "A2", "B1", "B2", "C1", "C2"]
                overall_idx = level_order.index(overall)

                for skill in ["listening_level", "reading_level", "speaking_level", "writing_level"]:
                    if skill in profile:
                        skill_level = profile[skill]
                        if skill_level not in valid_levels:
                            issues.append(ValidationIssue(
                                code=f"INVALID_{skill.upper()}_LEVEL",
                                severity=ValidationSeverity.MEDIUM,
                                message=f"Invalid {skill}: {skill_level}",
                                location="learner_profile",
                                affected_records=1,
                                recommendation=f"Use valid CEFR level for {skill}"
                            ))
                        else:
                            # Check if skill level is reasonable vs overall
                            try:
                                skill_idx = level_order.index(skill_level)
                                if abs(skill_idx - overall_idx) > 2:
                                    issues.append(ValidationIssue(
                                        code="SKILL_LEVEL_MISMATCH",
                                        severity=ValidationSeverity.LOW,
                                        message=f"{skill} level {skill_level} far from overall {overall}",
                                        location="learner_profile",
                                        affected_records=1,
                                        recommendation="Consider reassessing this skill"
                                    ))
                            except ValueError:
                                pass

        # Confidence score validation
        for field in ["overall_confidence", "listening_confidence", "reading_confidence",
                       "speaking_confidence", "writing_confidence"]:
            if field in profile:
                confidence = profile[field]
                if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 1):
                    issues.append(ValidationIssue(
                        code="INVALID_CONFIDENCE_SCORE",
                        severity=ValidationSeverity.MEDIUM,
                        message=f"Invalid {field}: {confidence} (must be 0-1)",
                        location="learner_profile",
                        affected_records=1,
                        recommendation="Use decimal between 0 and 1 for confidence scores"
                    ))

        return issues

    def validate_research_alignment(self, lesson: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate lesson alignment with SLA research"""
        issues = []

        # Check for i+1 compliance
        if "content" in lesson:
            content = lesson["content"]
            vocabulary = content.get("vocabulary", [])
            new_items = [v for v in vocabulary if v.get("new", True)]

            if len(new_items) > len(vocabulary) * 0.10:  # More than 10% new
                issues.append(ValidationIssue(
                    code="VIOLATES_I_PLUS_ONE",
                    severity=ValidationSeverity.HIGH,
                    message=f"Too many new vocabulary items: {len(new_items)}/{len(vocabulary)} (should be <10%)",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Reduce new items to maintain i+1 (95-98% known vocabulary)"
                ))

        # Check for spaced repetition integration
        if "srs_integration" not in lesson:
            issues.append(ValidationIssue(
                code="MISSING_SRS_INTEGRATION",
                severity=ValidationSeverity.MEDIUM,
                message="No spaced repetition integration detected",
                location=f"lesson:{lesson.get('title', 'unknown')}",
                affected_records=1,
                recommendation="Add SRS review section and new item scheduling"
            ))

        # Check for communicative approach
        if "lesson_type" in lesson and lesson["lesson_type"] != "pronunciation":
            has_communicative = any(
                "role-play" in str(content).lower() or
                "conversation" in str(content).lower() or
                "interaction" in str(content).lower() or
                "task" in str(content).lower()
                for section in content.values() if isinstance(content, dict)
            )

            if not has_communicative:
                issues.append(ValidationIssue(
                    code="MISSING_COMMUNICATIVE_ELEMENT",
                    severity=ValidationSeverity.MEDIUM,
                    message="No communicative element detected",
                    location=f"lesson:{lesson.get('title', 'unknown')}",
                    affected_records=1,
                    recommendation="Add communicative activity based on CLT/TBLT principles"
                ))

        return issues

    def run_comprehensive_validation(
        self,
        data: List[Dict],
        data_type: str
    ) -> Dict[str, Any]:
        """Run comprehensive validation on a dataset"""
        all_issues = []

        for item in data:
            if data_type == "lessons":
                all_issues.extend(self.validate_lesson_data(item))
                all_issues.extend(self.validate_research_alignment(item))
            elif data_type == "srs_items":
                all_issues.extend(self.validate_srs_item(item))
            elif data_type == "assessments":
                all_issues.extend(self.validate_assessment(item))
            elif data_type == "learner_profiles":
                all_issues.extend(self.validate_learner_profile(item))

        # Group issues by severity
        issues_by_severity = {
            "critical": len([i for i in all_issues if i.severity == ValidationSeverity.CRITICAL]),
            "high": len([i for i in all_issues if i.severity == ValidationSeverity.HIGH]),
            "medium": len([i for i in all_issues if i.severity == ValidationSeverity.MEDIUM]),
            "low": len([i for i in all_issues if i.severity == ValidationSeverity.LOW]),
            "info": len([i for i in all_issues if i.severity == ValidationSeverity.INFO])
        }

        return {
            "total_items": len(data),
            "total_issues": len(all_issues),
            "items_with_issues": len(set(i.location for i in all_issues)),
            "issues_by_severity": issues_by_severity,
            "validation_passed": issues_by_severity["critical"] == 0 and issues_by_severity["high"] == 0,
            "sample_issues": all_issues[:10],
            "all_issues": all_issues
        }

    def generate_validation_report(self, results: Dict[str, Any]) -> str:
        """Generate human-readable validation report"""
        lines = []
        lines.append("=" * 80)
        lines.append("DATA VALIDATION REPORT")
        lines.append(f"Generated: {datetime.now().isoformat()}")
        lines.append("=" * 80)
        lines.append("")

        lines.append(f"Total Items Validated: {results['total_items']}")
        lines.append(f"Total Issues Found: {results['total_issues']}")
        lines.append(f"Items with Issues: {results['items_with_issues']}")
        lines.append("")

        lines.append("Issues by Severity:")
        lines.append("-" * 40)
        for severity, count in results['issues_by_severity'].items():
            if count > 0:
                status = "FAIL" if severity in ["critical", "high"] else "WARNING"
                lines.append(f"  {severity.upper():12} {count:6} {status}")
        lines.append("")

        if results.get("sample_issues"):
            lines.append("Sample Issues:")
            lines.append("-" * 40)
            for issue in results['sample_issues']:
                lines.append(f"\n[{issue.severity.value.upper()}] {issue.code}")
                lines.append(f"  Location: {issue.location}")
                lines.append(f"  Message: {issue.message}")
                lines.append(f"  Recommendation: {issue.recommendation}")
        lines.append("")

        lines.append("Validation Result:")
        lines.append("-" * 40)
        if results['validation_passed']:
            lines.append("✓ PASSED - Data is ready for production use")
        else:
            lines.append("✗ FAILED - Critical issues must be resolved")

        lines.append("")
        lines.append("=" * 80)

        return "\n".join(lines)


# CLI interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Validate educational data")
    parser.add_argument("--file", required=True, help="Path to JSON file containing data")
    parser.add_argument("--type", choices=["lessons", "srs_items", "assessments", "learner_profiles"], required=True, help="Type of data to validate")
    parser.add_argument("--output", help="Path to save validation report")

    args = parser.parse_args()

    # Load data
    with open(args.file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Validate
    validator = DataValidator()
    results = validator.run_comprehensive_validation(data, args.type)

    # Generate report
    report = validator.generate_validation_report(results)

    print(report)

    # Save report if requested
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\nReport saved to: {args.output}")

    # Exit with appropriate code
    sys.exit(0 if results['validation_passed'] else 1)
