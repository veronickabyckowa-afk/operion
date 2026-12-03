# Product requirements and acceptance criteria

## Problem statement

The fictional supplier needs a common operations workspace to reduce fragmented spreadsheets and make exceptions visible. The user roles are conceptual: procurement, operations, quality, finance and AI reviewer; access control is outside the demo scope.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-01 | Inventory visibility | Seeded shortages and valuation appear in overview |
| FR-02 | ERP exchange | Invalid or duplicate input fails without partial writes; valid SKU upserts |
| FR-03 | Work order management | Create and change status; unknown ID returns 404 |
| FR-04 | Demand forecast | Seven nonnegative values, MAE and seasonal comparator reported |
| FR-05 | Quality checks | Dial read from pixels; tolerance decision and history saved |
| FR-06 | Knowledge retrieval | Return relevant source IDs; abstain for unrelated text |
| FR-07 | AI evaluation | Score stored with question and reference; human review required |
| FR-08 | Export | CSV includes stock quantities and prices |
| FR-09 | Traceability | Mutations recorded in audit table |

## Non-functional requirements

Local startup without proprietary credentials; parameterized SQL; validated inputs; documented limitations; repeatable seed data; responsive UI; tests runnable in CI.

## Delivery scope

Release 1: integrated local demonstration. Potential follow-on scope: authentication, role-specific dashboards, document upload, multilingual retrieval, robust camera input, production ERP contract tests, and deployment. These are not implemented claims.
