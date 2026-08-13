-- Migration: 001_initial_schema
-- Description: Create initial database schema for multilingual language tutor
-- Version: 1.0.0
-- Date: 2026-08-04

BEGIN;

-- ============================================================================
-- ENUMS
-- ============================================================================

CREATE TYPE account_status AS ENUM ('active', 'suspended', 'deleted');
CREATE TYPE learning_style AS ENUM ('visual', 'auditory', 'kinesthetic', 'mixed', 'unknown');
CREATE TYPE affective_preference AS ENUM ('strict', 'balanced', 'lenient');
CREATE TYPE language_code AS ENUM ('EN', 'JP', 'CN', 'KR', 'VN', 'RU', 'FR', 'TH');
CREATE TYPE cefr_level AS ENUM ('A1', 'A2', 'B1', 'B2', 'C1', 'C2');
CREATE TYPE session_type AS ENUM ('diagnostic', 'lesson', 'practice', 'role_play', 'srs_review');
CREATE TYPE completion_status AS ENUM ('in_progress', 'completed', 'abandoned', 'error');
CREATE TYPE affective_state AS ENUM ('low', 'normal', 'high', 'very_high');
CREATE TYPE srs_item_type AS ENUM ('vocabulary', 'grammar', 'phrase', 'phonetic', 'pragmatic');
CREATE TYPE difficulty_band AS ENUM ('A1', 'A2', 'B1', 'B2', 'C1', 'C2');
CREATE TYPE item_state AS ENUM ('active', 'suspended', 'archived', 'deleted');
CREATE TYPE error_category AS ENUM ('grammar', 'vocabulary', 'pronunciation', 'pragmatic', 'orthography');
CREATE TYPE error_severity AS ENUM ('minor', 'local', 'global', 'blocking');
CREATE TYPE pattern_status AS ENUM ('active', 'improving', 'resolved', 'archived');
CREATE TYPE metric_type AS ENUM ('srs_retention', 'lesson_completion', 'time_on_task', 'error_patterns', 'vocabulary_growth', 'grammar_mastery', 'pronunciation_accuracy', 'fluency_score', 'comprehension_score');
CREATE TYPE trend_direction AS ENUM ('up', 'down', 'stable', 'volatile');
CREATE TYPE trend_significance AS ENUM ('significant', 'moderate', 'insignificant');
CREATE TYPE assessment_type AS ENUM ('cefr_diagnostic', 'placement', 'progress', 'proficiency');
CREATE TYPE skill_focus AS ENUM ('listening', 'reading', 'speaking', 'writing', 'integrated');
CREATE TYPE lesson_type AS ENUM ('vocabulary', 'grammar', 'integrated', 'pronunciation', 'role_play', 'writing', 'listening');
CREATE TYPE quality_status AS ENUM ('draft', 'reviewed', 'approved', 'published', 'deprecated');
CREATE TYPE recommendation_type AS ENUM ('difficulty', 'practice_type', 'frequency', 'focus', 'methodology');
CREATE TYPE rec_priority AS ENUM ('critical', 'high', 'medium', 'low');
CREATE TYPE rec_status AS ENUM ('pending', 'acknowledged', 'accepted', 'rejected', 'implemented', 'expired');
CREATE TYPE interference_type AS ENUM ('positive_transfer', 'negative_transfer', 'neutral', 'complex');
CREATE TYPE difficulty_level AS ENUM ('none', 'low', 'medium', 'high', 'very_high');
CREATE TYPE transfer_frequency AS ENUM ('rare', 'occasional', 'common', 'very_common');
CREATE TYPE teach_priority AS ENUM ('none', 'low', 'medium', 'high', 'critical');
CREATE TYPE confidence_level AS ENUM ('well-established', 'moderate', 'limited', 'speculative');

-- ============================================================================
-- TABLES
-- ============================================================================

