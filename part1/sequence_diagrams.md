# Sequence Diagrams for API Calls - HBnB Evolution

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
