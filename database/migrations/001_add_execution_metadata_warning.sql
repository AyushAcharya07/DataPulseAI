ALTER TABLE pipeline_executions
ADD COLUMN IF NOT EXISTS metadata_warning JSONB;
