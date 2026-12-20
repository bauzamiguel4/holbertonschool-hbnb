# Detailed Class Diagram - Business Logic Layer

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
        +class_Reviews
        +str title
        +str description
        +float price
        +float latitude
        +float longitude
    }
    class Review {
        +UUID place_id
        +UUID user_id
        +extra rating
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
    Place "0..*" o-- "0..*" Amenities : includes 
``
