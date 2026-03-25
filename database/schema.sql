-- CareerSense AI Database Schema
-- PostgreSQL

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Roles
CREATE TABLE IF NOT EXISTS roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
INSERT INTO roles (name) VALUES ('student'), ('institution'), ('admin') ON CONFLICT DO NOTHING;

-- Users
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(512) NOT NULL,
    role_id INTEGER REFERENCES roles(id) DEFAULT 1,
    institution_id UUID,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Institutions
CREATE TABLE IF NOT EXISTS institutions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    admin_id UUID REFERENCES users(id),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Domains
CREATE TABLE IF NOT EXISTS domains (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
INSERT INTO domains (name, description, icon) VALUES
    ('AI/ML', 'Artificial Intelligence & Machine Learning', 'bi-cpu'),
    ('Web Development', 'Frontend, Backend & Full Stack', 'bi-browser-chrome'),
    ('Data Science', 'Data Analysis & Visualization', 'bi-bar-chart'),
    ('Cybersecurity', 'Security, Ethical Hacking & Defense', 'bi-shield-lock'),
    ('Cloud Computing', 'AWS, GCP, Azure & DevOps', 'bi-cloud'),
    ('Mobile Development', 'iOS, Android & Cross Platform', 'bi-phone'),
    ('Blockchain', 'Smart Contracts & DeFi', 'bi-link-45deg'),
    ('Game Development', 'Unity, Unreal & Game Design', 'bi-controller')
ON CONFLICT DO NOTHING;

-- Skills
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    domain_id INTEGER REFERENCES domains(id),
    level VARCHAR(20) DEFAULT 'beginner',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Questions
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    domain_id INTEGER REFERENCES domains(id),
    skill_id INTEGER REFERENCES skills(id),
    question_text TEXT NOT NULL,
    options JSONB,
    correct_answer VARCHAR(255),
    difficulty VARCHAR(20) DEFAULT 'medium',
    points INTEGER DEFAULT 10,
    created_at TIMESTAMP DEFAULT NOW()
);

-- User Skills
CREATE TABLE IF NOT EXISTS user_skills (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES skills(id),
    proficiency INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, skill_id)
);

-- User Domain Selection
CREATE TABLE IF NOT EXISTS user_domains (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    domain_id INTEGER REFERENCES domains(id),
    selected_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, domain_id)
);

-- Confidence Records
CREATE TABLE IF NOT EXISTS confidence (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    domain_id INTEGER REFERENCES domains(id),
    self_rating INTEGER CHECK (self_rating BETWEEN 1 AND 10),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Assessment Scores
CREATE TABLE IF NOT EXISTS scores (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    domain_id INTEGER REFERENCES domains(id),
    score FLOAT,
    total_questions INTEGER,
    correct_answers INTEGER,
    answers JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Recommendations
CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(100),
    probability FLOAT,
    reasoning JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Skill Gaps
CREATE TABLE IF NOT EXISTS skill_gap (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    domain_id INTEGER REFERENCES domains(id),
    missing_skills JSONB,
    weak_skills JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Roadmaps
CREATE TABLE IF NOT EXISTS roadmap (
    id SERIAL PRIMARY KEY,
    role VARCHAR(100) UNIQUE NOT NULL,
    domain_id INTEGER REFERENCES domains(id),
    steps JSONB,
    resources JSONB,
    duration_weeks INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Progress
CREATE TABLE IF NOT EXISTS progress (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    roadmap_id INTEGER REFERENCES roadmap(id),
    completed_steps JSONB DEFAULT '[]',
    completion_pct FLOAT DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Post Learning Test
CREATE TABLE IF NOT EXISTS post_tests (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    domain_id INTEGER REFERENCES domains(id),
    score FLOAT,
    improvement FLOAT,
    answers JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Chat Messages
CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20),
    content TEXT,
    extracted_data JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Campaigns
CREATE TABLE IF NOT EXISTS campaigns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_id UUID REFERENCES institutions(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    domain_id INTEGER REFERENCES domains(id),
    target_role VARCHAR(100),
    start_date DATE,
    end_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Campaign Enrollments
CREATE TABLE IF NOT EXISTS campaign_enrollments (
    id SERIAL PRIMARY KEY,
    campaign_id UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    enrolled_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(campaign_id, user_id)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_scores_user ON scores(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_messages(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_campaigns_institution ON campaigns(institution_id);
