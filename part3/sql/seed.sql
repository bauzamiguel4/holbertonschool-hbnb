PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO users (
    id,
    first_name,
    last_name,
    email,
    password,
    is_admin,
    created_at,
    updated_at
) VALUES (
    '36c9050e-ddd3-4c3b-9731-9f487208bbc1',
    'Admin',
    'HBnB',
    'admin@hbnb.io',
    '$2b$12$TaYXJVwbgrnXseHFtQHx7OhlONtI6IhSKgYf00XmxhcuRWtEsXy3m',
    1,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO amenities (id, name, description, created_at, updated_at) VALUES
    ('11111111-1111-4111-8111-111111111101', 'Wi-Fi', 'High-speed wireless internet access', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('11111111-1111-4111-8111-111111111102', 'Air Conditioning', 'Climate control throughout the unit', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('11111111-1111-4111-8111-111111111103', 'Swimming Pool', 'Shared or private pool access', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('11111111-1111-4111-8111-111111111104', 'Parking', 'On-site or designated guest parking', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('11111111-1111-4111-8111-111111111105', 'Kitchen', 'Equipped cooking appliances and cookware', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
