# Database Schema Documentation
## Multilingual Language Learning Coach

**Database:** PostgreSQL 14+
**Schema Version:** 1.0.0
**Last Updated:** 2026-08-04

---

## Overview

This database supports a production-grade multilingual language learning system with 8 target languages, comprehensive tracking, and research-backed methodologies.

---

## Schema Architecture

### Schema: `public`

#### Table: `learners`

Stores core learner profile information.

```sql
CREATE TABLE learners (
    learner_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    username VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_active TIMESTAMPTZ,
    account_status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (account_status IN ('active', 'suspended', 'deleted')),
    native_language VARCHAR(10) NOT NULL CHECK (native_language IN ('EN', 'JP', 'CN', 'KR', 'VN', 'RU', 'FR', 'TH')),

    -- Learning preferences
    weekly_time_commitment_minutes INTEGER DEFAULT 180 CHECK (weekly_time_commitment_minutes >= 30 AND weekly_time_commitment_minutes <= 1000),
    preferred_learning_style VARCHAR(50),
    affective_filter_preference VARCHAR(20) DEFAULT 'balanced' CHECK (affective_filter_preference IN ('strict', 'balanced', 'lenient')),

    -- Metadata
    metadata JSONB DEFAULT '{}',
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', username || ' ' || COALESCE(email, ''))) STORED
);

CREATE INDEX idx_learners_email ON learners(email);
CREATE INDEX idx_learners_native_language ON learners(native_language);
CREATE INDEX idx_learners_last_active ON learners(last_active DESC);
CREATE INDEX idx_learners_search ON learners USING GIN(search_vector);
```

#### Table: `learner_profiles`

Extended profile information including CEFR levels and learning goals.

```sql
CREATE TABLE learner_profiles (
    profile_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    target_language VARCHAR(10) NOT NULL CHECK (target_language IN ('EN', 'JP', 'CN', 'KR', 'VN', 'RU', 'FR', 'TH')),

    -- CEFR levels
    overall_level VARCHAR(10) NOT NULL CHECK (overall_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    listening_level VARCHAR(10) CHECK (listening_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    reading_level VARCHAR(10) CHECK (reading_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    speaking_level VARCHAR(10) CHECK (speaking_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    writing_level VARCHAR(10) CHECK (writing_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),

    -- Confidence scores
    overall_confidence DECIMAL(3,2) CHECK (overall_confidence BETWEEN 0 AND 1),
    listening_confidence DECIMAL(3,2) CHECK (listening_confidence BETWEEN 0 AND 1),
    reading_confidence DECIMAL(3,2) CHECK (reading_confidence BETWEEN 0 AND 1),
    speaking_confidence DECIMAL(3,2) CHECK (speaking_confidence BETWEEN 0 AND 1),
    writing_confidence DECIMAL(3,2) CHECK (writing_confidence BETWEEN 0 AND 1),

    -- Assessment tracking
    last_assessment_date TIMESTAMPTZ,
    assessment_count INTEGER DEFAULT 0,
    diagnostic_data JSONB,

    -- Learning goals
    learning_goals JSONB DEFAULT '[]',
    target_completion_date DATE,

    -- Metadata
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT unique_learner_language UNIQUE (learner_id, target_language)
);

CREATE INDEX idx_profile_learner_language ON learner_profiles(learner_id, target_language);
CREATE INDEX idx_profile_overall_level ON learner_profiles(overall_level);
CREATE INDEX idx_profile_last_assessment ON learner_profiles(last_assessment_date DESC);
```

#### Table: `learning_sessions`

Tracks all learning sessions with detailed activity data.

