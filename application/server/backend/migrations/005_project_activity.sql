-- Home-page organization only: this flag does not authorize or pause executions.
ALTER TABLE projects ADD COLUMN active boolean NOT NULL DEFAULT true;
INSERT INTO ec_migrations VALUES(5);
