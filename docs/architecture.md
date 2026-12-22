# OpenTrace: Software Architecture

## 1. Purpose

This document defines the software architecture, technology
stack, and principal design decisions for the OpenTrace MVP.

The architecture supports the retrieval, integration,
classification, and transparent presentation of publicly
available open science evidence.

## 2. Architectural Approach

OpenTrace adopts a layered modular monolithic architecture.

The application is organized into distinct modules with
clearly defined responsibilities and deployed as a single
application.

The architecture supports incremental development and the
introduction of additional information providers and open
science indicators without substantial changes to existing
functionality.

## 3. Application Components

| Component | Responsibility |
|---|---|
| Presentation | User interaction and visualization of results |
| API | HTTP request handling, error translation, and response serialization |
| Schemas | Data structure definition and validation |
| Services | Application logic, retrieval coordination, and evidence classification |
| Integrations | Communication with external information providers and provider-specific metadata processing |
| Manuscript processing | Manuscript selection, document validation, and text extraction |
| Evidence extraction | Identification of relevant statements, research outputs, and repository links |
| Database | Optional relational data storage and retrieval |
| Configuration | Environment-specific settings, credentials, and operational limits |

External information providers are isolated within dedicated
integration modules to minimize dependencies between provider
implementations and application logic.

Manuscript processing and evidence extraction are implemented
as specialized application services.

## 4. Technology Stack

| Technology | Purpose | Rationale |
|---|---|---|
| Python 3.13 | Application development | Existing expertise and research software ecosystem |
| FastAPI | REST API | Typed interfaces and automatic API documentation |
| Uvicorn | Application server | ASGI application execution |
| Pydantic | Data validation | Structured and validated application models |
| HTTPX | HTTP communication | Asynchronous requests and external API integration |
| asyncio | Asynchronous execution | Nonblocking operations, retry delays, and retrieval coordination |
| pypdf | PDF processing | Demonstrated feasibility during experimentation |
| Regular expressions | Rule-based evidence extraction | Transparent identification of predefined patterns and links |
| SQLite | Optional relational storage | Lightweight local database with minimal administration |
| SQLAlchemy | Database interaction | Relational modeling and database abstraction |
| HTML, CSS, JavaScript | Frontend | Limited dependencies and straightforward deployment |
| pytest | Automated testing | Unit and integration testing |
| unittest.mock | Dependency simulation | Reproducible testing of external integrations |
| Ruff | Code quality | Automated formatting and linting |
| mypy | Static type checking | Detection of inconsistent type usage |
| GitHub Actions | Continuous integration | Automated testing and quality checks |
| Docker | Containerization | Reproducible application execution |

## 5. Data Flow

1. The user submits a DOI through the frontend.
2. The API receives and validates the request.
3. The application normalizes the DOI.
4. The application checks for eligible cached metadata,
   when caching is enabled.
5. External integrations retrieve publication metadata and
   verify publication identity.
6. Retrieved metadata is validated and standardized.
7. Open access information and potential preprints are
   identified from available metadata.
8. Available abstracts and metadata are examined for open
   science statements and repository links.
9. Eligible manuscripts are retrieved and processed where
   accessible.
10. Relevant statements and repository links are extracted
    from available manuscript content.
11. Associated repository resources and supplementary research
    outputs are investigated through configured providers.
12. Available evidence is consolidated and classified for
    each supported open science indicator.
13. Eligible metadata and evidence are stored where applicable.
14. The API returns a structured JSON response.
15. The frontend displays the publication profile and
    supporting evidence.

Evidence discovery operates independently of the reported
open access classification.

Independent retrieval operations may be executed concurrently
where appropriate, subject to provider restrictions and
application-level resource limits.

Retrieval failures are handled independently where possible
to preserve successfully retrieved information.

## 6. Data Management

### 6.1 Application Data Models

Pydantic models define and validate the structure of incoming
requests, standardized publication metadata, open science
evidence, and outgoing responses.

The publication response separates bibliographic metadata
from open science evidence through nested data models.

The principal response structure consists of:

- PublicationResponse
  - PublicationMetadata
    - Author
  - OpenScienceEvidence
    - OpenAccessEvidence
    - PreregistrationEvidence
    - RegisteredReportEvidence
    - PreprintEvidence
    - OpenMaterialsEvidence
    - OpenCodeEvidence
    - OpenDataEvidence

Indicator-specific models accommodate differences in evidence
structure, source availability, and verification requirements.

Additional indicator models will be introduced incrementally.

### 6.2 Relational Data Storage

The proposed relational data model includes:

- Publications.
- Authors.
- Publication-author relationships.
- Open science indicators.
- Evidence records.
- Information sources.
- Associated research outputs.

Normalized DOI identifiers will support duplicate prevention.

Evidence records will retain source references, retrieval
timestamps, verification status, and manuscript versions where
applicable.

Relational storage and caching are optional MVP enhancements.
Core publication retrieval and evidence presentation must
remain functional without persistent database storage.

### 6.3 Temporary Data Processing

Retrieved manuscripts will be processed in memory and discarded
following evidence extraction or termination of the retrieval
process.