```sql
CREATE TABLE learning_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,

    -- Session info
    session_type VARCHAR(50) NOT NULL CHECK (session_type IN ('diagnostic', 'lesson', 'practice', 'role_play', 'srs_review')),
    language VARCHAR(10) NOT NULL,
    level_at_time VARCHAR(10),

    -- Timing
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_minutes INTEGER,
    planned_duration_minutes INTEGER,

    -- Session content
    topic VARCHAR(255),
    lesson_type VARCHAR(100),
    activities JSONB DEFAULT '[]',

    -- Progress data
    srs_items_reviewed INTEGER DEFAULT 0,
    srs_items_new INTEGER DEFAULT 0,
    srs_items_correct INTEGER DEFAULT 0,

    -- Quality metrics
    learner_satisfaction INTEGER CHECK (learner_satisfaction BETWEEN 1 AND 5),
    perceived_difficulty INTEGER CHECK (perceived_difficulty BETWEEN 1 AND 5),
    completion_status VARCHAR(20) DEFAULT 'in_progress' CHECK (completion_status IN ('in_progress', 'completed', 'abandoned', 'error')),

    -- Error tracking
    errors_encountered JSONB DEFAULT '[]',
    errors_corrected INTEGER DEFAULT 0,

    -- Affective filter
    affective_filter_state VARCHAR(20) CHECK (affective_filter_state IN ('low', 'normal', 'high', 'very_high')),
    interventions_applied JSONB DEFAULT '[]',

    -- Metadata
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT end_after_started CHECK (ended_at IS NULL OR ended_at >= started_at)
);

CREATE INDEX idx_sessions_learner_date ON learning_sessions(learner_id, started_at DESC);
CREATE INDEX idx_sessions_type ON learning_sessions(session_type);
CREATE INDEX idx_sessions_language ON learning_sessions(language);
CREATE INDEX idx_sessions_completion ON learning_sessions(completion_status);
CREATE INDEX idx_sessions_duration ON learning_sessions(duration_minutes);
```

#### Table: `srs_items`

Spaced repetition system items with full scheduling data.

```sql
CREATE TABLE srs_items (
    item_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    language VARCHAR(10) NOT NULL,

    -- Item identification
    item_type VARCHAR(50) NOT NULL CHECK (item_type IN ('vocabulary', 'grammar', 'phrase', 'phonetic', 'pragmatic')),
    item_content VARCHAR(1000) NOT NULL,
    translation TEXT NOT NULL,
    context_example TEXT,

    -- Categorization
    difficulty_band VARCHAR(20) CHECK (difficulty_band IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    frequency_rank INTEGER,
    tags JSONB DEFAULT '[]',

    -- SRS scheduling data
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_reviewed_at TIMESTAMPTZ,
    next_review_at TIMESTAMPTZ NOT NULL,

    -- SuperMemo-2 parameters
    interval_days INTEGER DEFAULT 1,
    ease_factor DECIMAL(4,2) DEFAULT 2.50 CHECK (ease_factor >= 1.3),
    repetitions INTEGER DEFAULT 0,
    leitner_box INTEGER DEFAULT 1 CHECK (leitner_box BETWEEN 1 AND 6),

    -- Performance tracking
    total_reviews INTEGER DEFAULT 0,
    successful_reviews INTEGER DEFAULT 0,
    success_rate DECIMAL(4,3) DEFAULT 0.000,
    last_quality_rating INTEGER CHECK (last_quality_rating BETWEEN 0 AND 5),

    -- State
    item_state VARCHAR(20) DEFAULT 'active' CHECK (item_state IN ('active', 'suspended', 'archived', 'deleted')),
    suspended_reason TEXT,

    -- Metadata
    metadata JSONB DEFAULT '{}',
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', item_content || ' ' || translation)) STORED
);

CREATE INDEX idx_srs_learner_next_review ON srs_items(learner_id, next_review_at) WHERE item_state = 'active';
CREATE INDEX idx_srs_profile_type ON srs_items(profile_id, item_type) WHERE item_state = 'active';
CREATE INDEX idx_srs_language ON srs_items(language, item_state);
CREATE INDEX idx_srs_search ON srs_items USING GIN(search_vector);
CREATE INDEX idx_srs_success_rate ON srs_items(success_rate) WHERE item_state = 'active' AND total_reviews >= 5;
```

#### Table: `srs_review_history`

