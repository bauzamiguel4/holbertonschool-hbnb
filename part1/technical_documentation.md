# HBnB Evolution - Technical Documentation (Part 1)

## 1. Introduction
Blueprint for the HBnB Evolution layered architecture (Presentation, Business Logic via HBnBFacade, and Persistence) covering User, Place, Review, and Amenity entities and core API flows.

## 2. High-Level Architecture
```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer (Services & API)"]
        API["REST API Endpoints"]
        Services["Request Validation & Serialization"]
        API --> Services
    end
    subgraph Facade["Facade Pattern"]
        HBnBFacade["HBnBFacade"]
    end
    subgraph Business["Business Logic Layer (Models)"]
        BaseEntity["BaseEntity (id, created_at, updated_at)"]
        User["User"]
        Place["Place"]
        Review["Review"]
        Amenity["Amenity"]
        BaseEntity --- User
        BaseEntity --- Place
        BaseEntity --- Review
        BaseEntity --- Amenity
    end
    subgraph Persistence["Persistence Layer (Repositories & DB)"]
        Repo["Repository Interface"]
        DB[("Database (Part 3)")]
        Repo --> DB
    end
    Services --> HBnBFacade
    HBnBFacade --> Business
    HBnBFacade --> Repo
```

## 3. Business Logic Layer
```mermaid
classDiagram
    class BaseEntity {
        <<abstract>>
        +UUID id
        +datetime created_at
        +datetime updated_at
    }
    class User {
        +str first_name
        +str last_name
        +str email
        +bool is_admin
        +register() void
        +update_profile() void
    }
    class Place {
        +UUID owner_id
        +str title
        +str description
        +float price
        +float latitude
        +float longitude
    }
    class Review {
        +UUID place_id
        +UUID user_id
        +int rating
        +str comment
    }
    class Amenity {
        +str name
        +str description
    }
    BaseEntity <|-- User
    BaseEntity <|-- Place
    BaseEntity <|-- Review
    BaseEntity <|-- Amenity
    User "1" --> "0..*" Place : owns
    User "1" --> "0..*" Review : authors
    Place "1" *-- "0..*" Review : contains
    Place "0..*" o-- "0..*" Amenity : includes
```

## 4. API Interaction Flow

### 4.1 User Registration
```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant API as Presentation Layer
    participant Facade as HBnBFacade
    participant User as Business Logic (User)
    participant Repo as Persistence Layer

    Client->>API: POST /users
    API->>Facade: register_user(data)
    Facade->>Repo: get_by_email(email)
    Repo-->>Facade: None
    Facade->>User: create User
    Facade->>Repo: add(user)
    Repo-->>Facade: saved user
    Facade-->>API: user DTO
    API-->>Client: 201 Created
```

### 4.2 Place Creation
```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant API as Presentation Layer
    participant Facade as HBnBFacade
    participant Place as Business Logic (Place)
    participant Repo as Persistence Layer

    Client->>API: POST /places
    API->>Facade: create_place(data)
    Facade->>Repo: get_user(owner_id)
    Repo-->>Facade: owner
    Facade->>Place: create & validate Place
    Facade->>Repo: add(place)
    Repo-->>Facade: saved place
    Facade-->>API: place DTO
    API-->>Client: 201 Created
```

### 4.3 Review Submission
```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant API as Presentation Layer
    participant Facade as HBnBFacade
    participant Review as Business Logic (Review)
    participant Repo as Persistence Layer

    Client->>API: POST /reviews
    API->>Facade: create_review(data)
    Facade->>Repo: get_place(place_id)
    Facade->>Repo: get_user(user_id)
    Facade->>Review: create & validate Review
    Facade->>Repo: add(review)
    Repo-->>Facade: saved review
    Facade-->>API: review DTO
    API-->>Client: 201 Created
```

### 4.4 Fetching a List of Places
```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant API as Presentation Layer
    participant Facade as HBnBFacade
    participant Repo as Persistence Layer

    Client->>API: GET /places
    API->>Facade: list_places(filters)
    Facade->>Repo: query_places(filters)
    Repo-->>Facade: places
    Facade-->>API: place DTOs
    API-->>Client: 200 OK
```
