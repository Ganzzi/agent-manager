-- Agent Manager Database Schema
-- Version: 0.1.0
-- Description: Initial schema for agents and dependencies tables

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- AGENTS TABLE
-- ============================================================================
-- Stores AI agent configurations with provider settings
CREATE TABLE IF NOT EXISTS agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org VARCHAR(255) NOT NULL DEFAULT 'default',
    name VARCHAR(255) NOT NULL,
    system_prompt TEXT NOT NULL,
    tools TEXT[] NOT NULL DEFAULT '{}',
    config JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

-- Ensure unique agent names per organization
CONSTRAINT unique_agent_name_per_org UNIQUE (org, name) );

-- Indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_agents_org ON agents (org);

CREATE INDEX IF NOT EXISTS idx_agents_name ON agents (name);

CREATE INDEX IF NOT EXISTS idx_agents_config ON agents USING GIN (config);

CREATE INDEX IF NOT EXISTS idx_agents_created_at ON agents (created_at DESC);

-- Comments for documentation
COMMENT ON TABLE agents IS 'Stores AI agent configurations with LLM provider settings';

COMMENT ON COLUMN agents.id IS 'Unique agent identifier (UUID)';

COMMENT ON COLUMN agents.org IS 'Organization/tenant identifier for multi-tenancy';

COMMENT ON COLUMN agents.name IS 'Human-readable agent name (unique per org)';

COMMENT ON COLUMN agents.system_prompt IS 'System prompt that defines agent behavior';

COMMENT ON COLUMN agents.tools IS 'Array of tool names available to the agent';

COMMENT ON COLUMN agents.config IS 'JSONB configuration: provider, model_name, settings, api_key_env_var, base_url';

COMMENT ON COLUMN agents.created_at IS 'Timestamp when agent was created';

COMMENT ON COLUMN agents.updated_at IS 'Timestamp when agent was last updated';

-- ============================================================================
-- DEPENDENCIES TABLE
-- ============================================================================
-- Stores text-based dependencies that agents can access
CREATE TABLE IF NOT EXISTS dependencies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org VARCHAR(255) NOT NULL DEFAULT 'default',
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('task', 'checklist', 'data', 'template', 'workflow')),
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

-- Ensure unique dependency (name + type) per organization
CONSTRAINT unique_dependency_name_type_per_org UNIQUE (org, name, type)
);

-- Indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_dependencies_org ON dependencies (org);

CREATE INDEX IF NOT EXISTS idx_dependencies_type ON dependencies(type);

CREATE INDEX IF NOT EXISTS idx_dependencies_name ON dependencies (name);

CREATE INDEX IF NOT EXISTS idx_dependencies_metadata ON dependencies USING GIN (metadata);

CREATE INDEX IF NOT EXISTS idx_dependencies_org_name_type ON dependencies(org, name, type);

CREATE INDEX IF NOT EXISTS idx_dependencies_created_at ON dependencies (created_at DESC);

-- Comments for documentation
COMMENT ON TABLE dependencies IS 'Stores text-based dependencies (tasks, checklists, templates, workflows)';

COMMENT ON COLUMN dependencies.id IS 'Unique dependency identifier (UUID)';

COMMENT ON COLUMN dependencies.org IS 'Organization/tenant identifier for multi-tenancy';

COMMENT ON COLUMN dependencies.name IS 'Human-readable dependency name';

COMMENT ON COLUMN dependencies.type IS 'Dependency type: task, checklist, data, template, or workflow';

COMMENT ON COLUMN dependencies.content IS 'Text content of the dependency';

COMMENT ON COLUMN dependencies.metadata IS 'Additional metadata as JSONB';

COMMENT ON COLUMN dependencies.created_at IS 'Timestamp when dependency was created';

COMMENT ON COLUMN dependencies.updated_at IS 'Timestamp when dependency was last updated';

-- ============================================================================
-- TRIGGER FUNCTIONS
-- ============================================================================
-- Automatically update the updated_at timestamp

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to agents table
DROP TRIGGER IF EXISTS update_agents_updated_at ON agents;

CREATE TRIGGER update_agents_updated_at
    BEFORE UPDATE ON agents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Apply trigger to dependencies table
DROP TRIGGER IF EXISTS update_dependencies_updated_at ON dependencies;

CREATE TRIGGER update_dependencies_updated_at
    BEFORE UPDATE ON dependencies
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- EXAMPLE AGENT CONFIG STRUCTURE (for reference)
-- ============================================================================
-- {
--   "provider": "openai",
--   "model_name": "gpt-4",
--   "settings": {
--     "temperature": 0.7,
--     "max_tokens": 2000
--   },
--   "api_key_env_var": "OPENAI_API_KEY",
--   "base_url": null
-- }

-- ============================================================================
-- SAMPLE DATA (optional - uncomment to insert)
-- ============================================================================

-- INSERT INTO agents (name, org, system_prompt, tools, config) VALUES
-- (
--     'assistant',
--     'default',
--     'You are a helpful AI assistant.',
--     ARRAY['load_dependency'],
--     '{"provider": "openai", "model_name": "gpt-4", "settings": {"temperature": 0.7}, "api_key_env_var": "OPENAI_API_KEY", "base_url": null}'::jsonb
-- );

-- INSERT INTO dependencies (name, org, type, content, metadata) VALUES
-- (
--     'user-guide',
--     'default',
--     'data',
--     '# User Guide\n\nWelcome to Agent Manager!\n\n## Getting Started\n\n...',
--     '{"version": "1.0", "author": "system"}'::jsonb
-- );

-- ============================================================================
-- GRANTS (adjust based on your security requirements)
-- ============================================================================
-- Example: Grant permissions to a specific user
-- GRANT SELECT, INSERT, UPDATE, DELETE ON agents TO agent_manager_user;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON dependencies TO agent_manager_user;