Detailed history of all SRS reviews for analytics.

```sql
CREATE TABLE srs_review_history (
    review_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id UUID NOT NULL REFERENCES srs_items(item_id) ON DELETE CASCADE,
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    session_id UUID REFERENCES learning_sessions(session_id) ON DELETE SET NULL,

    -- Review data
    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    quality_rating INTEGER NOT NULL CHECK (quality_rating BETWEEN 0 AND 5),

    -- SRS state before review
    interval_before INTEGER,
    ease_factor_before DECIMAL(4,2),
    repetitions_before INTEGER,
    leitner_box_before INTEGER,

    -- SRS state after review
    interval_after INTEGER,
    ease_factor_after DECIMAL(4,2),
    repetitions_after INTEGER,
    leitner_box_after INTEGER,

    -- Timing data
    response_time_seconds INTEGER,
    review_method VARCHAR(50) CHECK (review_method IN ('active_recall', 'cued_recall', 'recognition', 'production')),

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_review_history_item_date ON srs_review_history(item_id, reviewed_at DESC);
CREATE INDEX idx_review_history_learner_date ON srs_review_history(learner_id, reviewed_at DESC);
CREATE INDEX idx_review_history_session ON srs_review_history(session_id);
CREATE INDEX idx_review_history_quality ON srs_review_history(quality_rating);
```

#### Table: `progress_metrics`

Detailed progress tracking and analytics.

```sql
CREATE TABLE progress_metrics (
    metric_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    session_id UUID REFERENCES learning_sessions(session_id) ON DELETE SET NULL,

    -- Metric identification
    metric_type VARCHAR(50) NOT NULL CHECK (metric_type IN (
        'srs_retention', 'lesson_completion', 'time_on_task',
        'error_patterns', 'vocabulary_growth', 'grammar_mastery',
        'pronunciation_accuracy', 'fluency_score', 'comprehension_score'
    )),

    -- Metric data
    metric_value DECIMAL(10,4) NOT NULL,
    metric_unit VARCHAR(50),
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Context
    metric_context JSONB,
    comparison_baseline DECIMAL(10,4),
    comparison_target DECIMAL(10,4),

    -- Trend analysis
    trend_direction VARCHAR(20) CHECK (trend_direction IN ('up', 'down', 'stable', 'volatile')),
    trend_significance VARCHAR(20) CHECK (trend_significance IN ('significant', 'moderate', 'insignificant')),

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_metrics_learner_type_date ON progress_metrics(learner_id, metric_type, recorded_at DESC);
CREATE INDEX idx_metrics_profile_type_date ON progress_metrics(profile_id, metric_type, recorded_at DESC);
CREATE INDEX idx_metrics_session ON progress_metrics(session_id);
CREATE INDEX idx_metrics_value_range ON progress_metrics(metric_type, metric_value);
```

#### Table: `error_patterns`

Tracking of recurring error patterns for targeted intervention.

```sql
CREATE TABLE error_patterns (
    pattern_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    language VARCHAR(10) NOT NULL,

    -- Pattern identification
    error_type VARCHAR(50) NOT NULL CHECK (error_type IN ('grammar', 'vocabulary', 'pronunciation', 'pragmatic', 'orthography')),
    pattern_description TEXT NOT NULL,
    pattern_category VARCHAR(100),

    -- Tracking
    first_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    observation_count INTEGER DEFAULT 1,

    -- Severity
    severity VARCHAR(20) NOT NULL DEFAULT 'medium' CHECK (severity IN ('minor', 'local', 'global', 'blocking')),
    impact_level VARCHAR(20) DEFAULT 'moderate' CHECK (impact_level IN ('low', 'moderate', 'high', 'critical')),

    -- Status
    pattern_status VARCHAR(20) DEFAULT 'active' CHECK (pattern_status IN ('active', 'improving', 'resolved', 'archived')),
    resolution_strategy TEXT,

    -- Interference analysis
    l1_interference BOOLEAN DEFAULT false,
    l1_source VARCHAR(10),
    contrastive_notes TEXT,

    -- Intervention tracking
    interventions_attempted JSONB DEFAULT '[]',
    intervention_success JSONB,

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_error_patterns_learner_status ON error_patterns(learner_id, pattern_status, last_observed_at DESC);
CREATE INDEX idx_error_patterns_type ON error_patterns(error_type, pattern_status);
CREATE INDEX idx_error_patterns_severity ON error_patterns(severity, pattern_status);
CREATE INDEX idx_error_patterns_frequency ON error_patterns(observation_count DESC) WHERE pattern_status = 'active';
```

