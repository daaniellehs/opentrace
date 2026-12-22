# OpenTrace: Nonfunctional Requirements

## 1. Purpose

This document defines the quality requirements and operational
constraints of the OpenTrace MVP. Requirements are prioritized
using the MoSCoW method.

Nonfunctional requirements apply across the application,
including publication identification, metadata retrieval,
manuscript processing, evidence discovery and presentation.

## 2. Performance
# OpenTrace: Nonfunctional Requirements

## 1. Purpose

This document defines the quality requirements and operational
constraints of the OpenTrace MVP. Requirements are prioritized
using the MoSCoW method.

## 2. Performance

| ID | Requirement | Priority |
|---|---|---|
| NFR-001 | Display a loading indicator within one second of submitting a valid DOI. | Must |
| NFR-002 | Display available bibliographic metadata within five seconds under normal external service conditions. | Should |
| NFR-003 | Apply explicit timeouts to all external requests. | Must |
| NFR-004 | Complete retrieval or present partial results within 60 seconds, including retries and manuscript processing. | Must |
| NFR-038 | Reuse eligible cached metadata and evidence to avoid redundant external requests and processing. | Must |
| NFR-039 | Return complete, eligible cached publication profiles within one second under normal local execution conditions. | Should |

## 3. Reliability and Error Handling

| ID | Requirement | Priority |
|---|---|---|
| NFR-005 | Preserve successfully retrieved information when another information source fails. | Must |
| NFR-006 | Limit retries for eligible transient retrieval failures to three attempts in total per request. | Must |
| NFR-007 | Respect external service rate limits, usage allowances, retry instructions, and access restrictions. | Must |
| NFR-008 | Handle unsuccessful requests and processing failures without application crashes or unhandled exceptions. | Must |
| NFR-009 | Log retrieval failures with timestamps, source identifiers, and error categories. | Should |
| NFR-040 | Preserve previously successful cached evidence when a refresh attempt fails and communicate its freshness to the user. | Must |
| NFR-041 | Continue processing available evidence when manuscript retrieval, XML parsing, or PDF text extraction fails. | Must |

## 4. Usability and Accessibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-010 | Support keyboard navigation for all interactive elements. | Must |
| NFR-011 | Communicate indicator statuses through text or symbols without relying exclusively on color. | Must |
| NFR-012 | Present error messages in plain language without exposing technical stack traces. | Must |
| NFR-013 | Support screen widths from 360 pixels to 1920 pixels without horizontal page scrolling. | Should |

## 5. Security and Privacy

| ID | Requirement | Priority |
|---|---|---|
| NFR-014 | Validate user input before submitting external requests. | Must |
| NFR-015 | Store API credentials outside the source code, database, and version control. | Must |
| NFR-016 | Use HTTPS for external API communication. | Must |
| NFR-017 | Avoid persistent storage of user search histories and complete retrieved manuscripts. | Must |
| NFR-018 | Restrict automated retrieval to publicly accessible resources and prevent requests to private network addresses, including through redirects. | Must |
| NFR-035 | Validate retrieved file formats and prevent execution of embedded scripts or executable content. | Must |
| NFR-036 | Apply configurable limits to manuscript size, processing time, and external requests per publication. | Must |
| NFR-042 | Disable external entity resolution and reject unsafe XML document declarations during XML processing. | Must |
| NFR-043 | Prevent exposure of API credentials through application responses, logs, and error messages. | Must |
| NFR-044 | Apply size limits to decompressed manuscript content. | Must |

## 6. Maintainability and Testability

| ID | Requirement | Priority |
|---|---|---|
| NFR-019 | Separate external service integrations, manuscript processing, evidence classification, data storage, and presentation into distinct software modules. | Must |
| NFR-020 | Maintain all application source code and documentation under version control. | Must |
| NFR-021 | Provide automated tests for DOI validation, metadata processing, manuscript extraction, evidence classification, caching, database operations, and retrieval failures. | Must |
| NFR-022 | Execute automated tests through a continuous integration workflow. | Should |
| NFR-023 | Apply automated code formatting and static code analysis. | Should |
| NFR-034 | Apply static type checking to application source code. | Should |
| NFR-045 | Support automated testing independently of live external information providers through simulated responses. | Must |

