# OpenTrace: Software Architecture

## 1. Purpose

This document defines the software architecture, technology
stack, application components, and principal design decisions
for the OpenTrace MVP.

The architecture prioritizes maintainability, testability,
reproducibility, and manageable implementation complexity.

## 2. Architectural Approach

OpenTrace adopts a layered modular monolithic architecture.

The application is organized into distinct modules with
clearly defined responsibilities and deployed as a single
application.

Application logic, external integrations, data persistence,
and presentation are separated to support independent testing,
maintenance, and future extensions.

Asynchronous processing is used for external HTTP requests
to support efficient handling of network-dependent operations.

## 3. Application Components

| Component | Responsibility |
|---|---|
| Presentation | User interaction and visualization of results |
| API | HTTP request handling, routing, and response serialization |
| Schemas | Data structure definition and validation |
| Services | Application logic and coordination of retrieval operations |
| Integrations | Communication with external information providers |
| Manuscript processing | XML parsing and PDF text extraction |
| Evidence processing | Identification, consolidation, and classification of evidence |
| Database models | Definition of relational data structures and relationships |
| Repositories | Database queries and persistence operations |
| Caching | Evaluation of record freshness and refresh requirements |
| Configuration | Environment-specific settings and operational limits |

External information providers are isolated within dedicated
integration modules to minimize dependencies between provider
implementations and application logic.

Database operations are separated from application services
to support independent testing and future changes to the
persistence mechanism.

## 4. Technology Stack

| Technology | Purpose | Rationale |
|---|---|---|
| Python 3.13 | Application development | Existing expertise and research software ecosystem |
| FastAPI | REST API | Typed interfaces and automatic API documentation |
| Uvicorn | Application server | ASGI application execution |
| Pydantic | Data validation | Structured and validated application models |
| HTTPX | HTTP communication | Asynchronous request support |
| asyncio | Asynchronous processing | Coordination of network-dependent operations |
| defusedxml | XML processing | Protection against unsafe XML processing |
| pypdf | PDF processing | Demonstrated feasibility during experimentation |
| re | Rule-based text processing | Deterministic identification of statements and identifiers |
| SQLite | Relational storage | Lightweight local database with minimal administration |
| SQLAlchemy | Database interaction | Relational modeling and database abstraction |
| HTML | Frontend structure | Native browser support |
| CSS | Frontend styling | Responsive and accessible presentation |
| JavaScript | Frontend interaction | API communication and dynamic presentation |
| pytest | Automated testing | Unit and integration testing |
| unittest.mock | Dependency simulation | Reproducible testing of external integrations |
| Ruff | Code quality | Automated formatting and linting |
| mypy | Static type checking | Detection of inconsistent type usage |
| GitHub Actions | Continuous integration | Automated testing and quality checks |
| Docker | Containerization | Reproducible application execution |
| Docker Compose | Container configuration | Simplified execution and persistent storage |

## 5. Data Flow

### 5.1 Publication Retrieval

1. The user submits a DOI through the frontend.
2. The API receives and validates the request.
3. The application normalizes the DOI.
4. The application checks for existing database records.
5. The caching service evaluates record eligibility.
6. Eligible cached information is reused.
7. Missing or expired information is retrieved through
   the appropriate external integrations.
8. Retrieved publication metadata is validated and normalized.
9. Available manuscript content is retrieved and processed
   when required.
10. Application services identify and classify evidence.
11. Supported repositories are consulted when relevant
    identifiers are identified.
12. Metadata and evidence are consolidated.
13. Eligible information is stored or updated in the database.
14. The API returns a structured JSON response.
15. The frontend displays the publication profile and evidence.

Retrieval failures are handled independently where possible
to preserve successfully retrieved information.

### 5.2 Retrieval Flow Diagram

```mermaid
flowchart TD
    A[DOI submission] --> B[Validation and normalization]
    B --> C{Valid DOI?}
    C -->|No| D[Validation error]
    C -->|Yes| E[Database lookup]
    E --> F{Complete and fresh cache?}
    F -->|Yes| G[Return cached profile]
    F -->|No| H[Retrieve required metadata]
    H --> I[Inspect metadata and abstract]
    I --> J{XML available?}
    J -->|Yes| K[Retrieve and parse XML]
    J -->|No| L{PDF available?}
    K --> M{Usable text?}
    M -->|No| L
    M -->|Yes| N[Extract evidence]
    L -->|Yes| O[Retrieve and process PDF]
    L -->|No| P[Continue with available evidence]
    O --> N
    N --> Q[Consult relevant repositories]
    P --> Q
    Q --> R[Consolidate and classify evidence]
    R --> S[Update database]
    S --> T[Return publication profile]
    G --> U[Display results]
    T --> U
```

## 6. Data Management

### 6.1 Application Data Models

Pydantic schemas define the structure of incoming requests,
internal data representations, and outgoing responses.

The publication response contains two principal components:

- Publication metadata.
- Open science evidence.

Publication metadata includes:

