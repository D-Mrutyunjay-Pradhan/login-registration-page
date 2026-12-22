-- Run as postgres against the maintenance database (postgres).
-- The application uses PostgreSQL on localhost:5432.
SELECT 'CREATE DATABASE login_registration_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'login_registration_db')\gexec

\connect login_registration_db

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);
