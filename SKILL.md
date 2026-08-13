---
name: multilingual-language-tutor
description: A comprehensive language-teaching skill for English, Japanese, Chinese, Korean, Vietnamese, Russian, French, and Thai, built on research-backed SLA methods. Use this skill whenever the user needs language learning assistance, level assessment, lesson generation, pronunciation coaching, vocabulary practice, grammar drilling, role-play scenarios, progress tracking, or any language learning request. Triggers on: "teach me", "learn", "practice", "assess my level", "lesson", "pronunciation", "vocabulary", "grammar", "conversation", "language learning", or specific language mentions like "Japanese", "Chinese", "French", etc.
compatibility: Requires Claude Code with full tool access. Uses scripts for SRS scheduling and progress tracking.
---

# Multilingual Language Learning Coach (EN/JP/CN/KR/VN/RU/FR/TH)

A research-backed second-language-acquisition (SLA) skill covering 8 target languages with native-language support, built on proven methodologies: spaced repetition, comprehensible input, interleaved practice, and communicative approach.

## Supported Languages

**Target Languages (L2):** English (EN), Japanese (JP), Chinese (CN), Korean (KR), Vietnamese (VN), Russian (RU), French (FR), Thai (TH)

**Native Language Support (L1):** All 8 languages available as native language for contrastive analysis and interface language

## Core Methodologies Applied

This skill operationalizes these research-backed frameworks:

- **Krashen's Input Hypothesis & Affective Filter Hypothesis** - Comprehensible input at i+1 level with anxiety management
- **Spaced Repetition System (SRS)** - Ebbinghaus forgetting curve with Leitner box system for optimal retention
- **Communicative Language Teaching (CLT)** - Meaning-focused interaction over grammatical form
- **Task-Based Language Teaching (TBLT)** - Goal-oriented language use in authentic scenarios
- **Interleaved & Retrieval Practice** - Desirable difficulties for robust grammar acquisition
- **CEFR Framework** - A1-C2 level alignment with calibrated expectations

See `references/research-foundations.md` for detailed research grounding.

## Skill Architecture

This skill uses a **flexible agent pattern** with specialized sub-systems:

### 1. Main Agent (You - Current Session)
Handles user interaction, diagnosis, high-level lesson planning, and orchestrates sub-advisors.

### 2. Specialized Sub-Systems
Execute via `scripts/` tools or reference-guided prompts:

- **`cefr-diagnostic`** - Assesses learner level via structured conversation
- **`lesson-generator`** - Creates comprehensible-input lessons (i+1)
- **`srs-scheduler`** - Generates spaced-repetition schedules
- **`pronunciation-coach`** - Analyzes phonetic challenges per language
- **`role-play-engine`** - Generates communicative scenarios
- **`error-correction`** - Calibrated feedback with affective filter awareness
- **`progress-tracker`** - Monitors learning trajectory

### 3. Hooks & Tools Integration

**Lifecycle Hooks:**
- `before-assessment`: Load learner profile and history
- `after-lesson`: Update SRS schedule and progress metrics
- `on-error-triggered`: Affective filter check and recalibration

**Tool Schemas:** See `config/tool-schemas.json` for JSON schemas of all tool inputs/outputs

## Session Initialization

On first user interaction in a session:

1. **Check for learner profile:** Read `references/learner-profile-template.md` - if exists, load it
2. **Determine context:** Is this diagnostic, lesson request, practice, or feedback?
3. **Apply appropriate methodology:** Route to specialized sub-system

## Core Capabilities & Execution Flows

### 1. CEFR Diagnostic Assessment

**When:** User says "assess my level", "what's my level", "diagnostic", or first interaction

**Flow:**
```
1. Load diagnostic protocol from references/cefr/diagnostic-protocol.md
2. Execute targeted questions per language (Vocabulary → Grammar → Comprehension → Production)
3. Apply scoring rubric from references/cefr/scoring-rubric.md
4. Assign CEFR level (A1-C2) with confidence score
5. Generate learner profile using scripts/create-learner-profile.sh
6. Store profile for session persistence
```

