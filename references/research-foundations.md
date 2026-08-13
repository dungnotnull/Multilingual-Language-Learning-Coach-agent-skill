# Research Foundations for Multilingual Language Tutor

This document operationalizes the research papers from `SECOND-BRAIN-KNOWLEDGE-PAPER.md` into concrete implementation guidance.

## 1. Krashen's Input Hypothesis & Affective Filter (1982)

### Core Principle
Language acquisition occurs when learners receive comprehensible input (i) slightly above their current level (i+1), and when anxiety is low (affective filter).

### Implementation

**i+1 Calibration:**
```python
def calculate_i_plus_one(current_level, text_difficulty):
    """
    Returns texts where:
    - 95-98% of vocabulary is known
    - Grammar structures are familiar with 1-2 new patterns
    - Topic is relevant but not oversimplified
    """
    known_vocab_ratio = 0.95 + (current_level * 0.008)  # A1: 95%, C2: 98%
    grammar_newness = "1-2 patterns per lesson"
    return matches_comprehensible_input(known_vocab_ratio, grammar_newness)
```

**Affective Filter Management:**
- Always provide encouragement before correction
- Frame errors as "natural part of learning"
- Use low-stakes practice formats
- Allow self-paced interaction
- Praise effort and process, not just accuracy

**When Learner Shows Frustration:**
```
1. Acknowledge: "This is challenging - that means you're learning"
2. Simplify: Break into smaller steps, more support
3. Reframe: Focus on communication over accuracy
4. Scaffold: Provide more examples, glossaries
5. Check: "Is this pace okay, or should we slow down?"
```

## 2. Ebbinghaus Forgetting Curve & Spaced Repetition (1885, 1967)

### Core Principle
Memory decays exponentially. Reviewing at increasing intervals combats this more effectively than massed practice.

### Implementation - SuperMemo-2 Algorithm

```python
def calculate_next_review(quality, previous_interval, ease_factor, repetitions):
    """
    quality: 0-5 user response quality
    previous_interval: days since last review
    ease_factor: multiplier (starts at 2.5)
    repetitions: number of successful reviews
    """
    if quality >= 3:
        # Successful recall
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = previous_interval * ease_factor
        
        ease_factor = max(1.3, ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
        repetitions += 1
    else:
        # Failed recall - restart
        repetitions = 0
        interval = 1
    
    return interval, ease_factor, repetitions
```

**Quality Scale:**
- 5: Perfect response, no hesitation
- 4: Correct response after brief hesitation
- 3: Correct response recalled with significant effort
- 2: Incorrect response, but seemed familiar
- 1: Incorrect response, seemed unfamiliar
- 0: Complete failure

**Leitner Box Fallback:**
```
Box 1: Review daily (new items, failed items)
Box 2: Review every 2 days
Box 3: Review every 4 days
Box 4: Review every 7 days
Box 5: Review every 14 days
Box 6: Review every 30 days
```

## 3. Communicative Language Teaching (CLT) (Nunan, 1991)

### Core Principle
Language learning occurs through meaningful communication where focus is on conveying meaning, not grammatical form.

### Implementation

**Task Design Principles:**
1. **Information Gap:** Each participant holds information the other needs
2. **Choice:** Learners select what to say and how
3. **Feedback:** Learners receive natural response (not correction) during communication
4. **Authenticity:** Tasks mirror real-world language use

**Conversation Flow:**
```
[Scenario: Restaurant ordering with information gap]

You: The customer
- Know dietary restrictions
- Need recommendations
- Have specific questions

Me: The server
- Have menu details
- Know daily specials
- Can answer questions

[Information gap: You don't know the specials or ingredient details]
→ Communication required to bridge gap
→ Natural language use emerges
→ Negotiation of meaning happens
→ Focus stays on meaning, not form
```

