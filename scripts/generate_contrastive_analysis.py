#!/usr/bin/env python3
"""
Contrastive Analysis Generator
Generates L1→L2 contrastive analysis files based on templates and language features.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from itertools import permutations


# Language feature profiles
LANGUAGE_FEATURES = {
    "EN": {
        "name": "English",
        "family": "Indo-European",
        "script": "Latin",
        "word_order": "SVO",
        "articles": True,
        "genders": False,
        "tones": False,
        "consonant_clusters": True,
        "vowel_count": 12,
        "aspect_system": False,
        "honorifics": False,
        "classifiers": False,
        "pro_drop": False,
        "stress_accent": True
    },
    "JP": {
        "name": "Japanese",
        "family": "Japonic",
        "script": "Mixed (Hiragana, Katakana, Kanji)",
        "word_order": "SOV",
        "articles": False,
        "genders": False,
        "tones": False,
        "consonant_clusters": False,
        "vowel_count": 5,
        "aspect_system": True,
        "honorifics": True,
        "classifiers": False,
        "pro_drop": True,
        "stress_accent": False
    },
    "CN": {
        "name": "Chinese (Mandarin)",
        "family": "Sino-Tibetan",
        "script": "Logographic (Hanzi)",
        "word_order": "Topic-Comment",
        "articles": False,
        "genders": False,
        "tones": True,
        "tone_count": 4,
        "consonant_clusters": False,
        "vowel_count": 7,
        "aspect_system": True,
        "honorifics": False,
        "classifiers": True,
        "pro_drop": True,
        "stress_accent": False
    },
    "KR": {
        "name": "Korean",
        "family": "Koreanic",
        "script": "Hangul",
        "word_order": "SOV",
        "articles": False,
        "genders": False,
        "tones": False,
        "consonant_clusters": False,
        "vowel_count": 8,
        "aspect_system": True,
        "honorifics": True,
        "classifiers": True,
        "pro_drop": True,
        "stress_accent": False
    },
    "VN": {
        "name": "Vietnamese",
        "family": "Austroasiatic",
        "script": "Latin",
        "articles": False,
        "genders": False,
        "tones": True,
        "tone_count": 6,
        "consonant_clusters": False,
        "vowel_count": 12,
        "aspect_system": True,
        "honorifics": True,
        "classifiers": True,
        "pro_drop": True,
        "stress_accent": False
    },
    "RU": {
        "name": "Russian",
        "family": "Indo-European",
        "script": "Cyrillic",
        "word_order": "Flexible (default SVO)",
        "articles": False,
        "genders": True,
        "tones": False,
        "consonant_clusters": True,
        "vowel_count": 5,
        "aspect_system": True,
        "honorifics": False,
        "classifiers": False,
        "pro_drop": True,
        "stress_accent": True
    },
    "FR": {
        "name": "French",
        "family": "Indo-European",
        "script": "Latin",
        "word_order": "SVO",
        "articles": True,
        "genders": True,
        "tones": False,
        "consonant_clusters": True,
        "vowel_count": 12,
        "aspect_system": False,
        "honorifics": False,
        "classifiers": False,
        "pro_drop": False,
        "stress_accent": False
    },
    "TH": {
        "name": "Thai",
        "family": "Kra-Dai",
        "script": "Thai",
        "word_order": "SVO",
        "articles": False,
        "genders": False,
        "tones": True,
        "tone_count": 5,
        "consonant_clusters": False,
        "vowel_count": 9,
        "aspect_system": True,
        "honorifics": True,
        "classifiers": True,
        "pro_drop": True,
        "stress_accent": False
    }
}


def calculate_difficulty_level(source: str, target: str) -> str:
    """Calculate difficulty based on feature distance."""
    source_feat = LANGUAGE_FEATURES[source]
    target_feat = LANGUAGE_FEATURES[target]

    distance = 0

    # Script difference
    if source_feat["script"] != target_feat["script"]:
        distance += 3

    # Word order difference
    if source_feat["word_order"] != target_feat["word_order"]:
        distance += 1

    # Article difference
    if source_feat["articles"] != target_feat["articles"]:
        distance += 1

    # Tone difference
    if source_feat["tones"] != target_feat["tones"]:
        distance += 3
    elif source_feat.get("tone_count", 0) != target_feat.get("tone_count", 0):
        distance += 1

    # Consonant cluster difference
    if source_feat["consonant_clusters"] != target_feat["consonant_clusters"]:
        distance += 2

    # Vowel count difference
    vowel_diff = abs(source_feat["vowel_count"] - target_feat["vowel_count"])
    if vowel_diff > 5:
        distance += 2
    elif vowel_diff > 2:
        distance += 1

    # Pro-drop difference
    if source_feat["pro_drop"] != target_feat["pro_drop"]:
        distance += 1

    # Honorifics difference
    if source_feat["honorifics"] != target_feat["honorifics"]:
        distance += 1

    # Classifiers difference
    if source_feat["classifiers"] != target_feat["classifiers"]:
        distance += 1

    if distance >= 8:
        return "very_high"
    elif distance >= 6:
        return "high"
    elif distance >= 4:
        return "moderate"
    else:
        return "low"


def generate_challenges(source: str, target: str) -> List[str]:
    """Generate list of learning challenges based on feature differences."""
    source_feat = LANGUAGE_FEATURES[source]
    target_feat = LANGUAGE_FEATURES[target]

    challenges = []

    # Script challenges
    if source_feat["script"] != target_feat["script"]:
        if target_feat["script"] == "Logographic (Hanzi)":
            challenges.append("Completely different writing system (logographic characters)")
        elif target_feat["script"] == "Mixed (Hiragana, Katakana, Kanji)":
            challenges.append("Multiple writing systems (Hiragana, Katakana, Kanji)")
        elif target_feat["script"] == "Cyrillic":
            challenges.append("Different alphabet (Cyrillic)")
        elif target_feat["script"] == "Thai":
            challenges.append("Different script (Thai alphabet)")

    # Word order challenges
    if source_feat["word_order"] != target_feat["word_order"]:
        if target_feat["word_order"] == "SOV":
            challenges.append("SOV word order vs English SVO")
        elif target_feat["word_order"] == "Topic-Comment":
            challenges.append("Topic-comment structure vs subject-verb-object")

    # Article challenges
    if source_feat["articles"] and not target_feat["articles"]:
        challenges.append(f"{source} speakers find articles (a/an/the) difficult")
    elif not source_feat["articles"] and target_feat["articles"]:
        challenges.append(f"{target} requires articles (unlike {source})")

    # Tone challenges
    if not source_feat["tones"] and target_feat["tones"]:
        challenges.append(f"{target} is tonal ({target_feat.get('tone_count', 0} tones)")

    # Consonant cluster challenges
    if source_feat["consonant_clusters"] and not target_feat["consonant_clusters"]:
        challenges.append(f"{target} lacks consonant clusters common in {source}")
    elif not source_feat["consonant_clusters"] and target_feat["consonant_clusters"]:
        challenges.append(f"{source} speakers struggle with {target} consonant clusters")

    # Pro-drop challenges
    if not source_feat["pro_drop"] and target_feat["pro_drop"]:
        challenges.append(f"{target} frequently drops subjects (unlike {source})")
    elif source_feat["pro_drop"] and not target_feat["pro_drop"]:
        challenges.append(f"{target} requires subject pronouns")

    # Honorifics challenges
    if not source_feat["honorifics"] and target_feat["honorifics"]:
        challenges.append(f"Complex honorifics system in {target}")

    # Classifiers challenges
    if not source_feat["classifiers"] and target_feat["classifiers"]:
        challenges.append(f"{target} requires measure words/classifiers")

    return challenges


def generate_contrastive_analysis(source: str, target: str) -> Dict[str, Any]:
    """Generate contrastive analysis for L1→L2 pair."""
    difficulty = calculate_difficulty_level(source, target)
    challenges = generate_challenges(source, target)

    # Generate estimated hours based on difficulty
    hours_map = {
        "very_high": "2500",
        "high": "2200",
        "moderate": "1800",
        "low": "1500"
    }

    analysis = {
        "language_pair": {
            "source": source,
            "target": target,
            "source_name": LANGUAGE_FEATURES[source]["name"],
            "target_name": LANGUAGE_FEATURES[target]["name"]
        },
        "analysis_summary": {
            "difficulty_level": difficulty,
            "estimated_hours_to_b2": hours_map[difficulty],
            "key_challenges": challenges[:8],  # Top 8 challenges
            "advantages": [
                "Both languages can express similar concepts",
                "Learning resources available",
                "Technology supports language learning"
            ]
        },
        "generated": True,
        "template_based": True
    }

    # Add detailed sections if key differences exist
    if source_feat["articles"] != target_feat["articles"]:
        analysis["articles"] = {
            "interference": "negative",
            "teaching_priority": "high",
            "notes": f"{'No' if not target_feat['articles'] else 'Has'} articles in {target}"
        }

    return analysis


def save_analysis(source: str, target: str, output_dir: Path):
    """Generate and save contrastive analysis."""
    analysis = generate_contrastive_analysis(source, target)

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save to file
    filename = f"{source}_{target}.json"
    filepath = output_dir / filename

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False)

    print(f"Generated: {filename}")


def generate_all_missing_pairs(output_dir: Path):
    """Generate all missing contrastive analysis files."""
    # Get existing files
    existing_files = set()
    if output_dir.exists():
        for file in output_dir.glob("*.json"):
            # Extract language pair from filename
            parts = file.stem.split('_')
            if len(parts) == 2:
                existing_files.add(tuple(parts))

    # Get all language codes
    languages = list(LANGUAGE_FEATURES.keys())

    # Generate all L1→L2 combinations (excluding native→native)
    for source, target in permutations(languages, 2):
        pair = (source, target)

        # Skip if already exists
        if pair in existing_files:
            print(f"Skipping existing: {source}_{target}")
            continue

        # Generate
        print(f"Generating: {source}→{target}")
        save_analysis(source, target, output_dir)

    print(f"\nGenerated contrastive analyses to {output_dir}")


if __name__ == "__main__":
    import sys
    sys.path.append(Path(__file__).parent.parent)

    output_dir = Path(__file__).parent.parent / "contrastive_analysis"

    # Generate all missing pairs
    generate_all_missing_pairs(output_dir)
