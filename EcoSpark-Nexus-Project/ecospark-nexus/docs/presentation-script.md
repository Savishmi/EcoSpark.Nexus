# EcoSpark Nexus — 10-minute demonstration plan and script

## Run of show

| Time | Segment | Demonstration |
|---|---|---|
| 0:00–0:45 | Opening | Introduce EcoSpark Innovations and the resource-management problem. |
| 0:45–1:45 | Problem and solution | Explain fragmented equipment records, shared files and accountability. |
| 1:45–3:00 | Sign-in and architecture | Sign in; explain React, FastAPI, SQLAlchemy, SQLite and JWT roles. |
| 3:00–4:30 | Dashboard | Point out database-derived equipment, availability, assignment, maintenance and document counts. |
| 4:30–6:00 | Inventory | Add a sample asset, search the register and explain assignment/return API workflow. |
| 6:00–7:15 | Documents | Upload a permitted sample PDF, show metadata, star it and download it. |
| 7:15–8:00 | Team and activity | Show staff roles and the activity timeline. |
| 8:00–9:00 | Security and engineering | Explain password hashing, token expiry, server-side role checks and upload limits. |
| 9:00–10:00 | Impact and roadmap | Summarize value, demonstrate known limitations honestly and outline next development steps. |

## Spoken script

**Opening**  
Good morning. We are presenting EcoSpark Nexus, an internal resource-management platform designed for EcoSpark Innovations. Its central idea is simple: an organization should be able to understand what it owns, where those resources are, who is responsible for them and which shared documents support its work.

**Problem**  
When equipment registers, borrowing records and company documents are scattered across separate tools, staff spend time searching for information. Availability can be unclear, returns can be delayed and there may be no convenient activity history. EcoSpark Nexus brings these essential workflows into one workspace.

**Solution and architecture**  
The application has a React interface and a Python FastAPI backend. The backend exposes REST endpoints, validates incoming data and uses SQLAlchemy to store records in a relational database. The local prototype uses SQLite, while its database configuration can be changed for a PostgreSQL deployment. Authentication uses signed tokens, and passwords are stored as hashes rather than plain text.

**Dashboard**  
After signing in, the dashboard presents live counts from the database: total equipment, available assets, assigned assets, equipment under maintenance and documents. It also highlights overdue returns and recent activity. These are calculated from application records rather than hard-coded sample totals.

**Inventory**  
The inventory module provides a searchable register with asset names, tags, categories, status, location and condition. An authorized manager can add a new asset. The backend also supports assignment and return operations, with role checks and activity records. In this prototype, some of those advanced actions are exposed through the API and are identified as future interface work rather than being presented as completed buttons.

**Documents**  
The document library supports authenticated uploads, metadata, starring and downloads. File extensions are checked against an allowlist and uploads have a configurable size limit. For a production environment, signature inspection, malware scanning and private object storage should be added.

**People and traceability**  
The team view displays active workspace members and their roles. The activity feed records important actions such as equipment creation, updates, assignment, returns and document operations. This gives the organization a useful starting point for operational traceability.

**Security and next steps**  
EcoSpark Nexus includes password hashing, token expiry, protected endpoints and server-side role checks. The current version is a prototype baseline, not a certified production system. The next milestones are full interface workflows for assignment and editing, folder management, QR asset identification, report exports, stronger file scanning, automated reminders, database migrations and expanded testing.

**Closing**  
EcoSpark Nexus demonstrates how thoughtful software can make everyday resources easier to manage. By improving visibility, accountability and access to shared knowledge, it helps teams spend less time searching and more time creating sustainable impact. Thank you.

## Recording checklist

- Record the actual running application, not static mockups.
- Use fictional demo staff and sample non-confidential files only.
- Hide credentials, `.env` values, tokens and personal information.
- Show the API docs only when explaining architecture; do not expose them on a public deployment.
- State prototype limitations clearly; do not claim unimplemented functions are complete.