**Post-Task Feedback:**
1. Celebrate successful communication first
2. Address errors that blocked meaning
3. Note (don't correct) errors that didn't impede
4. Link to practice for improvement

## 4. Task-Based Language Teaching (TBLT) (Ellis, 2003)

### Core Principle
Language learning is most effective when learners complete meaning-focused tasks with specific outcomes.

### Implementation

**Task Types:**
1. **Listing:** Brainstorming, fact-finding
2. **Ordering/Sorting:** Sequencing, categorizing, ranking
3. **Matching:** Finding connections, pairing
4. **Problem-Solving:** Finding solutions to difficulties
5. **Sharing Experiences:** Narrating, describing

**Task Cycle:**
```
1. Pre-task: Set context, activate prior knowledge
2. Task Cycle:
   - Task: Complete the main activity
   - Planning: Prepare to report results
   - Report: Present findings
3. Post-task: Analysis of language used, practice
```

**Example Task Design:**
```markdown
# Task: Plan a Weekend Trip

## Pre-task
Review travel vocabulary, past tense forms

## Task
You and I are planning a 3-day trip. We have:
- Budget: $500
- Location: Within 200km
- Interests: History and food

Work together to create itinerary.

## Planning
Prepare to present our plan to the "group"

## Report
Share our itinerary with justification

## Post-task
Analyze past tense usage
Practice modal verbs for suggestions
```

## 5. Interleaved & Retrieval Practice (Bjork, 1994)

### Core Principle
Mixing different practice types and forcing retrieval from memory creates "desirable difficulties" that strengthen learning more than blocked repetition.

### Implementation

**Interleaving Schedule:**
```
Don't practice:
- 20 minutes of just present perfect → blocked practice

Instead practice:
- Present perfect (5 min)
- Prepositions (5 min)
- Vocabulary from yesterday (5 min)
- Present perfect again (5 min)
→ interleaved practice
```

**Retrieval Practice Design:**
```markdown
# Vocabulary Practice with Retrieval

## No Cuing (Retrieval)
Cover: "friend" = [select from options]
A) colleague, partner, acquaintance
B) ally, companion, mate
C) associate, contact, connection

[Forces retrieval from memory]

## With Cuing (Not retrieval)
Cover: "friend" = someone you like and trust
[Provides answer - less effective]
```

**Grammar Interleaving Example:**
```
Practice session (10 minutes):
1. Present perfect (2 min)
2. Past simple (2 min)
3. Articles (2 min)
4. Present perfect (2 min)
5. Articles (2 min)
→ Mix reinforces discrimination
```

## 6. CEFR Framework (2001)

### Core Principle
Standardized proficiency scale with "can-do" statements that align teaching, learning, and assessment.

### Implementation - Level Alignment

**A1 (Beginner):**
- Can understand and use familiar everyday expressions
- Can introduce themselves and others
- Can ask and answer simple questions
- **Lesson focus:** High-frequency vocabulary, simple sentence patterns

**A2 (Elementary):**
- Can understand sentences and frequently used expressions
- Can communicate in simple, routine tasks
- Can describe in simple terms their background and immediate environment
- **Lesson focus:** Expanding vocabulary, basic grammar, functional language

**B1 (Intermediate):**
- Can understand main points of clear standard input
- Can deal with most situations while traveling
- Can produce simple connected text on familiar topics
- **Lesson focus:** Connected speech, paragraph structure, opinion expression

**B2 (Upper Intermediate):**
- Can understand main ideas of complex text
- Can interact with fluency and spontaneity with native speakers
- Can produce clear, detailed text on wide range of subjects
- **Lesson focus:** Abstract topics, nuance, register, argumentation

**C1 (Advanced):**
- Can understand a wide range of demanding, longer texts
- Can express ideas fluently and spontaneously without searching for expressions
- Can use language flexibly for social, academic, and professional purposes
- **Lesson focus:** Precision, style, implicit meaning, complex argumentation

**C2 (Proficiency):**
- Can understand with ease virtually everything heard or read
- Can summarize information from different sources
- Can express themselves spontaneously, very fluently and precisely
- **Lesson focus:** Subtle nuance, cultural reference, rhetorical effect

**Can-Do Integration:**
```markdown
# Lesson: Making Requests (B1)

## Learning Objectives (CEFR-aligned)
By the end of this lesson, you can:
- Make polite requests in various contexts
- Respond appropriately to requests
- Refuse requests politely
- Negotiate request terms
```

## Cross-Methodology Integration

**Comprehensive Lesson Flow:**
```
1. [CLT/TBLT] Task: Meaning-focused communication scenario
2. [Input Hypothesis] Input at i+1 level during task
3. [SRS] Review items due during natural breaks
4. [Interleaving] Mix grammar points within practice
5. [Affective Filter] Low-stakes, encouraging environment
6. [CEFR] Clear alignment with can-do statements
```

## Research-Backed Do's and Don'ts

### Do:
- Provide comprehensible input at i+1 level
- Use spaced repetition for vocabulary and grammar
- Design tasks with information gaps
- Interleave practice types
- Maintain low affective filter through encouragement
- Align objectives with CEFR can-do statements

### Don't:
- Over-correct errors that don't impede communication
- Use massed practice (cramming) for long-term retention
- Focus on grammatical accuracy over communicative success
- Allow anxiety to dominate learning experience
- Skip scaffolding for challenging tasks
- Ignore learner's native language (L1) as a resource

## References to Original Papers

See `SECOND-BRAIN-KNOWLEDGE-PAPER.md` for full citations. This document extracts operational principles from each source for direct application in the skill's implementation.
