CREATE TABLE password_credentials(
    identity text PRIMARY KEY REFERENCES identities,
    password_hash text NOT NULL
);
-- Fixed buckets bound storage, including attempts for nonexistent identities.
-- -1 is the global budget; 0..255 are hash buckets shared by login names.
CREATE TABLE login_limits(
    bucket smallint PRIMARY KEY CHECK(bucket BETWEEN -1 AND 255),
    window_start timestamptz NOT NULL DEFAULT clock_timestamp(),
    attempts integer NOT NULL DEFAULT 0 CHECK(attempts >= 0)
);
INSERT INTO login_limits(bucket) SELECT generate_series(-1,255);
INSERT INTO ec_migrations VALUES(4);
