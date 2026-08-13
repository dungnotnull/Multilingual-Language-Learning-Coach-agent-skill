# PROJECT-detail.md — Multilingual Language Learning Coach (EN/JP/CN/KR/VN/RU/FR/TH)

## 1. Problem Statement

A language-teaching skill covering English, Japanese, Chinese, Korean, Vietnamese, Russian, French, and Thai, built on research-backed second-language-acquisition (SLA) methods: spaced repetition, comprehensible input, interleaved practice, and communicative approach, tailored per learner level and native language.

## 2. Target Users

Describe the primary user personas for this skill (fill in based on real usage once built): e.g., students, professionals, hobbyists, or practitioners in the relevant domain.

## 3. Functional Specification

### 3.1 Core Capabilities

- Assess learner level (CEFR-aligned) via diagnostic conversation
- Design comprehensible-input lessons (i+1 principle)
- Generate spaced-repetition vocabulary/grammar schedules
- Provide pronunciation coaching notes per language's phonetic challenges
- Create communicative-approach role-play scenarios
- Apply interleaved and retrieval practice for grammar drilling
- Give error-correction feedback calibrated to avoid discouragement (affective filter awareness)
- Track progress and adapt difficulty (comprehensible-input scaffolding)

### 3.2 Key Methodologies & Frameworks Applied

- **Krashen's Input Hypothesis & Affective Filter Hypothesis**
- **Spaced Repetition System (SRS) per Ebbinghaus forgetting curve / Leitner system**
- **Communicative Language Teaching (CLT)**
- **Task-Based Language Teaching (TBLT)**
- **Interleaved and retrieval practice (desirable difficulties)**
- **CEFR proficiency framework for level calibration**

Each framework above should be operationalized as a concrete step, checklist, or template inside the skill's SKILL.md and reference files once this scaffold is turned into a runnable skill (see `DEVELOPMENT-TASK-BY-PHASES.md`).

### 3.3 Expected Input

Typical user requests this skill should handle (fill in with real example prompts during development and testing).

### 3.4 Expected Output Format

Define the structured output format(s) this skill should produce (e.g., structured report, checklist, scored recommendation, memo). Align with the methodologies above so outputs are consistent and auditable.

## 4. Out of Scope / Guardrails

General guardrails apply — remain factual, avoid unsupported certainty, and encourage professional consultation where the topic genuinely warrants it.

## 5. Knowledge Base Dependency

This skill's reasoning quality depends on the research foundations catalogued in `SECOND-BRAIN-KNOWLEDGE-PAPER.md`. When building the actual skill (SKILL.md + references/), extract the operational principles from each paper into concrete reference files rather than leaving them as a flat reading list.

## 6. Success Criteria

- Output correctly applies the named methodologies rather than generic reasoning.
- Output is well-structured and consistent across repeated runs on similar inputs.
- Domain-appropriate guardrails/disclaimers are respected in every response.
- Test prompts (see `DEVELOPMENT-TASK-BY-PHASES.md`, Phase 5) produce outputs a subject-matter-competent reviewer would rate as sound.
