# OpenTrace: Software Architecture

## 1. Purpose

This document defines the software architecture, technology
stack, and principal design decisions for the OpenTrace MVP.

## 2. Architectural Approach

OpenTrace adopts a layered modular monolithic architecture.

The application is organized into distinct modules with
clearly defined responsibilities and deployed as a single
application.

## 3. Application Components

| Component | Responsibility |
|---|---|
| Presentation | User interaction and visualization of results |
| API | HTTP request handling and response serialization |
| Schemas | Data structure definition and validation |
| Services | Application logic and evidence classification |
| Integrations | Communication with external information providers |
| Database | Relational data storage and retrieval |
| Configuration | Environment-specific application settings |

External information providers are isolated within dedicated
integration modules to minimize dependencies between provider
implementations and application logic.

## 4. Technology Stack

| Technology | Purpose | Rationale |
|---|---|---|
| Python 3.13 | Application development | Existing expertise and research software ecosystem |
| FastAPI | REST API | Typed interfaces and automatic API documentation |
| Uvicorn | Application server | ASGI application execution |
| Pydantic | Data validation | Structured and validated application models |
| HTTPX | HTTP communication | Synchronous and asynchronous request support |
| pypdf | PDF processing | Demonstrated feasibility during experimentation |
| SQLite | Relational storage | Lightweight local database with minimal administration |
| SQLAlchemy | Database interaction | Relational modeling and database abstraction |
| HTML, CSS, JavaScript | Frontend | Limited dependencies and straightforward deployment |
| pytest | Automated testing | Unit and integration testing |
| Ruff | Code quality | Automated formatting and linting |
| mypy | Static type checking | Detection of inconsistent type usage |
| GitHub Actions | Continuous integration | Automated testing and quality checks |
| Docker | Containerization | Reproducible application execution |

## 5. Data Flow

1. The user submits a DOI through the frontend.
2. The API receives and validates the request.
3. The application normalizes the DOI.
4. The application checks for eligible cached metadata.
5. External integrations retrieve required information.
6. Retrieved information is validated and normalized.
7. Application services identify and classify evidence.
8. Eligible metadata and evidence are stored where applicable.
9. The API returns a structured JSON response.
10. The frontend displays the publication profile and evidence.

Retrieval failures are handled independently where possible
to preserve successfully retrieved information.

## 6. Data Management

The proposed relational data model includes:

- Publications.
- Authors.
- Publication-author relationships.
- Open science indicators.
- Evidence records.

Normalized DOI identifiers will support duplicate prevention.

Evidence records will retain source references and retrieval
timestamps to support traceability.

Cached records will be subject to expiration and refresh
procedures. User search histories and complete manuscripts
will not be persistently stored.

## 7. External Integrations

The initial implementation will prioritize:

- OpenAlex for publication metadata and open access information.
- OSF for registration evidence and associated research outputs.
- PDF processing for accessible, eligible manuscripts.

Crossref may be introduced as an optional fallback provider.

External integrations will implement explicit timeouts,
response validation, appropriate retry behavior, and
handling of access restrictions.

## 8. Testing and Quality Assurance

The application will use:

- Unit tests for individual functions and application services.
- Integration tests for interactions between components.
- Mocked external API responses for reproducible testing.
- Automated formatting, linting, and static type checking.
- Continuous integration through GitHub Actions.

Tests will be maintained alongside application development.

## 9. Deployment

The application will support local execution using a
Python virtual environment.

Containerized execution using Docker and public deployment
are additional MVP objectives.

Configuration will be managed through environment variables.
Credentials will be excluded from version control.

## 10. Design Constraints

The initial architecture prioritizes maintainability,
testability, reproducibility, and manageable implementation
complexity.

Distributed services, enterprise authentication, advanced
infrastructure, and large-scale processing are deferred
to future versions.