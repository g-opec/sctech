# Arquitetura e Fluxo de Dados

Este diagrama foi gerado automaticamente a partir do mapeamento de tabelas e dependências.

```mermaid
flowchart LR
    classDef fato fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c;
    classDef dimensao fill:#e3f2fd,stroke:#1565c0,stroke-width:1.5px,color:#0d47a1;

    subgraph DIMENSOES [Dimensões]
        COUNTRIES[("COUNTRIES<br/>(DIMENSÃO)")]:::dimensao
        DEPARTMENTS[("DEPARTMENTS<br/>(DIMENSÃO)")]:::dimensao
        JOBS[("JOBS<br/>(DIMENSÃO)")]:::dimensao
        LOCATIONS[("LOCATIONS<br/>(DIMENSÃO)")]:::dimensao
        REGIONS[("REGIONS<br/>(DIMENSÃO)")]:::dimensao
    end

    subgraph FATOS [Tabelas Fato]
        EMPLOYEES{"EMPLOYEES<br/>(FATO)"}:::fato
        JOB_HISTORY{"JOB_HISTORY<br/>(FATO)"}:::fato
    end


    COUNTRIES -->|"COUNTRY_ID"| LOCATIONS
    DEPARTMENTS -->|"DEPARTMENT_ID"| EMPLOYEES
    DEPARTMENTS -->|"DEPARTMENT_ID"| JOB_HISTORY
    JOBS -->|"JOB_ID"| EMPLOYEES
    JOBS -->|"JOB_ID"| JOB_HISTORY
    LOCATIONS -->|"LOCATION_ID"| DEPARTMENTS
    REGIONS -->|"REGION_ID"| COUNTRIES
    EMPLOYEES -->|"EMPLOYEE_ID"| JOB_HISTORY
```
