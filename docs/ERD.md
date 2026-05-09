# ERD - CRM-Base

```mermaid
erDiagram
    Employee ||--o{ Contractor : owns
    Contractor ||--o{ ContactPerson : has
    Contractor ||--o{ Lead : has
    ContactPerson ||--o{ Lead : primaryContact
    LeadStatus ||--o{ Lead : status
    Lead ||--|| SalesOpportunity : convertsTo
    Employee ||--o{ SalesOpportunity : owns
    Contractor ||--o{ Offer : receives
    SalesOpportunity ||--o{ Offer : basis
    Offer ||--o{ OfferItem : contains
    Product ||--o{ OfferItem : soldAs
    Contractor ||--o{ SalesOrder : places
    Offer ||--o{ SalesOrder : source
    OrderStatus ||--o{ SalesOrder : state
    SalesOrder ||--o{ SalesOrderItem : contains
    Product ||--o{ SalesOrderItem : soldAs
    SalesOrder ||--o{ Payment : settledBy
    Employee ||--o{ Activity : logs
    ActivityType ||--o{ Activity : type
    Lead ||--o{ LeadStatusHistory : statusChanges
    Offer ||--o{ OfferRevisionHistory : revisionChanges
```

## Założenia relacyjne
- Spójność modelu opiera się o PK/FK oraz ograniczenia `UNIQUE` i `CHECK`.
- Słowniki są ograniczone do trzech tabel: `lead_status`, `order_status`, `activity_type`.
- Historia zmian jest utrwalana tabelami historii i triggerami.