#### Table: `lesson_library`

Catalog of lesson content for all languages and levels.

```sql
CREATE TABLE lesson_library (
    lesson_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Lesson identification
    language VARCHAR(10) NOT NULL,
    cefr_level VARCHAR(10) NOT NULL CHECK (cefr_level IN ('A1', 'A2', 'B1', 'B2', 'C1')),
    lesson_type VARCHAR(50) NOT NULL CHECK (lesson_type IN ('vocabulary', 'grammar', 'integrated', 'pronunciation', 'role_play', 'writing', 'listening')),
    topic VARCHAR(255) NOT NULL,
    subtopic VARCHAR(255),

    -- Content
    title VARCHAR(500) NOT NULL,
    description TEXT,
    objectives JSONB DEFAULT '[]',
    duration_minutes INTEGER DEFAULT 20,

    -- Lesson structure
    lesson_structure JSONB NOT NULL,
    content JSONB NOT NULL,
    resources JSONB DEFAULT '[]',

    -- Metadata
    difficulty_score DECIMAL(4,2) CHECK (difficulty_score BETWEEN 0 AND 1),
    engagement_score DECIMAL(4,2) CHECK (engagement_score BETWEEN 0 AND 1),
    completion_rate DECIMAL(4,3) DEFAULT 0.000,

    -- Research backing
    methodology_references JSONB DEFAULT '[]',
    research_papers JSONB DEFAULT '[]',

    -- Quality assurance
    created_by VARCHAR(100),
    reviewed_by VARCHAR(100),
    quality_status VARCHAR(20) DEFAULT 'draft' CHECK (quality_status IN ('draft', 'reviewed', 'approved', 'published', 'deprecated')),

    -- Usage tracking
    usage_count INTEGER DEFAULT 0,
    average_rating DECIMAL(3,2),
    last_used_at TIMESTAMPTZ,

    -- Timestamps
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    published_at TIMESTAMPTZ,

    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', title || ' ' || COALESCE(description, ''))) STORED
);

CREATE INDEX idx_lesson_language_level_type ON lesson_library(language, cefr_level, lesson_type);
CREATE INDEX idx_lesson_topic ON lesson_library(topic);
CREATE INDEX idx_lesson_status ON lesson_library(quality_status);
CREATE INDEX idx_lesson_search ON lesson_library USING GIN(search_vector);
```

#### Table: `assessments`

Assessment and diagnostic test definitions.

```sql
CREATE TABLE assessments (
    assessment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Assessment identification
    language VARCHAR(10) NOT NULL,
    assessment_type VARCHAR(50) NOT NULL CHECK (assessment_type IN ('cefr_diagnostic', 'placement', 'progress', 'proficiency')),
    cefr_level VARCHAR(10) CHECK (cefr_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    skill_focus VARCHAR(50) CHECK (skill_focus IN ('listening', 'reading', 'speaking', 'writing', 'integrated')),

    -- Content
    title VARCHAR(500) NOT NULL,
    description TEXT,
    instructions TEXT,
    duration_minutes INTEGER DEFAULT 30,

    -- Assessment structure
    sections JSONB NOT NULL,
    questions JSONB NOT NULL,
    scoring_rubric JSONB NOT NULL,
    passing_criteria JSONB,

    -- Validation
    validity_evidence JSONB,
    reliability_coefficient DECIMAL(4,3),

    -- Quality assurance
    created_by VARCHAR(100),
    quality_status VARCHAR(20) DEFAULT 'draft' CHECK (quality_status IN ('draft', 'validated', 'approved', 'active', 'deprecated')),

    -- Usage
    usage_count INTEGER DEFAULT 0,
    average_completion_time_minutes INTEGER,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_assessment_language_type ON assessments(language, assessment_type);
CREATE INDEX idx_assessment_level_skill ON assessments(cefr_level, skill_focus);
CREATE INDEX idx_assessment_status ON assessments(quality_status);
```