Cached metadata and evidence, when implemented, will be
subject to expiration and refresh procedures.

User search histories and complete manuscripts will not be
persistently stored.

## 7. External Integrations

### 7.1 Information Providers

| Provider | Responsibility | Integration priority |
|---|---|---|
| OpenAlex | Bibliographic metadata, abstracts, open access classification, preprint discovery, and manuscript locations | Primary |
| OSF | Registration evidence, associated research projects, and repository resources | Conditional |
| OpenAIRE ScholeXplorer | Discovery of supplementary research output relationships | Optional |
| Crossref | Fallback bibliographic metadata retrieval | Optional |
| Manuscript hosting providers | Retrieval of publicly accessible PDF documents | Conditional |

Conditional integrations depend on the availability of
eligible resources or associated links.

Optional integrations may be introduced when their demonstrated
benefits justify the additional implementation complexity.

### 7.2 Manuscript Retrieval

Manuscript retrieval prioritizes publicly accessible versions
in the following order:

1. Published version.
2. Accepted manuscript.
3. Submitted manuscript or preprint.

The manuscript retrieval service will:

- Identify candidate PDF locations.
- Exclude duplicate retrieval URLs.
- Validate URLs and access eligibility.
- Attempt retrieval in the defined priority order.
- Validate the retrieved document format.
- Extract text using pypdf.
- Retain the source URL and manuscript version.
- Stop after successfully extracting usable manuscript text.

Failure to retrieve an individual manuscript will permit
retrieval from eligible alternative locations within the
configured operational limits.

### 7.3 Evidence Extraction and Classification

Evidence extraction will use deterministic, rule-based
procedures to identify relevant statements, identifiers,
repository links, and research output relationships.

Evidence may originate from:

- Bibliographic metadata.
- Publication abstracts.
- Manuscript content.
- Registration records.
- Repository metadata and file listings.
- Supplementary research output relationships.

The classification process will distinguish reported adoption,
independently verified adoption, explicit non-adoption,
insufficient evidence, incomplete retrieval, and conflicting
information.

Provider-specific classifications will be retained where
appropriate. Open access classification will follow the
reported OpenAlex category.

The existence of a repository, citation, file name, or
supplementary relationship alone will not establish the
adoption of an open science practice.

Classification decisions will remain traceable to their
supporting evidence and follow the rules established in
the functional requirements.

### 7.4 Error Handling and Retrieval Coordination

External integrations will implement:

- Explicit request timeouts.
- Response and content validation.
- Provider-specific error handling.
- A maximum of three attempts per eligible temporary failure.
- Exponential backoff between retry attempts.
- Respect for provider rate limits and access restrictions.
- Preservation of successfully retrieved partial results.

Application services will coordinate retrieval within an
overall deadline of 60 seconds.

Provider-specific exceptions will be translated into
application-level exceptions and appropriate API responses.

Failures affecting individual evidence sources will be
communicated without invalidating unrelated results.

## 8. Testing and Quality Assurance

The application will use:

- Unit tests for individual functions and application services.
- Integration tests for interactions between components.
- Parameterized tests for input and classification scenarios.
- Mocked external API responses for reproducible testing.
- Regression tests for previously identified edge cases.
- Automated formatting, linting, and static type checking.
- Continuous integration through GitHub Actions.

Automated tests will cover:

- DOI validation and normalization.
- Publication identity verification.
- Metadata extraction and transformation.
- Open science evidence identification and classification.
- Manuscript selection and document processing.
- Missing, incomplete, and contradictory information.
- External service failures and retry behavior.
- Access restrictions and resource limits.
- API request and response validation.

Automated unit tests will remain independent of live external
service availability.

Exploratory scripts will be maintained separately from
production application code and automated tests.

## 9. Deployment

The application will support local execution using a
Python virtual environment.

Containerized execution using Docker and public deployment
are additional MVP objectives.

Configuration will be managed through environment variables
and centralized application settings.

Configurable parameters will include:

- External API credentials.
- Request timeouts.
- Retry limits and delays.
- Overall retrieval deadline.
- Document size limits.
- External retrieval limits.
- Database configuration where applicable.

Credentials and environment-specific configuration files
will be excluded from version control.

## 10. Design Constraints

The initial architecture prioritizes maintainability,
testability, reproducibility, transparency, and manageable
implementation complexity.

The application will:

- Restrict automated retrieval to publicly accessible resources.
- Use HTTPS for external communication.
- Prevent automated requests to private and restricted
  network addresses, including redirect destinations.
- Respect external access restrictions and licensing conditions.
- Limit document download sizes and processing times.
- Prevent execution of retrieved scripts and embedded
  executable content.
- Avoid permanent storage of retrieved manuscripts.
- Preserve evidence provenance and retrieval limitations.

The following architectural extensions are deferred to
future versions:

- Distributed services and microservices.
- Enterprise authentication.
- Large-scale batch processing.
- Advanced repository content classification.
- Optical character recognition.
- AI-based manuscript interpretation.
- Advanced infrastructure and distributed data storage.

The architecture will accommodate future extensions while
maintaining a functional and independently deployable MVP.