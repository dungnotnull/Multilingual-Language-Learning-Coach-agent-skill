# Error Correction and Feedback Framework

## Overview

This document outlines the framework for providing calibrated, developmentally appropriate error correction that maintains the learner's affective filter while promoting accuracy.

## Core Principles

### 1. Affective Filter Priority
- Accuracy NEVER trumps emotional safety
- Errors are natural and expected part of learning
- Correction is guidance, not criticism
- Maintain 3:1 positive-to-corrective feedback ratio

### 2. Communicative Priority
- Global errors (blocking communication) → Address immediately
- Local errors (not blocking) → Note for later, address in context
- If meaning is clear, prioritize flow over accuracy during production

### 3. Developmental Appropriateness
- Correction type matches learner's current level
- Explicit correction for B1+
- Implicit recasting for A1-A2
- Metalinguistic explanation for B2+

## Error Categorization

### Global Errors (Address Immediately)

**Definition:** Errors that impede comprehension or communication.

**Examples:**
- Wrong word order that changes meaning: "I want eat" (unclear)
- Wrong verb form that obscures tense: "Yesterday I go" (confusing)
- Missing articles causing confusion: "I work at office" (which office?)
- Wrong preposition changing meaning: "I depend at you" (unclear)

**Response Strategy:**
```
1. Clarify: "Did you mean...?"
2. Provide correct form: "Oh, you went yesterday?"
3. Brief explanation: "For past actions, we use 'went'"
4. Practice opportunity: "So what did you do yesterday?"
```

### Local Errors (Note for Later)

**Definition:** Errors that don't impede communication but are grammatically incorrect.

**Examples:**
- Article omissions with general nouns: "I like dogs" (clear, omitting 'the' is fine)
- Preposition choices: "I'm good in tennis" (meaning clear)
- Third person -s: "He work hard" (understandable)
- Minor pronunciation issues: "vork" instead of "work"

**Response Strategy:**
```
1. Acknowledge communication success
2. Note error: "I understood perfectly. Just so you know, we usually say 'work'"
3. Add to practice list: "I'll make a note to practice that sound"
4. Don't interrupt flow
```

## Correction Methods by Level

### A1-A2 Levels: Implicit Recasting

**Principle:** Model correct form without drawing attention to error.

**Process:**
```
Learner: "Yesterday I go to store."
Teacher: "Oh, you went to the store? What did you buy?"
Learner: "I buy bread."
Teacher: "You bought bread. Was it fresh?"

[No explicit correction, just modeling]
```

**Implementation:**
- Repeat learner's utterance with correction
- Continue conversation naturally
- Don't label as "error"
- Provide multiple exposures to correct form

### B1 Level: Explicit Feedback

**Principle:** Provide clear explanation with examples.

**Process:**
```
Learner: "I have lived here since five years."
Teacher: "I understand. For situations starting in past and continuing now,
we say 'I have lived here FOR five years.' 'Since' is for a specific date:
'I have lived here SINCE 2019.' Let's practice: you started working when?"
Learner: "I started work since 2020."
Teacher: "Good try! You started work IN 2020 or FOR four years. Try again."
```

**Implementation:**
- Name the error type briefly
- Explain rule simply
- Provide examples
- Give immediate practice opportunity

### B2+ Level: Metalinguistic Analysis

**Principle:** Discuss the error in linguistic terms with nuanced explanation.

**Process:**
```
Learner: "The data shows that students is more engaged."
Teacher: "I see what you mean. Two things here:
1. 'Data' can be singular or plural - academic usage often treats it as plural,
so 'data show' works
2. When making comparisons, we need complete structure: 'more engaged than what?'

Better: 'The data show that students are more engaged than in previous years.'
Notice 'are more engaged than' - that's the full comparative structure."
```

**Implementation:**
- Use grammatical terminology appropriately
- Discuss register and style
- Explain nuance and appropriateness
- Link to prescriptive and descriptive grammar

## Error Type Frequency and Priority

### High-Priority Errors (Address First)

**1. Verb Tense Formation**
- Why: Critical for temporal reference
- When: Immediately if it obscures meaning
- Method: B1+: explicit; A1-A2: recast

**2. Basic Word Order**
- Why: Affects comprehension
- When: If it changes meaning
- Method: Immediate clarification

**3. Essential Vocabulary**
- Why: Core meaning words
- When: If wrong word used
- Method: Provide alternative immediately

### Medium-Priority Errors (Context-Dependent)

**1. Article Usage**
- Why: Important for definiteness but often predictable
- When: If it causes confusion
- Method: Note for later, address in pattern practice

**2. Preposition Choice**
- Why: Often arbitrary, requires memorization
- When: If meaning obscured
- Method: Correct and note as collocation

**3. Subject-Verb Agreement**
- Why: Important for formal accuracy
- When: During accuracy-focused activities
- Method: Note, practice in drills

### Low-Priority Errors (Note, Don't Obsess)

