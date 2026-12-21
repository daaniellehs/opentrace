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
| NFR-004 | Complete retrieval or present partial results or an error within 60 seconds. | Must |

## 3. Reliability and Error Handling

| ID | Requirement | Priority |
|---|---|---|
| NFR-005 | Preserve successfully retrieved information when another information source fails. | Must |
| NFR-006 | Limit retries for eligible transient retrieval failures to three attempts in total. | Must |
| NFR-007 | Respect external service rate limits and access restrictions. | Must |
| NFR-008 | Handle unsuccessful external requests without application crashes or unhandled exceptions. | Must |
| NFR-009 | Log retrieval failures with timestamps, source identifiers, and error categories. | Should |

## 4. Usability and Accessibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-010 | Support keyboard navigation for all interactive elements. | Must |
| NFR-011 | Communicate indicator statuses without relying exclusively on color. | Must |
| NFR-012 | Present error messages in plain language without exposing technical stack traces. | Must |
| NFR-013 | Support screen widths from 360 to 1920 pixels without horizontal page scrolling. | Should |

## 5. Security and Privacy

| ID | Requirement | Priority |
|---|---|---|
| NFR-014 | Validate user input before submitting external requests. | Must |
| NFR-015 | Store API credentials outside the source code and version control. | Must |
| NFR-016 | Use HTTPS for external API communication. | Must |
| NFR-017 | Avoid persistent storage of user search histories and retrieved manuscripts. | Must |
| NFR-018 | Restrict automated retrieval to publicly accessible resources and prevent requests to private network addresses. | Must |

## 6. Maintainability and Testability

| ID | Requirement | Priority |
|---|---|---|
| NFR-019 | Separate external service integrations, data management, evidence classification, and presentation into distinct software modules. | Must |
| NFR-020 | Maintain all application source code and documentation under version control. | Must |
| NFR-021 | Provide automated tests for DOI validation, metadata processing, evidence classification, and retrieval failures. | Must |
| NFR-022 | Execute automated tests through a continuous integration workflow on pushes and pull requests. | Must |
| NFR-023 | Apply automated code formatting checks and linting. | Must |
| NFR-024 | Apply static type checking to application source code. | Should |
| NFR-025 | Provide integration tests for interactions between application components. | Should |

## 7. Data Management

| ID | Requirement | Priority |
|---|---|---|
| NFR-026 | Support relational storage of structured publication metadata and evidence records. | Should |
| NFR-027 | Enforce referential integrity between stored records when relational storage is implemented. | Must |
| NFR-028 | Validate and normalize externally retrieved metadata before processing or storage. | Must |
| NFR-029 | Maintain source references and retrieval timestamps for retrieved evidence. | Must |
| NFR-030 | Prevent duplicate publication records through normalized DOI identifiers when storing publications. | Must |
| NFR-031 | Define expiration and refresh procedures for cached publication records. | Should |

## 8. Compatibility and Reproducibility

| ID | Requirement | Priority |
|---|---|---|
| NFR-032 | Support the latest stable versions of Chrome, Firefox, and Edge. | Should |
| NFR-033 | Use UTF-8 encoding for application text files. | Must |
| NFR-034 | Document required software dependencies and their versions. | Must |
| NFR-035 | Provide installation, configuration, execution, and testing instructions in the repository. | Must |
| NFR-036 | Support execution in a clean Python virtual environment using the documented instructions. | Must |

## 9. Deployment

| ID | Requirement | Priority |
|---|---|---|
| NFR-037 | Provide a documented containerized execution environment using Docker. | Should |
| NFR-038 | Support deployment to a publicly accessible hosting environment. | Should |
| NFR-039 | Support environment-specific configuration without modifying application source code. | Must |
| NFR-040 | Maintain identifiable software releases through version numbering. | Should |

## 10. Deferred Quality Objectives

The following quality objectives are outside the MVP scope:

- High-availability infrastructure.
- Large-scale concurrent request processing.
- Distributed caching and load balancing.
- Comprehensive accessibility certification.
- Automated performance and load testing.
- Advanced application monitoring and analytics.
- Formal security auditing.
- Enterprise authentication and authorization.
- Automated production deployment.
- Container orchestration.