#### Table: `assessment_results`

Results from completed assessments.

```sql
CREATE TABLE assessment_results (
    result_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assessment_id UUID NOT NULL REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    session_id UUID REFERENCES learning_sessions(session_id) ON DELETE SET NULL,

    -- Timing
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ NOT NULL,
    duration_minutes INTEGER,

    -- Results
    overall_score DECIMAL(5,2),
    overall_level VARCHAR(10) CHECK (overall_level IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2')),
    overall_confidence DECIMAL(3,2) CHECK (overall_confidence BETWEEN 0 AND 1),

    -- Sub-skill scores
    listening_score DECIMAL(5,2),
    listening_level VARCHAR(10),
    listening_confidence DECIMAL(3,2),

    reading_score DECIMAL(5,2),
    reading_level VARCHAR(10),
    reading_confidence DECIMAL(3,2),

    speaking_score DECIMAL(5,2),
    speaking_level VARCHAR(10),
    speaking_confidence DECIMAL(3,2),

    writing_score DECIMAL(5,2),
    writing_level VARCHAR(10),
    writing_confidence DECIMAL(3,2),

    -- Detailed responses
    responses JSONB NOT NULL,
    section_scores JSONB,

    -- Analysis
    strengths JSONB DEFAULT '[]',
    areas_for_improvement JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',

    -- Metadata
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_results_learner_date ON assessment_results(learner_id, completed_at DESC);
CREATE INDEX idx_results_assessment_date ON assessment_results(assessment_id, completed_at DESC);
CREATE INDEX idx_results_profile ON assessment_results(profile_id);
CREATE INDEX idx_results_level ON assessment_results(overall_level);
```

#### Table: `recommendations`

Adaptation recommendations generated by the system.

```sql
CREATE TABLE recommendations (
    recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    session_id UUID REFERENCES learning_sessions(session_id) ON DELETE SET NULL,

    -- Recommendation identification
    recommendation_type VARCHAR(50) NOT NULL CHECK (recommendation_type IN ('difficulty', 'practice_type', 'frequency', 'focus', 'methodology')),
    category VARCHAR(100) NOT NULL,

    -- Content
    recommendation_text TEXT NOT NULL,
    rationale TEXT NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'medium' CHECK (priority IN ('critical', 'high', 'medium', 'low')),

    -- Status
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'acknowledged', 'accepted', 'rejected', 'implemented', 'expired')),
    acknowledged_at TIMESTAMPTZ,
    implemented_at TIMESTAMPTZ,

    -- Effectiveness tracking
    outcome_measured BOOLEAN DEFAULT false,
    outcome_data JSONB,

    -- Metadata
    generated_by VARCHAR(100) DEFAULT 'system',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    valid_until TIMESTAMPTZ
);

CREATE INDEX idx_recommendations_learner_status ON recommendations(learner_id, status, created_at DESC);
CREATE INDEX idx_recommendations_type_priority ON recommendations(recommendation_type, priority, status);
CREATE INDEX idx_recommendations_valid ON recommendations(valid_until) WHERE status = 'pending';
```

#### Table: `learner_aptitudes`

Cognitive aptitude assessments and profiles.

