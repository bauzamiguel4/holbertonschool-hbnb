# HBnB Part 3 Entity-Relationship Diagram

```mermaid
erDiagram
    USERS {
        varchar(36) id PK
        varchar(50) first_name
        varchar(50) last_name
        varchar(120) email UK
        varchar(128) password
        boolean is_admin
        datetime created_at
        datetime updated_at
    }

    PLACES {
        varchar(36) id PK
        varchar(100) title
        varchar(1024) description
        float price
        float latitude
        float longitude
        varchar(36) owner_id FK
        datetime created_at
        datetime updated_at
    }

    REVIEWS {
        varchar(36) id PK
        varchar(1024) text
        int rating
        varchar(36) place_id FK
        varchar(36) user_id FK
        datetime created_at
        datetime updated_at
    }

    AMENITIES {
        varchar(36) id PK
        varchar(50) name UK
        varchar(255) description
        datetime created_at
        datetime updated_at
    }

    PLACE_AMENITY {
        varchar(36) place_id PK,FK
        varchar(36) amenity_id PK,FK
    }

    USERS ||--o{ PLACES : owns
    USERS ||--o{ REVIEWS : writes
    PLACES ||--o{ REVIEWS : receives
    PLACES ||--o{ PLACE_AMENITY : has
    AMENITIES ||--o{ PLACE_AMENITY : included_in
```