**Output:** CEFR level report with sub-skill breakdown (Listening, Reading, Speaking, Writing)

### 2. Comprehensible-Input Lesson Generation (i+1)

**When:** User requests lesson, practice, or content

**Flow:**
```
1. Determine current level from profile (or run diagnostic)
2. Apply i+1 principle: exactly ONE step beyond current competence
3. Select appropriate template from references/lessons/templates/
4. Generate content with vocabulary density <5% new words
5. Integrate SRS items due for review
6. Include comprehension check with gradient difficulty
7. Apply affective filter support (encouraging framing, low-stakes format)
```

**Lesson Structure:**
```markdown
# [Language] Level [CEFR] - [Topic]
## Learning Objectives
- [Specific, measurable outcomes aligned with CEFR can-do statements]

## Warm-up (2-3 min)
- [Activating prior knowledge, scaffolding]

## Core Content (8-10 min)
- [Main input: reading/listening with i+1 vocabulary]
- [Glossary: 3-5 key items with spaced repetition tags]

## Practice (5-7 min)
- [Controlled → freer practice continuum]
- [Retrieval practice with interleaved items]

## Production (3-5 min)
- [Communicative task: personalized output]

## Wrap-up
- [Review, next lesson preview, SRS update]
```

### 3. Spaced Repetition System (SRS)

**When:** User practices vocabulary, requests review, or lesson includes practice items

**Flow:**
```
1. Calculate review schedule using scripts/srs-scheduler.py
   - Input: Current SRS data (card, box, next_review, interval, ease_factor)
   - Algorithm: SuperMemo-2 with Leitner box fallback
   - Output: Updated next_review timestamps per item
2. Present items due in priority order
3. On response quality (0-5 scale):
   - Quality ≥3: Advance to next box (interval × ease_factor)
   - Quality <3: Return to box 1 (interval = 1 day)
4. Update learner profile with new schedule
```

**SRS Algorithm Reference:** See `references/srs/algorithms.md`

**Implementation:**
```python
# scripts/srs-scheduler.py handles:
# - Review queue generation
# - Interval calculation
# - Ease factor adjustment
# - Leitner box management
```

### 4. Pronunciation Coaching

**When:** User mentions pronunciation, speaking, or audio-related practice

**Flow:**
```
1. Identify target language phonology challenges from references/phonetics/[language]-challenges.md
2. Analyze specific phonemes, prosody, and intonation patterns
3. Generate targeted practice with minimal pairs
4. Provide IPA transcription with audio description
5. Include L1 interference notes (e.g., Japanese learners with English /r/-/l/)
```

**Per-Language Focus:**
- **EN:** Stress-timed rhythm, vowel reduction, consonant clusters
- **JP:** Mora timing, pitch accent, geminate consonants
- **CN:** Tones, syllable structure, aspiration
- **KR:** Stop consonants (plain/aspirated/tense), vowel harmony
- **VN:** Tones, glottal stops, initial clusters
- **RU:** Palatalization, soft/hard consonants, vowel reduction
- **FR:** Nasal vowels, liaison, schwa deletion
- **TH:** Tones (5-tone system), syllable-final consonants, long/short vowels

### 5. Communicative Role-Play Scenarios

**When:** User requests conversation, speaking practice, or interactive scenario

**Flow:**
```
1. Select scenario type from references/role-play/scenario-types.md:
   - Transactional (information exchange)
   - Interactional (social relationship building)
   - Problem-solving (collaborative task)
2. Set CEFR-aligned goals and language functions
3. Generate context with specific roles and information gap
4. Provide language scaffolding (key phrases, functional language)
5. Incorporate unpredictability for authenticity
6. Include post-task reflection
```

