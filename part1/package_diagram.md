# High-Level Package Diagram - HBnB Evolution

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

## Explanatory Notes

- **Presentation Layer**: Exposes API endpoints and handles request/response validation.
- **Facade Pattern**: Provides a single entry point between presentation and lower layers.
- **Business Logic Layer**: Holds User, Place, Review, and Amenity entities and rules.
- **Persistence Layer**: Abstracts storage and database operations for Part 3.