## 7. Compatibility and Reproducibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-024 | Support the latest stable versions of Chrome, Firefox, and Edge. | Should |
| NFR-025 | Use UTF-8 encoding for application text files. | Must |
| NFR-026 | Document all required software dependencies and their versions. | Must |
| NFR-027 | Provide installation, configuration, execution, and testing instructions in the repository. | Must |
| NFR-028 | Support installation and execution in a clean Python virtual environment using the documented instructions. | Must |
| NFR-046 | Document all required and optional environment variables without including actual credentials. | Must |

## 8. Data Management and Caching

| ID | Requirement | Priority |
|---|---|---|
| NFR-029 | Store structured publication metadata and evidence in a relational database. | Must |
| NFR-030 | Enforce referential integrity between related database records. | Must |
| NFR-031 | Maintain source references and retrieval timestamps for stored evidence. | Must |
| NFR-037 | Preserve evidence provenance, including manuscript format and version where available. | Must |
| NFR-047 | Prevent duplicate publication records through normalized DOI identifiers and database uniqueness constraints. | Must |
| NFR-048 | Apply a configurable expiration period to cached metadata and evidence. | Must |
| NFR-049 | Support refreshing expired records without creating duplicate publication records. | Must |
| NFR-050 | Maintain database consistency through transactional operations. | Must |
| NFR-051 | Store timestamps in a consistent, timezone-aware UTC format. | Must |
| NFR-052 | Provide a documented mechanism for initializing the database in a new execution environment. | Must |

## 9. Deployment

| ID | Requirement | Priority |
|---|---|---|
| NFR-032 | Provide a documented containerized execution environment using Docker. | Should |
| NFR-033 | Support deployment to a publicly accessible hosting environment. | Should |
| NFR-053 | Preserve database contents across container restarts and recreation through persistent storage. | Should |
| NFR-054 | Support environment-specific configuration without modifying application source code. | Must |

## 10. Scope and Operational Limitations

Application performance remains dependent on external service
availability, network conditions, manuscript accessibility,
and provider usage restrictions.

The application shall preserve available information and
communicate retrieval limitations when external dependencies
prevent complete processing.

Cached information may temporarily differ from information
available from external providers. Retrieval timestamps and
cache expiration procedures shall support transparent
interpretation of information freshness.

The following capabilities are outside the scope of the MVP:

- Distributed caching.
- Distributed database management.
- Horizontal application scaling.
- High-availability infrastructure.
- Enterprise authentication and authorization.
- Persistent manuscript storage.
- Large-scale batch processing.
- Guaranteed availability of external information providers.
| ID | Requirement | Priority |
|---|---|---|
| NFR-001 | Display a loading indicator within one second of submitting a valid DOI. | Must |
| NFR-002 | Display available bibliographic metadata within five seconds under normal external service conditions. | Should |
| NFR-003 | Apply explicit timeouts to all external requests. | Must |
| NFR-004 | Complete retrieval or present available partial results and retrieval limitations within 60 seconds of submission. | Must |

The overall retrieval deadline includes external requests,
retry delays, manuscript retrieval and evidence processing.

## 3. Reliability and Error Handling

| ID | Requirement | Priority |
|---|---|---|
| NFR-005 | Preserve successfully retrieved information when another information source or processing operation fails. | Must |
| NFR-006 | Limit retries for eligible transient retrieval failures to three attempts in total per request. | Must |
| NFR-007 | Respect external service rate limits, access restrictions and provider-specific retry instructions. | Must |
| NFR-008 | Handle unsuccessful requests, malformed responses, inaccessible manuscripts and processing failures without application crashes or unhandled exceptions. | Must |
| NFR-009 | Log retrieval failures with timestamps, source identifiers and error categories without exposing credentials or sensitive information. | Should |