```sql
CREATE TABLE learner_aptitudes (
    aptitude_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    language VARCHAR(10) NOT NULL,

    -- Aptitude dimensions
    language_analytic_ability DECIMAL(4,2) CHECK (language_analytic_ability BETWEEN 0 AND 1),
    phonological_coding DECIMAL(4,2) CHECK (phonological_coding BETWEEN 0 AND 1),
    working_memory DECIMAL(4,2) CHECK (working_memory BETWEEN 0 AND 1),
    pattern_recognition DECIMAL(4,2) CHECK (pattern_recognition BETWEEN 0 AND 1),

    -- Aptitude profile
    aptitude_profile JSONB,
    dominant_style VARCHAR(50),
    learning_style_recommendations JSONB,

    -- Assessment metadata
    assessed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    assessment_method VARCHAR(100),
    confidence_level DECIMAL(3,2) CHECK (confidence_level BETWEEN 0 AND 1),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT unique_learner_language_aptitude UNIQUE (learner_id, language)
);

CREATE INDEX idx_aptitudes_learner ON learner_aptitudes(learner_id, language);
```

#### Table: `contrastive_analysis`

L1-L2 contrastive analysis data for all language combinations.

```sql
CREATE TABLE contrastive_analysis (
    analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Language combination
    l1_language VARCHAR(10) NOT NULL,
    l2_language VARCHAR(10) NOT NULL,
    l1_l2_pair VARCHAR(20) GENERATED ALWAYS AS (l1_language || '-to-' || l2_language) STORED,

    -- Analysis category
    analysis_category VARCHAR(50) NOT NULL CHECK (analysis_category IN ('phonology', 'grammar', 'pragmatics', 'writing_system', 'vocabulary', 'culture')),

    -- Analysis content
    feature_description TEXT NOT NULL,
    l1_description TEXT,
    l2_description TEXT,

    -- Interference patterns
    interference_type VARCHAR(50) CHECK (interference_type IN ('positive_transfer', 'negative_transfer', 'neutral', 'complex')),
    difficulty_level VARCHAR(20) CHECK (difficulty_level IN ('none', 'low', 'medium', 'high', 'very_high')),
    frequency VARCHAR(20) CHECK (frequency IN ('rare', 'occasional', 'common', 'very_common')),

    -- Pedagogical implications
    teaching_priority VARCHAR(20) CHECK (teaching_priority IN ('none', 'low', 'medium', 'high', 'critical')),
    recommended_approach TEXT,
    practice_recommendations JSONB DEFAULT '[]',

    -- Examples
    l1_example TEXT,
    l2_example TEXT,
    minimal_pairs JSONB DEFAULT '[]',

    -- Research backing
    research_sources JSONB DEFAULT '[]',
    confidence_level VARCHAR(20) DEFAULT 'well-established',

    -- Metadata
    created_by VARCHAR(100),
    quality_status VARCHAR(20) DEFAULT 'draft' CHECK (quality_status IN ('draft', 'reviewed', 'approved', 'published')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT unique_analysis UNIQUE (l1_language, l2_language, analysis_category, feature_description)
);

CREATE INDEX idx_contrastive_pair ON contrastive_analysis(l1_language, l2_language);
CREATE INDEX idx_contrastive_category ON contrastive_analysis(analysis_category);
CREATE INDEX idx_contrastive_difficulty ON contrastive_analysis(difficulty_level);
```

---

## Views

### View: `learner_dashboard_summary`

Provides aggregated learner data for dashboard display.

```sql
CREATE VIEW learner_dashboard_summary AS
SELECT
    l.learner_id,
    l.username,
    lp.target_language,
    lp.overall_level,
    lp.last_assessment_date,
    COUNT(DISTINCT ls.session_id) AS total_sessions,
    SUM(ls.duration_minutes) AS total_study_minutes,
    AVG(ls.learner_satisfaction) AS avg_satisfaction,
    (SELECT COUNT(*) FROM srs_items si WHERE si.learner_id = l.learner_id AND si.item_state = 'active') AS active_srs_items,
    (SELECT COUNT(DISTINCT rm.metric_type) FROM progress_metrics rm WHERE rm.learner_id = l.learner_id AND rm.recorded_at > NOW() - INTERVAL '30 days') AS metrics_tracked_30d,
    l.last_active
FROM learners l
LEFT JOIN learner_profiles lp ON l.learner_id = lp.learner_id
LEFT JOIN learning_sessions ls ON l.learner_id = ls.learner_id
GROUP BY l.learner_id, l.username, lp.target_language, lp.overall_level, lp.last_assessment_date, l.last_active;
```