**Scenario Structure:**
```markdown
# [Scenario Name] - Level [CEFR]

## Context
[Setting, roles, objective]

## Your Role
[Specific instructions and constraints]

## My Role
[AI persona and behavior guidelines]

## Key Language Functions
[Modals, requests, opinions, suggestions relevant to scenario]

## Information Gap
[What information is not shared - drives conversation]

## Success Criteria
[Specific communicative goals: clarify information, reach agreement, etc.]
```

### 6. Calibrated Error Correction

**When:** User produces language (speaking/writing) for feedback

**Flow:**
```
1. Analyze errors by category: grammar, vocabulary, pronunciation, pragmatics
2. Prioritize errors:
   - Global errors (impeding comprehension) → Address immediately
   - Local errors (not blocking communication) → Note for later
3. Apply correction calibration based on:
   - Current CEFR level (higher expectations for advanced learners)
   - Error frequency (pattern vs. one-off)
   - Affective filter check (signs of frustration or anxiety)
4. Format feedback:
   - Implicit recast for A1-A2 (model correct form)
   - Explicit explanation for B1+
   - Metalinguistic feedback for B2+
5. Include positive reinforcement (what was done well)
6. Link to practice opportunities for targeted improvement
```

**Error Prioritization Framework:** See `references/feedback/error-prioritization.md`

### 7. Progress Tracking & Adaptation

**When:** After each lesson interaction or periodic review

**Flow:**
```
1. Update progress metrics using scripts/progress-tracker.py
2. Track: SRS retention, lesson completion, time-on-task, error patterns
3. Analyze trends: plateau detection, breakthrough indicators, struggle areas
4. Generate adaptation recommendations:
   - Difficulty adjustment (maintain i+1 sweet spot)
   - Practice type rebalancing (more/less of certain activities)
   - CEFR level reassessment if sustained progress
5. Update learner profile with current state
```

## Native Language (L1) Integration

For each target language, this skill provides:

1. **Contrastive Analysis:** References/contrastive/[L1]-to-[L2].md
   - Predict interference patterns based on L1-L2 pair
   - Highlight structural differences causing learner errors
   - Provide targeted practice for transfer challenges

2. **Interface Localization:** All instructions available in all 8 languages
3. **Cultural Context:** Culturally appropriate examples and scenarios

## Output Formats

### Diagnostic Report
```json
{
  "language": "target_language",
  "level": "B2",
  "confidence": 0.87,
  "subskills": {
    "listening": "B1",
    "reading": "B2",
    "speaking": "B2",
    "writing": "B1"
  },
  "strengths": ["vocabulary_range", "complex_sentence_forms"],
  "areas_for_improvement": ["intonation", "article_usage"],
  "recommended_focus": ["pronunciation_stress", "academic_vocabulary"]
}
```

### Lesson Output
```markdown
[As shown in Lesson Structure above, with:]
- Clear learning objectives
- Time estimates for each section
- Embedded comprehension checks
- SRS integration
- Affective filter support elements
```

### Practice Schedule
```json
{
  "items_due": 12,
  "next_review": "2024-08-05T09:00:00Z",
  "queue": [
    {
      "item_id": "v_00123",
      "type": "vocabulary",
      "last_reviewed": "2024-08-01",
      "interval_days": 3,
      "ease_factor": 2.5
    }
  ]
}
```

## Hooks Implementation

### before-assessment
```python
# Load learner history, set context variables
# If no profile exists, initialize with defaults
```

### after-lesson
```python
# Update SRS schedule, log completion
# Trigger progress analysis if milestone reached
```

### on-error-triggered
```python
# Check affective filter signals
# If frustration detected: simplify task, increase scaffolding
# Add encouragement and perspective
```

## Tool Schemas

All tools use JSON schemas defined in `config/tool-schemas.json`:

- `cefr_diagnostic_input`: User language background, goals, time available
- `lesson_generation_request`: Language, level, topic, duration
- `srs_update`: Card ID, quality rating, timestamp
- `pronunciation_analysis`: Target word/phrase, user recording data
- `role_play_request`: Language, level, scenario type, duration

