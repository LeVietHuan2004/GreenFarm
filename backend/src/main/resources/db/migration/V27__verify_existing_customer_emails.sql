ALTER TABLE users ADD COLUMN email_verified_at DATETIME NULL;

-- Preserve accounts verified after V26 was applied separately.
UPDATE users u
JOIN roles r ON r.id = u.role_id
SET u.email_verified_at = COALESCE(u.updated_at, CURRENT_TIMESTAMP)
WHERE LOWER(r.name) = 'customer'
  AND u.status = 'active'
  AND u.activation_sent_at IS NOT NULL
  AND u.activation_token IS NULL;

-- Legacy customer accounts never went through email verification.
UPDATE users u
JOIN roles r ON r.id = u.role_id
SET u.status = 'pending',
    u.credential_version = u.credential_version + 1
WHERE LOWER(r.name) = 'customer'
  AND u.status = 'active'
  AND u.email_verified_at IS NULL;

UPDATE refresh_tokens rt
JOIN users u ON u.id = rt.user_id
JOIN roles r ON r.id = u.role_id
SET rt.revoked_at = CURRENT_TIMESTAMP
WHERE LOWER(r.name) = 'customer'
  AND u.status = 'pending'
  AND u.email_verified_at IS NULL
  AND rt.revoked_at IS NULL;