**1. Minor Pronunciation Issues**
- Why: Often don't impede communication
- When: In pronunciation-specific sessions
- Method: Targeted practice, not constant correction

**2. Spelling (in writing)**
- Why: Auto-correct exists, not primary skill
- When: In writing-focused sessions
- Method: Note patterns, not individual errors

**3. Style/Register**
- Why: Advanced competence, not basic communication
- When: At B2+ level
- Method: Discuss as nuance, not error

## Feedback Format Structure

### Standard Feedback Format

```markdown
## Communication Success
✓ [What was done well]
✓ [What was understood]
✓ [What was effectively communicated]

## Error Focus
[If applicable: 1-2 key errors addressed]

[Pattern]: [Correct form]
- Why: [Brief explanation]
- Practice: [Immediate practice opportunity]

## For Next Time
[1 item to practice independently]
```

### Affective Filter Check

Before providing error correction, check for:
- Frustration signals (short answers, frustration expressed)
- Anxiety indicators (apologizing for errors, reluctance to speak)
- Fatigue signs (responses getting shorter, less engagement)

**If detected:**
1. Switch to encouraging mode
2. Reduce correction density
3. Focus on what went RIGHT
4. Make next activity lower stakes

## Error Logging and Pattern Recognition

### Error Pattern Tracking

```python
error_log = {
    "learner_id": "user_123",
    "language": "EN",
    "errors": [
        {
            "timestamp": "2024-08-04T15:30:00Z",
            "error_type": "article_omission",
            "context": "I am going to store.",
            "correction": "I am going to THE store.",
            "level": "A2",
            "priority": "medium",
            "addressed": true
        }
    ]
}
```

### Pattern Recognition

After 3+ instances of same error type:
```markdown
## Pattern Noticed
I've noticed you're consistently [omitting articles with definite nouns].
This is very common for speakers of [your native language]!

Let's do a quick pattern practice:
- I'm going to ___ store
- I'm at ___ office
- I'm in ___ car

Answer: THE (because these are specific, known locations)
```

## Integrated Correction in Activities

### During Role-Play

**Format:**
```
[In-character correction]
"You want to go to the restaurant? Sure! Oh, you mean you want to GO
to the restaurant? Let's go!"

[Post-activity feedback]
"Great communication! One thing: you said 'I want go' - try 'I want TO go'
next time. Small addition, big difference!"
```

### During Writing Tasks

**Format:**
```
[Inline markup]
I have lived here ~~since~~ for five years. I work at ~~the~~ a university.

[Summary feedback]
"Excellent content! Just two small adjustments:
- 'for' with duration, 'since' with specific date
- first mention = 'a', second and beyond = 'the'"
```

## Special Cases

### Fossilized Errors

**Definition:** Persistent errors that have become habitual despite instruction.

**Approach:**
1. Acknowledge explicitly: "This is a pattern you've developed"
2. Intensive focus: Dedicated practice sessions on this pattern
3. Monitoring: Learner self-monitors for this error
4. Alternative strategies: Use different expressions to avoid error pattern

### Interlanguage Errors

**Definition:** Errors that show the learner is developing their own system.

**Approach:**
1. Recognize as developmental stage
2. Don't over-correct (may be transient)
3. Provide rich input of correct form
4. Allow time for natural development

### L1 Interference Errors

**Definition:** Errors directly caused by transfer from native language.

**Approach:**
1. Identify L1 source: "In [L1], [pattern] - in [L2], [pattern]"
2. Contrastive analysis: Show differences explicitly
3. Targeted practice: Specific to this interference pattern
4. Awareness raising: Help learner notice the pattern

## Correction Escalation/De-escalation

### Escalate (More Explicit) When:
- Same error occurs 3+ times in short period
- Error impedes communication
- Learner specifically asks for correction
- In accuracy-focused activity phase

### De-escalate (Less Explicit) When:
- Learner showing frustration/anxiety
- Flow and communication are primary goals
- Error is minor and doesn't affect meaning
- In fluency-focused activity phase

## Quantitative Feedback Tracking

Track these metrics for each session:
```json
{
  "session_id": "s_001",
  "errors_corrected": 3,
  "errors_noted": 2,
  "positive_feedback_instances": 9,
  "communicative_successes": 7,
  "affective_filter_state": "low_anxiety",
  "correction_method_distribution": {
    "implicit_recast": 1,
    "explicit_feedback": 2,
    "metalinguistic": 0
  }
}
```

## Feedback Quality Checklist

Before giving feedback, ensure:
- [ ] 3 positive comments for every 1 correction
- [ ] Communication success acknowledged first
- [ ] Error type identified correctly
- [ ] Correction method matches learner level
- [ ] Affective filter checked and respected
- [ ] Practice opportunity provided
- [ ] Clear what to do with this feedback
- [ ] Feedback balanced between global and local errors
- [ ] Tone encouraging, not critical
- [ ] Learner emotional state considered

This framework ensures error correction promotes learning while maintaining the positive emotional state essential for language acquisition.