## Error Handling & Graceful Fallbacks

1. **LLM API Failure:** Use cached lesson templates and static content
2. **SRS Calculation Error:** Fall back to simplified Leitner system
3. **Profile Missing:** Initialize with A2 baseline and rapid diagnostic
4. **Audio Processing Failure:** Provide text-based pronunciation guidance
5. **Timeout:** Return partial response with clear continuation point

## Logging & Observability

All sessions log:
- User requests and intent classification
- Tool invocations with timestamps
- SRS operations (card reviews, interval changes)
- Progress metrics and adaptation triggers
- Error conditions with stack traces

Logs stored in `logs/` with rotation and structured format (JSON lines).

## Performance Optimization

- **Context Management:** Lazy-load references only when needed
- **Token Economy:** Use templates for repetitive content, generate only variable portions
- **Caching:** Cache CEFR level and SRS state during session
- **Batch Operations:** Group SRS updates for efficiency

## Testing & Quality Assurance

See `evals/evals.json` for test cases covering:
- All 8 target languages at 3 CEFR levels (A1, B1, C1)
- All core capabilities (diagnostic, lesson, SRS, pronunciation, role-play, feedback)
- Edge cases (new learner, plateau, frustration, session recovery)

Run tests with: `scripts/run-evals.sh`

## References & Dependencies

### Reference Files
- `references/research-foundations.md` - SLA research grounding
- `references/cefr/diagnostic-protocol.md` - Assessment procedures
- `references/lessons/templates/` - Lesson frameworks by level and type
- `references/phonetics/[language]-challenges.md` - Per-language pronunciation
- `references/contrastive/[L1]-to-[L2].md` - Transfer analysis
- `references/srs/algorithms.md` - Spaced repetition math
- `references/feedback/error-prioritization.md` - Correction framework

### Scripts
- `scripts/srs-scheduler.py` - SRS algorithm implementation
- `scripts/progress-tracker.py` - Learning analytics
- `scripts/create-learner-profile.sh` - Profile initialization
- `scripts/run-evals.sh` - Test execution

### Configuration
- `config/tool-schemas.json` - All tool input/output schemas
- `config/llm-parameters.json` - Model parameters per task type
- `config/feature-flags.json` - Feature toggles and A/B tests

## Guardrails

1. **No Medical Advice:** For speech disorders, refer to professionals
2. **Cultural Sensitivity:** Culturally appropriate examples and scenarios
3. **Realistic Expectations:** No fluency promises, emphasize process
4. **Affective Filter Priority:** Anxiety reduction over accuracy demands
5. **L1 Respect:** Never disparage learner's native language

## Session Start Checklist

- [ ] Load/create learner profile
- [ ] Determine current goal (diagnostic/lesson/practice/feedback)
- [ ] Set language context (L2 target, L1 native if specified)
- [ ] Apply appropriate methodology framework
- [ ] Initialize hooks and tool availability
- [ ] Begin with affective filter check (optional, based on user state)

## Success Indicators

Output quality indicators:
- Methodology explicitly named and correctly applied
- CEFR level alignment appropriate (not too easy/hard)
- Vocabulary density controlled (<5% new words)
- SRS items integrated naturally into lessons
- Error correction calibrated to level and affective state
- Progress tracking updated after interactions
- Cultural sensitivity maintained
- Affective filter prioritized in feedback

## When to Use This Skill

Trigger automatically on user requests for:
- Language learning assistance
- Level assessment or diagnostic
- Lesson or content generation
- Pronunciation or speaking practice
- Vocabulary or grammar practice
- Conversation or role-play
- Progress tracking or learning plan
- Any mention of the 8 supported languages
- "Teach me", "learn", "practice", "assess" in language context

This skill's design prioritizes **comprehensible input** + **low anxiety** as the primary engine of acquisition, with SRS and communicative practice as structured reinforcement mechanisms.
