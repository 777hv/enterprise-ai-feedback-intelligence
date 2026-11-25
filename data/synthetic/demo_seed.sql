BEGIN;

INSERT INTO organizations (name)
SELECT demo.name
FROM (VALUES ('Feedback Demo A'), ('Feedback Demo B')) AS demo(name)
WHERE NOT EXISTS (
    SELECT 1 FROM organizations WHERE name = demo.name
);

INSERT INTO users (email)
VALUES ('demo-analyst@example.test')
ON CONFLICT (email) DO NOTHING;

INSERT INTO memberships (organization_id, user_id, role)
SELECT organizations.id, users.id, 'analyst'
FROM organizations
CROSS JOIN users
WHERE organizations.name = 'Feedback Demo A'
  AND users.email = 'demo-analyst@example.test'
ON CONFLICT (organization_id, user_id) DO NOTHING;

COMMIT;

SELECT id, name
FROM organizations
WHERE name IN ('Feedback Demo A', 'Feedback Demo B')
ORDER BY name;