- DOI.
- Title.
- Authors and available ORCIDs.
- Publication year.
- Abstract.
- Publication outlet.
- Publication type.
- Information source.

Open science evidence includes separate representations
of individual indicators, associated evidence, source
references, and retrieval limitations.

### 6.2 Relational Database Design

SQLite will provide persistent relational storage.
SQLAlchemy will manage database interactions and relationships.

The proposed relational data model includes:

| Entity | Purpose |
|---|---|
| Publications | Bibliographic metadata and normalized DOI identifiers |
| Authors | Author names and available persistent identifiers |
| Publication authors | Many-to-many relationships and author order |
| Indicators | Definitions of supported open science practices |
| Assessments | Publication-specific indicator classifications |
| Evidence | Supporting statements, identifiers, and source references |
| Retrieval records | Retrieval timestamps, source information, and cache eligibility |

Primary keys, foreign keys, and uniqueness constraints will
support data integrity and duplicate prevention.

Normalized DOIs will serve as unique publication identifiers.

Database operations involving multiple related records will
be performed within transactions.

### 6.3 Caching Strategy

The relational database will also serve as the persistent
application cache.

Cached metadata and evidence will be evaluated using
retrieval timestamps and a configurable expiration period.

The caching strategy will support:

- Reuse of eligible publication metadata.
- Reuse of previously extracted evidence.
- Identification of missing or expired information.
- Refreshing existing records.
- Prevention of redundant external requests.
- Preservation of previously successful evidence when
  refresh attempts fail.

Previously retrieved information presented following an
unsuccessful refresh will be identified as potentially outdated.

Incomplete retrieval results will remain distinguishable
from successfully completed assessments.

A separate distributed caching service is outside the scope
of the MVP.

### 6.4 Evidence Provenance

Stored evidence will retain applicable provenance information,
including:

- Information provider.
- Original source URL.
- Associated publication identifier.
- Retrieval timestamp.
- Evidence statement or relevant excerpt.
- Manuscript format.
- Manuscript version.
- Verification status.
- Retrieval limitations.

Evidence originating from different sources will remain
individually traceable.

### 6.5 Data Retention

Publication metadata and extracted evidence may be stored
persistently to support caching and reproducibility.

The following information will not be persistently stored:

- Complete manuscripts.
- Raw XML documents.
- Complete PDF files.
- User search histories.
- API credentials.

Manuscript content will be processed in memory and discarded
after evidence extraction.

## 7. External Integrations and Evidence Processing

### 7.1 External Information Providers

| Provider | Responsibility | Implementation status |
|---|---|---|
| OpenAlex API | Publication metadata, open access classification, preprints, and manuscript availability | Primary |
| OpenAlex Content API | XML and PDF manuscript retrieval | Primary |
| OSF API | Registration and associated research output verification | Conditional |
| Crossref | Supplementary bibliographic metadata | Deferred |
| OpenAIRE ScholeXplorer | Associated research output discovery | Deferred |
| DataCite | Research output discovery | Deferred |
| Europe PMC | Supplementary metadata and manuscript retrieval | Deferred |

Provider-specific response structures will be converted into
standardized application models.

External integrations will implement explicit timeouts,
response validation, appropriate retry behavior, and
handling of access restrictions.

### 7.2 Manuscript Retrieval

Manuscript retrieval will be attempted independently of the
publication's open access classification.

Available abstracts will be inspected regardless of manuscript
accessibility.

The application will prioritize manuscript retrieval in
the following order:

1. GROBID XML through the OpenAlex Content API.
2. PDF through the OpenAlex Content API.

The first successfully retrieved manuscript containing
usable text will be used.

Where multiple manuscript versions are available within
the same format, the following order will be preferred:

1. Published version.
2. Accepted manuscript.
3. Submitted manuscript.

Manuscript format and publication version will be treated
as separate characteristics.

Unknown manuscript versions will remain unidentified.

Direct manuscript retrieval from additional external
locations is deferred.

### 7.3 Manuscript Processing

XML processing will use `defusedxml` to parse available
GROBID TEI XML documents.

Relevant document elements may include:

- Section headings.
- Paragraphs.
- Availability statements.
- Footnotes.
- External references.
- Repository links.

PDF processing will use `pypdf` to extract available
machine-readable text.

Both processing mechanisms will produce a standardized
internal representation suitable for evidence extraction.

Manuscript processing will enforce file size, processing
time, and resource limitations.

Unsupported, inaccessible, malformed, or unreadable documents
will result in an appropriate retrieval status.

### 7.4 Evidence Identification

Evidence identification will use deterministic, rule-based
processing of available metadata, abstracts, manuscript
content, and repository information.

Processing may include:

- Identification of relevant statements and terminology.
- Identification of availability statements.
- Extraction of repository URLs and persistent identifiers.
- Inspection of surrounding textual context.
- Identification of explicit statements of non-adoption.
- Association of evidence with individual indicators.

Isolated keywords, file names, or repository links will
not independently establish adoption.

### 7.5 Evidence Classification

