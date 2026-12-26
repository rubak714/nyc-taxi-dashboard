# 🧩 Architecture

## From the raw files to the page

```mermaid
flowchart LR
  subgraph once["Run once, or when new months arrive"]
    A[(12 raw files)] --> B[taxi/build.py]
    Z[(zone names)] --> B
    S[(zone shapes)] --> T[taxi/shapes.py]
    B --> C[(trips, daily, cleaning, zones)]
    T --> G[(zones.geojson)]
  end
  subgraph page["Every click"]
    C --> Q[taxi/queries.py]
    Q --> H[taxi/charts.py]
    G --> H
    H --> P[app.py]
    P -- filters --> Q
  end
  classDef file fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef code fill:#FCE7F3,stroke:#BE185D,color:#111827
  class A,Z,S,C,G file
  class B,T,Q,H,P code
```

The left part needs the raw files. The right part needs only the 6 MB in `data/summary`, which are in
the repository.

## The life of one row

```mermaid
flowchart TD
  R[One raw row] --> M{Pickup in the month of the file?}
  M -- no --> X[Removed and counted]
  M -- yes --> F{Refund or correction?}
  F -- yes --> X
  F -- no --> D{Drop-off before pickup, or longer than 6 hours?}
  D -- yes --> X
  D -- no --> S{No distance and no sign of driving?}
  S -- yes --> X
  S -- no --> V{Faster than 80 mph?}
  V -- yes --> X
  V -- no --> K[Counts as a pickup]
  K --> P{Is each of fare, distance and duration reliable?}
  P -- yes --> G[Counts in the averages]
  P -- no --> I[Left out of that one average]
  classDef ask fill:#EDE9FE,stroke:#6D28D9,color:#111827
  classDef bad fill:#FEE2E2,stroke:#B91C1C,color:#111827
  classDef good fill:#DCFCE7,stroke:#15803D,color:#111827
  class R,M,F,D,S,V,P ask
  class X bad
  class K,G,I good
```

## What happens after a click

```mermaid
sequenceDiagram
  participant V as Visitor
  participant A as app.py
  participant Q as queries.py
  participant D as DuckDB in memory
  V->>A: chooses Saturday and Sunday
  A->>Q: the same filters for every chart
  Q->>D: SQL with the filters as parameters
  D-->>Q: totals
  Q-->>A: totals divided by the number of chosen days
  A-->>V: new charts
```

The summary is loaded into memory once, when the first visitor opens the page.
