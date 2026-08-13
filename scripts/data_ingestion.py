#!/usr/bin/env python3
"""
Data Ingestion Script for Multilingual Language Tutor
Imports lesson content, assessments, and reference materials from external sources.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json
import csv
import asyncio
from pathlib import Path


@dataclass
class IngestionSource:
    """Represents a data ingestion source"""
    source_type: str
    location: str
    format: str
    last_import: Optional[datetime] = None
    record_count: int = 0


class DataIngester:
    """
    Handles ingestion of educational content from various sources.
    Supports: CSV, JSON, YAML, and direct database connections.
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.sources: Dict[str, IngestionSource] = {}
        self.import_stats: Dict[str, Any] = {
            "total_imported": 0,
            "total_failed": 0,
            "by_type": {},
            "last_import": None
        }

    def register_source(
        self,
        source_id: str,
        source_type: str,
        location: str,
        format: str = "json"
    ) -> None:
        """Register a data source for ingestion"""
        self.sources[source_id] = IngestionSource(
            source_type=source_type,
            location=location,
            format=format
        )

    async def ingest_lessons(
        self,
        source_id: str,
        language: str,
        level_range: Optional[tuple[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Ingest lesson content from registered source.

        Args:
            source_id: ID of registered source
            language: Target language filter
            level_range: Optional (min_level, max_level) tuple

        Returns:
            Import statistics and results
        """
        if source_id not in self.sources:
            return {"success": False, "error": "Source not registered"}

        source = self.sources[source_id]

        try:
            if source.format == "json":
                lessons = await self._ingest_json_lessons(source, language, level_range)
            elif source.format == "csv":
                lessons = await self._ingest_csv_lessons(source, language, level_range)
            elif source.format == "yaml":
                lessons = await self._ingest_yaml_lessons(source, language, level_range)
            else:
                return {"success": False, "error": f"Unsupported format: {source.format}"}

            self.import_stats["total_imported"] += len(lessons)
            self.import_stats["last_import"] = datetime.now().isoformat()
            self.import_stats["by_type"]["lessons"] = len(lessons)

            source.last_import = datetime.now()
            source.record_count = len(lessons)

            return {
                "success": True,
                "imported": len(lessons),
                "lessons": lessons[:10],  # Return sample
                "total_in_source": len(lessons)
            }

        except Exception as e:
            self.import_stats["total_failed"] += 1
            return {
                "success": False,
                "error": str(e),
                "source": source_id
            }

    async def _ingest_json_lessons(
        self,
        source: IngestionSource,
        language: str,
        level_range: Optional[tuple[str, str]]
    ) -> List[Dict]:
        """Ingest lessons from JSON format"""
        import json

        with open(source.location, 'r', encoding='utf-8') as f:
            data = json.load(f)

        lessons = []
        level_order = ["A1", "A2", "B1", "B2", "C1", "C2"]

        for item in data.get("lessons", []):
            # Filter by language
            if item.get("language") != language:
                continue

            # Filter by level range
            if level_range:
                item_level = item.get("cefr_level", "B1")
                min_level, max_level = level_range
                try:
                    min_idx = level_order.index(min_level)
                    max_idx = level_order.index(max_level)
                    item_idx = level_order.index(item_level)
                    if not (min_idx <= item_idx <= max_idx):
                        continue
                except ValueError:
                    continue

            # Validate required fields
            if not all(k in item for k in ["title", "content", "objectives"]):
                continue

            lessons.append({
                "language": item.get("language"),
                "cefr_level": item.get("cefr_level", "B1"),
                "lesson_type": item.get("lesson_type", "integrated"),
                "topic": item.get("topic", "general"),
                "title": item["title"],
                "description": item.get("description", ""),
                "objectives": item["objectives"],
                "duration_minutes": item.get("duration_minutes", 20),
                "content": item["content"],
                "structure": item.get("structure", {}),
                "resources": item.get("resources", [])
            })

        return lessons

    async def _ingest_csv_lessons(
        self,
        source: IngestionSource,
        language: str,
        level_range: Optional[tuple[str, str]]
    ) -> List[Dict]:
        """Ingest lessons from CSV format"""
        lessons = []

        with open(source.location, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                # Filter by language
                if row.get("language") != language:
                    continue

                # Parse JSON fields
                try:
                    objectives = json.loads(row.get("objectives", "[]"))
                    content = json.loads(row.get("content", "{}"))
                except json.JSONDecodeError:
                    continue

                lessons.append({
                    "language": row.get("language"),
                    "cefr_level": row.get("cefr_level", "B1"),
                    "lesson_type": row.get("lesson_type", "integrated"),
                    "topic": row.get("topic", "general"),
                    "title": row.get("title", ""),
                    "description": row.get("description", ""),
                    "objectives": objectives,
                    "duration_minutes": int(row.get("duration_minutes", 20)),
                    "content": content,
                    "structure": {},
                    "resources": []
                })

        return lessons

    async def _ingest_yaml_lessons(
        self,
        source: IngestionSource,
        language: str,
        level_range: Optional[tuple[str, str]]
    ) -> List[Dict]:
        """Ingest lessons from YAML format"""
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML not installed. Install with: pip install pyyaml")

        lessons = []

        with open(source.location, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        for item in data.get("lessons", []):
            if item.get("language") != language:
                continue

            lessons.append({
                "language": item.get("language"),
                "cefr_level": item.get("cefr_level", "B1"),
                "lesson_type": item.get("lesson_type", "integrated"),
                "topic": item.get("topic", "general"),
                "title": item["title"],
                "description": item.get("description", ""),
                "objectives": item.get("objectives", []),
                "duration_minutes": item.get("duration_minutes", 20),
                "content": item.get("content", {}),
                "structure": item.get("structure", {}),
                "resources": item.get("resources", [])
            })

        return lessons

    async def ingest_assessments(
        self,
        source_id: str,
        assessment_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Ingest assessment definitions"""
        if source_id not in self.sources:
            return {"success": False, "error": "Source not registered"}

        source = self.sources[source_id]

        try:
            with open(source.location, 'r', encoding='utf-8') as f:
                data = json.load(f)

            assessments = []
            for item in data.get("assessments", []):
                # Filter by assessment type
                if assessment_type and item.get("assessment_type") != assessment_type:
                    continue

                # Validate required fields
                if not all(k in item for k in ["title", "sections", "questions", "scoring"]):
                    continue

                assessments.append({
                    "language": item.get("language", "EN"),
                    "assessment_type": item.get("assessment_type", "proficiency"),
                    "cefr_level": item.get("cefr_level"),
                    "skill_focus": item.get("skill_focus", "integrated"),
                    "title": item["title"],
                    "description": item.get("description", ""),
                    "instructions": item.get("instructions", ""),
                    "duration_minutes": item.get("duration_minutes", 30),
                    "sections": item["sections"],
                    "questions": item["questions"],
                    "scoring_rubric": item["scoring"],
                    "passing_criteria": item.get("passing_criteria", {})
                })

            self.import_stats["total_imported"] += len(assessments)
            self.import_stats["by_type"]["assessments"] = len(assessments)

            return {
                "success": True,
                "imported": len(assessments),
                "assessments": assessments
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_import_statistics(self) -> Dict[str, Any]:
        """Get current import statistics"""
        return {
            "sources_registered": len(self.sources),
            "statistics": self.import_stats,
            "sources": {
                source_id: {
                    "type": source.source_type,
                    "location": source.location,
                    "last_import": source.last_import.isoformat() if source.last_import else None,
                    "records": source.record_count
                }
                for source_id, source in self.sources.items()
            }
        }

    def validate_imported_data(self, data: List[Dict], data_type: str) -> Dict[str, Any]:
        """Validate imported data for quality and completeness"""
        validation_results = {
            "total": len(data),
            "valid": 0,
            "invalid": 0,
            "warnings": [],
            "errors": []
        }

        for i, item in enumerate(data):
            item_valid = True
            item_warnings = []

            if data_type == "lessons":
                # Required fields for lessons
                required_fields = ["language", "cefr_level", "title", "content"]
                for field in required_fields:
                    if field not in item or not item[field]:
                        validation_results["errors"].append(f"Item {i}: Missing required field '{field}'")
                        item_valid = False

                # Check content quality
                if item.get("title", "") == "":
                    item_warnings.append(f"Item {i}: Empty title")
                if len(item.get("description", "")) < 20:
                    item_warnings.append(f"Item {i}: Description too short")

                # Check content structure
                content = item.get("content", {})
                if not isinstance(content, dict) or not content:
                    item_warnings.append(f"Item {i}: Invalid content structure")

                if item_valid:
                    validation_results["valid"] += 1
                else:
                    validation_results["invalid"] += 1

                validation_results["warnings"].extend(item_warnings)

        return validation_results


# CLI interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Ingest educational content data")
    parser.add_argument("--source", required=True, help="Source ID to ingest from")
    parser.add_argument("--type", choices=["lessons", "assessments"], default="lessons", help="Type of data to ingest")
    parser.add_argument("--language", required=True, help="Target language code")
    parser.add_argument("--min-level", help="Minimum CEFR level")
    parser.add_argument("--max-level", help="Maximum CEFR level")

    args = parser.parse_args()

    ingester = DataIngester()
    ingester.register_source(
        source_id=args.source,
        source_type="file",
        location=f"data/{args.type}/{args.source}.{args.type}.json",
        format="json"
    )

    async def run_ingestion():
        if args.type == "lessons":
            result = await ingester.ingest_lessons(
                source_id=args.source,
                language=args.language,
                level_range=(args.min_level, args.max_level) if args.min_level and args.max_level else None
            )
        else:
            result = await ingester.ingest_assessments(
                source_id=args.source,
                assessment_type=None
            )

        print(json.dumps(result, indent=2))

    asyncio.run(run_ingestion())