-- Core learner table
CREATE TABLE learners (
    learner_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    username VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_active TIMESTAMPTZ,
    account_status account_status NOT NULL DEFAULT 'active',
    native_language language_code NOT NULL,

    -- Learning preferences
    weekly_time_commitment_minutes INTEGER DEFAULT 180 CHECK (weekly_time_commitment_minutes >= 30 AND weekly_time_commitment_minutes <= 1000),
    preferred_learning_style learning_style DEFAULT 'mixed',
    affective_filter_preference affective_preference DEFAULT 'balanced',

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_learners_email ON learners(email);
CREATE INDEX idx_learners_native_language ON learners(native_language);
CREATE INDEX idx_learners_last_active ON learners(last_active DESC);
CREATE INDEX idx_learners_account_status ON learners(account_status);

-- Extended learner profiles
CREATE TABLE learner_profiles (
    profile_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    target_language language_code NOT NULL,

    -- CEFR levels
    overall_level cefr_level NOT NULL,
    listening_level cefr_level,
    reading_level cefr_level,
    speaking_level cefr_level,
    writing_level cefr_level,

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

-- Learning sessions
CREATE TABLE learning_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,

    -- Session info
    session_type session_type NOT NULL,
    language language_code NOT NULL,
    level_at_time cefr_level,

    -- Timing
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_minutes INTEGER,
    planned_duration_minutes INTEGER,

    -- Session content
    topic VARCHAR(255),
    lesson_category lesson_type,
    activities JSONB DEFAULT '[]',

    -- Progress data
    srs_items_reviewed INTEGER DEFAULT 0,
    srs_items_new INTEGER DEFAULT 0,
    srs_items_correct INTEGER DEFAULT 0,

    -- Quality metrics
    learner_satisfaction INTEGER CHECK (learner_satisfaction BETWEEN 1 AND 5),
    perceived_difficulty INTEGER CHECK (perceived_difficulty BETWEEN 1 AND 5),
    completion_status completion_status DEFAULT 'in_progress',

    -- Error tracking
    errors_encountered JSONB DEFAULT '[]',
    errors_corrected INTEGER DEFAULT 0,

    -- Affective filter
    affective_filter_state affective_state,
    interventions_applied JSONB DEFAULT '[]',

    -- Metadata
    metadata JSONB DEFAULT '{}',

    CONSTRAINT end_after_started CHECK (ended_at IS NULL OR ended_at >= started_at)
);

CREATE INDEX idx_sessions_learner_date ON learning_sessions(learner_id, started_at DESC);
CREATE INDEX idx_sessions_type ON learning_sessions(session_type);
CREATE INDEX idx_sessions_language ON learning_sessions(language);
CREATE INDEX idx_sessions_completion ON learning_sessions(completion_status);

-- SRS items
CREATE TABLE srs_items (
    item_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    language language_code NOT NULL,

    -- Item identification
    item_category srs_item_type NOT NULL,
    item_content VARCHAR(1000) NOT NULL,
    translation TEXT NOT NULL,
    context_example TEXT,

    -- Categorization
    difficulty_band difficulty_band,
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
    item_state item_state DEFAULT 'active',
    suspended_reason TEXT,

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_srs_learner_next_review ON srs_items(learner_id, next_review_at) WHERE item_state = 'active';
CREATE INDEX idx_srs_profile_type ON srs_items(profile_id, item_category) WHERE item_state = 'active';
CREATE INDEX idx_srs_language ON srs_items(language, item_state);
CREATE INDEX idx_srs_success_rate ON srs_items(success_rate) WHERE item_state = 'active' AND total_reviews >= 5;

-- SRS review history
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

-- Progress metrics
CREATE TABLE progress_metrics (
    metric_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    session_id UUID REFERENCES learning_sessions(session_id) ON DELETE SET NULL,

    -- Metric identification
    metric_category metric_type NOT NULL,

    -- Metric data
    metric_value DECIMAL(10,4) NOT NULL,
    metric_unit VARCHAR(50),
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Context
    metric_context JSONB,
    comparison_baseline DECIMAL(10,4),
    comparison_target DECIMAL(10,4),

    -- Trend analysis
    trend_direction trend_direction,
    trend_significance trend_significance,

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_metrics_learner_type_date ON progress_metrics(learner_id, metric_category, recorded_at DESC);
CREATE INDEX idx_metrics_profile_type_date ON progress_metrics(profile_id, metric_category, recorded_at DESC);
CREATE INDEX idx_metrics_session ON progress_metrics(session_id);

-- Error patterns
CREATE TABLE error_patterns (
    pattern_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    learner_id UUID NOT NULL REFERENCES learners(learner_id) ON DELETE CASCADE,
    profile_id UUID NOT NULL REFERENCES learner_profiles(profile_id) ON DELETE CASCADE,
    language language_code NOT NULL,

    -- Pattern identification
    error_category error_category NOT NULL,
    pattern_description TEXT NOT NULL,
    pattern_category VARCHAR(100),

    -- Tracking
    first_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    observation_count INTEGER DEFAULT 1,

    -- Severity
    severity error_severity NOT NULL DEFAULT 'local',
    impact_level VARCHAR(20) DEFAULT 'moderate' CHECK (impact_level IN ('low', 'moderate', 'high', 'critical')),

    -- Status
    pattern_status pattern_status DEFAULT 'active',
    resolution_strategy TEXT,

    -- Interference analysis
    l1_interference BOOLEAN DEFAULT false,
    l1_source language_code,
    contrastive_notes TEXT,

    -- Intervention tracking
    interventions_attempted JSONB DEFAULT '[]',
    intervention_success JSONB,

    -- Metadata
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_error_patterns_learner_status ON error_patterns(learner_id, pattern_status, last_observed_at DESC);
CREATE INDEX idx_error_patterns_category ON error_patterns(error_category, pattern_status);
CREATE INDEX idx_error_patterns_severity ON error_patterns(severity, pattern_status);

COMMIT;