### View: `srs_due_items`

Items due for review in the next 24 hours.

```sql
CREATE VIEW srs_due_items AS
SELECT
    si.item_id,
    si.learner_id,
    si.language,
    si.item_type,
    si.item_content,
    si.translation,
    si.next_review_at,
    si.interval_days,
    si.ease_factor,
    si.repetitions,
    si.success_rate,
    le.learners,
    lpo.target_language,
    lpo.overall_level
FROM srs_items si
JOIN learners le ON si.learner_id = le.learner_id
JOIN learner_profiles lpo ON si.learner_id = lpo.learner_id AND si.language = lpo.target_language
WHERE si.item_state = 'active'
  AND si.next_review_at <= NOW() + INTERVAL '24 hours'
ORDER BY si.next_review_at ASC;
```

### View: `error_pattern_hotspots`

Active error patterns requiring intervention.

```sql
CREATE VIEW error_pattern_hotspots AS
SELECT
    ep.pattern_id,
    ep.learner_id,
    ep.language,
    ep.error_type,
    ep.pattern_description,
    ep.severity,
    ep.observation_count,
    ep.last_observed_at,
    ep.pattern_status,
    COUNT(r.recommendation_id) FILTER (WHERE r.status = 'pending') AS pending_recommendations
FROM error_patterns ep
LEFT JOIN recommendations r ON ep.learner_id = r.learner_id AND r.category = ep.error_type
WHERE ep.pattern_status IN ('active', 'improving')
  AND ep.observation_count >= 3
  AND ep.last_observed_at > NOW() - INTERVAL '30 days'
GROUP BY ep.pattern_id, ep.learner_id, ep.language, ep.error_type, ep.pattern_description, ep.severity, ep.observation_count, ep.last_observed_at, ep.pattern_status
HAVING COUNT(r.recommendation_id FILTER (WHERE r.status = 'pending')) < 2
ORDER BY ep.severity DESC, ep.observation_count DESC;
```

---

## Functions

### Function: `update_learner_rankings`

Update learner rankings based on various metrics.

```sql
CREATE OR REPLACE FUNCTION update_learner_rankings()
RETURNS TRIGGER AS $$
BEGIN
    -- Update total study time in learners table
    UPDATE learners l
    SET total_study_time = (
        SELECT COALESCE(SUM(duration_minutes), 0)
        FROM learning_sessions
        WHERE learner_id = l.learner_id
    )
    WHERE l.learner_id = NEW.learner_id;

    -- Update last active
    UPDATE learners
    SET last_active = NEW.ended_at
    WHERE learner_id = NEW.learner_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_learner_after_session
AFTER INSERT OR UPDATE ON learning_sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_learner_rankings();
```

### Function: `calculate_retention_rate`

Calculate retention rate for a learner's SRS items.

```sql
CREATE OR REPLACE FUNCTION calculate_retention_rate(p_learner_id UUID, p_days INTEGER DEFAULT 30)
RETURNS DECIMAL AS $$
DECLARE
    v_retention_rate DECIMAL(4,3);
BEGIN
    SELECT COALESCE(
        SUM(CASE WHEN quality_rating >= 3 THEN 1 ELSE 0 END)::DECIMAL /
        NULLIF(COUNT(*), 0),
        0
    )
    INTO v_retention_rate
    FROM srs_review_history
    WHERE learner_id = p_learner_id
      AND reviewed_at > NOW() - (p_days || ' days')::INTERVAL;

    RETURN v_retention_rate;
END;
$$ LANGUAGE plpgsql;
```

---

## Triggers

### Trigger: `update_timestamps`

Automatically update `updated_at` timestamps.

