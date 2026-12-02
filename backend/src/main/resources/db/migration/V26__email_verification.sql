ALTER TABLE users
    ADD COLUMN activation_expires_at DATETIME NULL,
    ADD COLUMN activation_sent_at DATETIME NULL,
    ADD UNIQUE KEY uk_users_activation_token (activation_token);