Each open science indicator will be assessed independently.

The supported indicators are:

1. Open access.
2. Preregistration.
3. Registered Report.
4. Preprint.
5. Open materials.
6. Open analysis code.
7. Open data.

The application will distinguish between:

- Adoption verified.
- Adoption reported.
- Not adopted.
- No evidence found.
- Retrieval incomplete.
- Conflicting evidence.
- Not applicable.
- Not assessed.

Verified evidence will receive greater evidential weight
than reported adoption.

Conflicting evidence will remain accessible and explicitly
identified. The application will not automatically resolve
contradictory claims.

Missing evidence will not be interpreted as evidence of
non-adoption.

Open access classification will follow the classification
reported by OpenAlex.

### 7.6 Repository Verification

The OSF integration will be activated when relevant OSF
identifiers or URLs are identified.

Supported verification activities include:

- Retrieval of public registration metadata.
- Identification of associated research projects.
- Retrieval of publicly available repository metadata.
- Identification of associated research outputs.

Repository verification will remain conditional on resource
accessibility and sufficient evidence of association with
the publication.

Independent verification of preregistration timing and
advanced classification of repository contents are deferred.

### 7.7 Error Handling

The application will distinguish between:

- Invalid user input.
- Publication identification failures.
- Publication identity mismatches.
- External service failures.
- Authentication failures.
- Rate limits and exhausted usage allowances.
- Access restrictions.
- Manuscript retrieval failures.
- Manuscript processing failures.
- Database operation failures.

Eligible transient retrieval failures will be retried up
to three attempts in total using exponential backoff.

Explicit provider retry instructions and access restrictions
will be respected.

An overall retrieval deadline will prevent individual
operations from causing indefinite waiting.

Failures involving supplementary evidence sources will
preserve successfully retrieved publication information
where possible.

## 8. Security and Configuration

Application configuration will be managed through environment
variables and documented configuration defaults.

Configurable settings will include:

- External API credentials.
- Database connection settings.
- Cache expiration periods.
- Request timeouts.
- Maximum retrieval attempts.
- Maximum manuscript size.
- Manuscript processing limits.
- Overall retrieval deadline.

The application will implement the following safeguards:

- Validation of incoming requests.
- HTTPS communication with external providers.
- Validation of external URLs and redirects.
- Prevention of requests to private network addresses.
- Secure XML parsing.
- Validation of retrieved document formats.
- Restrictions on compressed and decompressed content size.
- Exclusion of credentials from logs and application responses.
- Exclusion of credentials and local database files from
  version control.

## 9. Testing and Quality Assurance

The application will use automated testing throughout
development.

| Testing approach | Purpose |
|---|---|
| Unit testing | Validate individual functions and application services |
| Integration testing | Validate interactions between application components |
| API testing | Validate request handling and response structures |
| Database testing | Validate persistence, relationships, and data integrity |
| Cache testing | Validate reuse, expiration, and refresh behavior |
| Error handling testing | Validate application behavior under failure conditions |
| End-to-end testing | Validate complete user workflows |

External API responses will be simulated where appropriate
to support reproducible testing independently of provider
availability.

Database tests will use isolated test databases to prevent
modification of application data.

Code quality procedures will include:

- Automated testing using pytest.
- Formatting and linting using Ruff.
- Static type checking using mypy.
- Continuous integration using GitHub Actions.

Tests will be maintained alongside application development.

## 10. Deployment

### 10.1 Local Execution

The application will support local execution using a
Python virtual environment.

Dependencies and installation procedures will be documented
to support reproducible development environments.

### 10.2 Containerized Execution

Docker will provide a reproducible application execution
environment containing the required runtime and dependencies.

Docker Compose will support application configuration,
port mapping, and persistent database storage.

The containerized environment will include:

- Python runtime.
- Application dependencies.
- Application source code.
- Uvicorn application server.
- Persistent database volume.

API credentials will be supplied through runtime configuration
and excluded from the Docker image.

### 10.3 Continuous Integration

GitHub Actions will support automated verification of
application changes.

The continuous integration workflow will include:

- Dependency installation.
- Automated testing.
- Code formatting verification.
- Linting.
- Static type checking.

### 10.4 Public Deployment

The application will support deployment to a compatible
hosting environment.

Hosting requirements include:

- Python application execution or Docker support.
- HTTPS communication.
- Secure environment variable management.
- Persistent storage for the SQLite database.

Public deployment remains conditional on hosting availability,
operational costs, and external provider usage allowances.

## 11. Design Constraints

The initial architecture prioritizes maintainability,
testability, reproducibility, and manageable implementation
complexity.

The application is designed for individual publication
retrieval and modest usage volumes.

The following architectural extensions are deferred:

- Microservices.
- Distributed caching.
- Distributed database management.
- Background task queues.
- Enterprise authentication.
- Horizontal application scaling.
- Large-scale batch processing.
- Additional external information providers.

The modular architecture should accommodate future extensions
without requiring substantial changes to the core application.