```sql
CREATE OR REPLACE FUNCTION update_timestamps()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to relevant tables
CREATE TRIGGER update_learner_profiles_timestamp
BEFORE UPDATE ON learner_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamps();

CREATE TRIGGER update_lessons_timestamp
BEFORE UPDATE ON lesson_library
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamps();

CREATE TRIGGER update_assessments_timestamp
BEFORE UPDATE ON assessments
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamps();

CREATE TRIGGER update_aptitudes_timestamp
BEFORE UPDATE ON learner_aptitudes
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamps();

CREATE TRIGGER update_contrastive_analysis_timestamp
BEFORE UPDATE ON contrastive_analysis
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamps();
```

---

## Database Constraints & Business Rules

### Foreign Key Relationships

```
learners (1) ----< (N) learner_profiles
learners (1) ----< (N) learning_sessions
learners (1) ----< (N) srs_items
learners (1) ----< (N) progress_metrics
learners (1) ----< (N) error_patterns
learners (1) ----< (N) learner_aptitudes
learners (1) ----< (N) recommendations
learners (1) ----< (N) assessment_results

learner_profiles (1) ----< (N) learning_sessions
learner_profiles (1) ----< (N) srs_items
learner_profiles (1) ----< (N) progress_metrics
learner_profiles (1) ----< (N) error_patterns
learner_profiles (1) ----< (N) recommendations
learner_profiles (1) ----< (N) assessment_results
learner_profiles (1) ----< (N) learner_aptitudes

assessments (1) ----< (N) assessment_results

learning_sessions (1) ----< (N) srs_review_history
learning_sessions (1) ----< (N) progress_metrics
learning_sessions (1) ----< (N) assessment_results

srs_items (1) ----< (N) srs_review_history
```

### Data Integrity Rules

1. **CEFR Level Consistency**: All level fields must be valid CEFR levels
2. **SRS Parameter Ranges**: Ease factor ≥ 1.3, quality 0-5, intervals ≥ 1
3. **Session Timing**: `ended_at` must be ≥ `started_at`
4. **Success Rate Bounds**: All success rates between 0 and 1
5. **Rating Scales**: Satisfaction and difficulty ratings 1-5
6. **Unique Constraints**: Learner cannot have duplicate profiles for same language

---

## Performance Optimization

### Indexes Summary

- **High-Frequency Queries**: Learner data, session lookups, SRS due items
- **Composite Indexes**: (learner_id, date) for time-series queries
- **GIN Indexes**: JSONB fields and full-text search
- **Partial Indexes**: Active items only, recent metrics only

### Query Optimization Tips

1. **Use views** for complex aggregations
2. **Materialize** frequently accessed dashboard data
3. **Partition** large tables by date or learner_id for scalability
4. **Connection pooling** essential for concurrent access
5. **Query timeouts** set to prevent runaway queries

---

## Scaling Considerations

### Horizontal Scaling

1. **Read Replicas**: Direct read queries to replicas
2. **Connection Routing**: Use PgBouncer for connection pooling
3. **Table Partitioning**: Partition by `learner_id` hash for multi-tenant
4. **Archive Strategy**: Move old data to cold storage

### Vertical Scaling

1. **RAM**: 16GB+ for production, 32GB+ for large deployments
2. **CPU**: 4+ cores for concurrent query processing
3. **Storage**: SSD with 10K+ IOPS for performance
4. **Network**: 1Gbps+ for data transfer

---

## Backup & Recovery

### Backup Strategy

1. **Continuous Archiving**: WAL archiving for point-in-time recovery
2. **Daily Full Backups**: `pg_dump` at off-peak hours
3. **Weekly Schema Backups**: Separate schema dumps
4. **Off-site Storage**: Copy backups to separate location

### Recovery Procedures

1. **Point-in-Time Recovery**: Use WAL archives
2. **PITR Targets**: Recover to specific transaction
3. **Partial Recovery**: Restore specific tables or schemas
4. **Validation**: Run integrity checks post-recovery

---

This schema supports production-grade operation with comprehensive tracking, analytics, and research-backed methodology implementation.