Unsuccessful retrieval from one information source must not
prevent the processing of other eligible sources.

Definitive failures, access restrictions and invalid requests
must not trigger automatic retries.

## 4. Usability and Accessibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-010 | Support keyboard navigation for all interactive elements. | Must |
| NFR-011 | Communicate indicator statuses through text or symbols without relying exclusively on color. | Must |
| NFR-012 | Present error messages in plain language without exposing technical stack traces or raw API responses. | Must |
| NFR-013 | Support screen widths from 360 pixels to 1920 pixels without horizontal page scrolling. | Should |

## 5. Security and Privacy

| ID | Requirement | Priority |
|---|---|---|
| NFR-014 | Validate user input before submitting external requests. | Must |
| NFR-015 | Store API credentials outside the source code and version control. | Must |
| NFR-016 | Use HTTPS for external API communication and automated resource retrieval. | Must |
| NFR-017 | Avoid persistent storage of user search histories and retrieved manuscripts. | Must |
| NFR-018 | Restrict automated retrieval to publicly accessible resources and prevent requests to private, local or otherwise restricted network addresses, including redirect destinations. | Must |
| NFR-035 | Validate retrieved document formats before processing and prevent execution of downloaded scripts or embedded executable content. | Must |
| NFR-036 | Enforce configurable limits on document download size, processing time and the number of external retrieval attempts per publication. | Must |

Retrieved manuscripts will be processed temporarily in memory
and discarded following evidence extraction or termination
of the retrieval process.

The application must not attempt to circumvent authentication
requirements, bot checks, paywalls or other access restrictions.

## 6. Maintainability and Testability

| ID | Requirement | Priority |
|---|---|---|
| NFR-019 | Separate external service integrations, manuscript processing, evidence classification and presentation into distinct software modules. | Must |
| NFR-020 | Maintain all application source code and documentation under version control. | Must |
| NFR-021 | Provide automated tests for DOI validation, metadata processing, manuscript retrieval, evidence classification and retrieval failures. | Must |
| NFR-022 | Execute automated tests through a continuous integration workflow. | Should |
| NFR-023 | Apply automated code formatting and static code analysis. | Should |
| NFR-034 | Apply static type checking to application source code. | Should |

Automated unit tests must be executable independently of
external information provider availability.

External service responses should be simulated where appropriate
to ensure reproducible testing of successful retrieval, missing
information, contradictory evidence and failure scenarios.

## 7. Compatibility and Reproducibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-024 | Support the latest stable versions of Chrome, Firefox and Edge. | Should |
| NFR-025 | Use UTF-8 encoding for application text files. | Must |
| NFR-026 | Document all required software dependencies and their versions. | Must |
| NFR-027 | Provide installation, configuration, execution and testing instructions in the repository. | Must |
| NFR-028 | Support installation and execution in a clean Python virtual environment using the documented instructions. | Must |

## 8. Deployment and Data Management

| ID | Requirement | Priority |
|---|---|---|
| NFR-029 | Support storage of structured publication metadata and evidence in a relational database. | Should |
| NFR-030 | Enforce referential integrity between related database records when persistent storage is implemented. | Should |
| NFR-031 | Maintain source references and retrieval timestamps for retrieved evidence, regardless of storage mechanism. | Must |
| NFR-032 | Provide a documented containerized execution environment using Docker. | Should |
| NFR-033 | Support deployment to a publicly accessible hosting environment. | Should |
| NFR-037 | Preserve evidence provenance, including the originating information provider, resource identifier, manuscript version where applicable, and verification status. | Must |

Persistent storage, when implemented, must remain independent
of user identity and must not create identifiable user search
histories.

The application must remain capable of retrieving and presenting
publication profiles without requiring persistent storage of
manuscript content.