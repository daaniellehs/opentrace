# OpenTrace: Functional Requirements

## 1. Purpose and scope

This document specifies the expected behavior of the OpenTrace
minimum viable product (MVP), as defined in the
[Project Brief](project-brief.md).

OpenTrace retrieves publication-specific evidence of open science
practices using a DOI and presents the evidence and its limitations.

Nonfunctional requirements, software architecture, technical
feasibility and detailed tests are documented separately.

## 2. Documentation conventions

Each in-scope requirement has a stable identifier, a testable
statement, a reference to its use case and a MoSCoW priority
(Must, Should or Could).

Deferred functionality has a stable identifier and a Won't
priority for this release, without use case traceability.

Identifiers are not reassigned to unrelated requirements.
Detailed acceptance tests will reference requirement IDs in
the test suite. Separate acceptance criteria are included only
when needed to clarify behavior.

This lightweight format is informed by ISO/IEC/IEEE 29148:2018
and does not claim formal compliance.

## 3. Use cases

The primary actor is the user. External information providers
support publication and evidence retrieval.

### UC-001: Retrieve a Publication Profile

**Goal:** Obtain an overview of publicly available open science
evidence for a publication.

**Main flow:** The user opens OpenTrace, enters a DOI and submits
it. The system normalizes and validates the input, indicates
retrieval progress, identifies the publication, retrieves
bibliographic metadata and open science evidence, and displays
a classified publication profile.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-001-AF-01 | Incomplete metadata | Display available fields and placeholders. |
| UC-001-AF-02 | Missing or incomplete evidence | Display all supported indicators with appropriate statuses and limitations. |
| UC-001-AF-03 | Contradictory evidence | Retain and flag competing evidence. |
| UC-001-EF-01 | Empty, invalid or multiple DOI input | Explain the error, retain editable input and prevent retrieval. |
| UC-001-EF-02 | Publication not found | Explain the unsuccessful search and provide a DOI resolver link. |
| UC-001-EF-03 | Temporary provider failure | Apply the retry policy where applicable, retain partial results and report limitations. |
| UC-001-EF-04 | Publication cannot be identified | Explain the failure and allow another search. |
| UC-001-EF-05 | Automated access restricted | Stop requests to that source and continue with eligible alternatives. |
| UC-001-EF-06 | Invalid or mismatched information | Exclude the information, identify its source and explain the exclusion. |

### UC-002: Inspect Supporting Evidence

**Goal:** Inspect evidence for an indicator without leaving the
publication profile.

**Main flow:** With a profile displayed, the user expands an
indicator, inspects evidence, source links, verification status
and limitations, and optionally visits an external source.
Indicators expand and collapse independently without further
retrieval.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-002-AF-01 | No supporting evidence | Show consulted sources and limitations. |
| UC-002-AF-02 | Multiple or contradictory sources | Show distinct evidence, agreement or conflicts, and source links. |
| UC-002-AF-03 | Direct research output link unavailable | Retain reported evidence without implying verification. |
| UC-002-EF-01 | Evidence display failure | Preserve the profile and allow another attempt. |
| UC-002-EF-02 | External link inaccessible | Original profile remains available and classification is unchanged. |

### UC-003: Search for Another Publication

**Goal:** Retrieve another publication without restarting OpenTrace.

**Main flow:** With a profile displayed, the user edits the
persistent DOI field and submits a new search. After successful
validation, the system clears the previous profile and follows
UC-001. The new profile starts with all indicators collapsed.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-003-AF-01 | Input edited without submission | Preserve the previous profile and expansion state. |
| UC-003-EF-01 | Invalid submission | Show the input error and preserve the previous profile. |
| UC-003-EF-02 | New retrieval fails | Show the applicable UC-001 error without restoring or mixing previous results. |

## 4. Functional requirements

Must requirements are essential to a useful and scientifically
responsible MVP. Should requirements are important but may be
deferred. Could requirements are optional enhancements.

Won't requirements are listed as deferred functionality in
Section 5.2.

UC references identify the primary associated use cases.
Optional behavior mentioned in use cases is subject to its
corresponding requirement priority.

For mixed-scope Must requirements, the following enhancements
are not release blockers:

- Legacy DOI representations and leading punctuation handling
  (FR-002/004, Should).
- Expandable identification diagnostics and supplementary
  metadata fallback (FR-011/014, Should).
- Abstract retrieval (FR-012, Should).
- Trailing punctuation suggestions (FR-011, Could).
- Detailed repository file inspection (FR-021, Could).
- Manuscript section headings and page numbers (FR-023, Could).

Core error handling, source attribution and evidence validation
remain mandatory.

### 4.1 Publication search and input processing

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-001 | Provide an editable DOI input field. | UC-001, UC-003 | Must |
| FR-002 | Accept the supported DOI representations specified below. | UC-001, UC-003 | Must |
| FR-003 | Process input only on explicit submission using Search or Enter. | UC-001, UC-003 | Must |
| FR-004 | Normalize DOI representations consistently and idempotently without guessing identifiers. | UC-001, UC-003 | Must |
| FR-005 | Reject empty, malformed, incomplete or reliably identifiable multiple DOI submissions before external requests. | UC-001-EF-01, UC-003-EF-01 | Must |
| FR-006 | Display an input error using explanatory text, a red warning and an icon, retaining the original input. | UC-001-EF-01, UC-003-EF-01 | Must |
| FR-007 | Dismiss input errors when input is edited and revalidate only upon resubmission. | UC-001-EF-01, UC-003-EF-01 | Should |

Supported inputs include a standalone DOI, HTTP or HTTPS DOI
resolver URL (`doi.org` or legacy `dx.doi.org`), and the `doi:`
prefix, with optional surrounding whitespace.

Normalize by removing surrounding whitespace and recognized
prefixes, removing only explicitly supported leading punctuation,
and lowercasing ASCII letters.

Preserve internal and trailing punctuation. Reject publication
titles and ordinary publisher URLs. Do not automatically correct
potentially invalid identifiers.

### 4.2 Publication identification

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-008 | Consult eligible identification providers in priority order, stopping once identity is established. | UC-001, UC-003 | Must |
| FR-009 | Accept records only when the normalized DOI matches or a reliable provider-specific mechanism establishes identity. | UC-001, UC-001-EF-06 | Must |
| FR-010 | Distinguish identified, not found, unverified, technical failure, access restricted and mixed inconclusive outcomes. Retain consulted provider outcomes. | UC-001-EF-02–06 | Must |
| FR-011 | Explain unsuccessful identification, retain editable input, provide a normalized DOI resolver link and collapsed retrieval details. | UC-001-EF-02–06, UC-003-EF-02 | Must |

Report "not found" only when all eligible identification
providers successfully report no match.

If no provider verifies identity, do not generate a profile.
Failed verification does not establish nonexistence.

If unsuccessful input ends in potentially accidental punctuation,
suggest checking it without automatically altering it.

### 4.3 Bibliographic metadata retrieval

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-012 | Retrieve DOI, title, ordered authors, publication year, journal or venue, and publication type. Retrieve the abstract where available (Should). | UC-001, UC-001-AF-01 | Must |
| FR-013 | Standardize compatible metadata without changing meaning, retaining original values during the current search. | UC-001 | Must |
| FR-014 | Prefer authoritative publication metadata, reuse existing information and consult fallback providers only for missing or inaccessible fields. Retain field sources. | UC-001, UC-001-AF-01 | Must |
| FR-015 | Display every supported field, using field-specific placeholders and explaining unavailable or unsuccessfully retrieved information in collapsed source details. | UC-001-AF-01 | Must |
| FR-016 | If contradictory metadata is encountered, display the authoritative or preferred fallback value with a warning and retain competing values and sources in the collapsed details. | UC-001 | Should |

Do not merge individual authors across lists, overwrite valid
values with missing ones, invent metadata, or actively seek
redundant bibliographic records solely to discover conflicts.

Do not equate source priority with independent verification.
Missing metadata does not prevent a profile once identity is
established.

### 4.4 Open science evidence retrieval

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-017 | Investigate the supported indicators listed below. | UC-001 | Must |
| FR-018 | Reuse retrieved resources across relevant indicators and investigate available evidence independently of the reported open access status. | UC-001, UC-001-AF-02 | Must |
| FR-019 | Extract relevant statements, context and repository links from available abstracts and accessible manuscripts using deterministic, rule-based processing. | UC-001 | Should |
| FR-020 | Collect publication-specific evidence from eligible external metadata sources, excluding general journal policies as evidence of adoption. | UC-001 | Must |
| FR-021 | Inspect associated research outputs using available repository metadata and file listings to establish association, existence and public accessibility where applicable. | UC-001, UC-002 | Must |
| FR-022 | Consult configured relevant evidence sources without stopping solely because evidence of adoption was found. Retain distinct evidence. | UC-001-AF-02, UC-001-AF-03 | Must |
| FR-023 | Retain evidence, its indicator, source name, type, link, retrieval date, verification status, relevant limitations, manuscript version and output link where applicable. | UC-002 | Must |
| FR-024 | Record whether evidence was found, no evidence was found, or retrieval was unsuccessful, with a brief explanation of relevant limitations. | UC-001-AF-02, UC-002-AF-01 | Must |

| Indicator (display order) | Evidence sought |
|---|---|
| Open access | Reported open access status, classification and available access URL. |
| Preregistration | A reported or located registration associated with the publication. Prospective timing is not assumed. |
| Registered Report | Publication-specific evidence of the Registered Report format. |
| Preprint | A publicly accessible submitted manuscript associated with the publication. |
| Open materials | Publicly available associated research materials. |
| Open analysis code | Publicly available associated analysis code. |
| Open data | Publicly available associated research data. |

#### Manuscript retrieval

Examine available abstracts independently of manuscript
accessibility.

Prioritize publicly accessible manuscript versions in the
following order:

1. Published version.
2. Accepted manuscript.
3. Submitted manuscript or preprint.

Use the first successfully retrieved manuscript containing
usable text. Retain its version and source for evidence
traceability.

Record full, partial or unavailable manuscript access and
communicate its effects on evidence retrieval.

Manuscript retrieval failures must not prevent the presentation
of other available evidence.

#### Repository and research output discovery

Identify associated research outputs through available
metadata, abstracts, manuscripts, repository links and
configured scholarly information services.

Distinguish supplementary research output relationships from
citations, similarity relationships and unrelated resources.

Retain multiple qualifying research outputs where applicable.

Do not bypass access restrictions, execute retrieved scripts,
download complete research datasets or assess research quality.

Limit discovery to configured information providers and eligible
associated resources.

### 4.5 Evidence validation and classification

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-025 | Exclude malformed or unrelated information from results and classification. Identify its source and explain the exclusion. | UC-001-EF-06 | Must |
| FR-026 | Distinguish reported claims, third-party metadata and independently verified evidence, without implying verification beyond what was established. | UC-001, UC-002 | Must |
| FR-027 | Classify indicators using the available evidence and distinguish absent evidence from unsuccessful retrieval. | UC-001-AF-02 | Must |
| FR-028 | Flag contradictory evidence without automatically resolving it or assigning numerical weights. | UC-001-AF-03, UC-002-AF-02 | Must |

Use the following classification statuses:

| Status | Meaning |
|---|---|
| Adoption verified | Independent evidence establishes adoption. |
| Adoption reported | Adoption is reported but has not been independently verified. |
| Not adopted | Explicit evidence establishes non-adoption. |
| No evidence found | Relevant configured retrieval succeeded, but no relevant evidence was identified. |
| Retrieval incomplete | Retrieval limitations prevent a complete assessment. |
| Conflicting evidence | Relevant evidence contains contradictions. |
| Not applicable | The practice is demonstrably inapplicable to the publication. |
| Not assessed | The indicator has not been investigated. |

Verified adoption takes precedence over reported adoption when
evidence agrees. Flag contradictions without automatically
resolving them.

Missing evidence never establishes non-adoption.

#### Open access classification

Use the reported OpenAlex open access classification.

| Reported classification | Open access status |
|---|---|
| Gold | Open |
| Diamond | Open |
| Hybrid | Open |
| Bronze | Open |
| Green | Open |
| Closed | Closed |
| Missing classification | Insufficient evidence |

Retain the reported category and available access URL.

Open access classification represents the information reported
by the provider. Independent verification of manuscript
accessibility is a separate operation.

#### Preprint classification

Identify potential preprint evidence when a manuscript
location meets all of the following conditions:

- Classified as a submitted manuscript.
- Reported as publicly accessible.
- Associated with an available landing page or PDF URL.

Display the first qualifying preprint location.

The absence of a qualifying location does not establish
the absence of a preprint.

Open access and preprint indicators may be supported by
the same manuscript location.

#### Additional classification rules

- A registration record alone does not establish prospective
  registration timing.
- The existence of a public repository does not establish
  that relevant research outputs are publicly available.
- Resource classifications, file names and isolated keyword
  occurrences alone do not establish adoption.
- Supplementary relationships identify candidate research
  outputs whose relevance and accessibility require assessment.
- Evidence obtained from earlier manuscript versions must be
  distinguishable from evidence obtained from the final
  publication.

### 4.6 Results presentation

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-029 | Indicate retrieval progress and display the publication profile after successful identification. | UC-001, UC-003 | Must |
| FR-030 | Display all supported indicators in the agreed order, with concise status labels, icons, colors and relevant warnings, regardless of evidence availability. Do not rely solely on color. | UC-001-AF-02, UC-001-AF-03 | Must |

### 4.7 Evidence inspection and traceability

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-031 | Allow independent expansion and collapse of each indicator, initially collapsed, without new retrieval. | UC-002 | Must |
| FR-032 | Display distinct evidence, manuscript statements first, followed by other sources, with provenance, verification status, agreement or contradictions, and relevant source retrieval outcomes. | UC-002-AF-01–03 | Must |
| FR-033 | Provide source and research output links where available, opening external links in a new tab. Explain missing output links without implying verification. | UC-002-AF-03, UC-002-EF-02 | Must |
| FR-034 | Provide initially collapsed bibliographic metadata source details containing field provenance, missing information and competing values. | UC-001-AF-01, UC-002 | Should |

### 4.8 Error handling and recovery

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-035 | Retry eligible temporary provider failures twice after the initial attempt, then stop retrying the unsuccessful request. | UC-001-EF-03 | Should |
| FR-036 | Stop retrieval from restricted sources without retrying or bypassing restrictions. Continue with other eligible sources. | UC-001-EF-05 | Must |
| FR-037 | Preserve valid partial results and communicate affected sources or indicators. Exclude invalid or unrelated information and identify its source and the reason for exclusion. | UC-001-EF-03, UC-001-EF-05–06 | Must |
| FR-038 | Handle localized display failures without losing the publication profile and allow the user to retry. | UC-002-EF-01 | Could |

Do not retry definitive not-found responses or invalid input.
Respect provider rate limits and explicit retry instructions.

Display human-readable explanations without exposing raw API
responses, credentials or stack traces.

Use the following messages as the agreed baseline:

| Situation | Message |
|---|---|
| Invalid DOI | No valid DOI was entered. Please try again. |
| Multiple DOIs | Please enter one DOI at a time. |
| Publication not found | OpenTrace could not locate a publication associated with this DOI. Please check the DOI or try accessing the publication directly. |
| Identity unverified | Publication information was retrieved, but OpenTrace could not verify that it corresponds to the submitted DOI. |
| Complete technical failure | OpenTrace is currently unable to retrieve information associated with this DOI. Please try again later. |
| Inconclusive identification | OpenTrace could not reliably identify the publication associated with this DOI. See the retrieval details below. |
| Partial retrieval failure | Some information associated with this DOI could not currently be retrieved. |
| Access restriction | Automated access to this information source is restricted. You may attempt to access the source directly. |
| Invalid response | Some retrieved information could not be validated and was excluded. Please consult the original source. |
| Evidence display failure | The supporting information could not be displayed. Please try again. |

### 4.9 Application state management

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-039 | Permit one active publication search at a time, disabling search controls during retrieval and restoring them on completion or failure. | UC-001, UC-003 | Must |
| FR-040 | Keep the search field visible above results and preserve the current profile and expansion state during input editing or invalid submissions. | UC-003-AF-01, UC-003-EF-01 | Must |
| FR-041 | Clear the previous profile on valid submission, prevent mixing results from different publications, and initialize new indicators as collapsed. | UC-003, UC-003-EF-02 | Must |

## 5. Constraints and exclusions

### 5.1 Constraints

- DOI-based, single-publication searches only.
- Seven intended open science indicators subject to evidence
  availability and technical feasibility.
- No permanent storage of retrieved publication records is required.
- Retrieved manuscript content must not be stored permanently.
- Respect provider access restrictions, licensing requirements
  and rate limits.
- Never bypass access restrictions.
- Retrieval coverage varies with source accessibility.
- Comparisons across publications must not assume equivalent
  evidence coverage.
- The availability of research outputs does not establish their
  quality, completeness or reproducibility.

### 5.2 Deferred functionality

Won't means excluded from the current release, without
necessarily excluding future implementation.

These features have no current use case traceability.

| ID | Functionality | Priority |
|---|---|---|
| FR-042 | Publication search by title, authors or year | Won't |
| FR-043 | Batch publication retrieval | Won't |
| FR-044 | Cancellation of active searches | Won't |
| FR-045 | Permanent search history | Won't |
| FR-046 | Report generation and export | Won't |
| FR-047 | Open peer review indicator | Won't |
| FR-048 | Numerical open science scoring | Won't |
| FR-049 | Author, institution and journal-level aggregation | Won't |
| FR-050 | AI-based manuscript interpretation | Won't |
| FR-051 | Journal-level open science policy assessment | Won't |
| FR-052 | Research quality and reproducibility assessment | Won't |

## 6. Outstanding feasibility questions

The technical feasibility assessment established the feasibility
of core bibliographic metadata retrieval, reported open access
classification, potential preprint identification, conditional
manuscript extraction and supplementary research output discovery.

The following questions remain subject to investigation.

| Area | Outstanding questions |
|---|---|
| Manuscript retrieval | Additional coverage achievable through alternative manuscript versions and locations. |
| Evidence extraction | Reliable identification of relevant statements and repository links through rule-based processing. |
| Repository discovery | Reliable association of repository resources with individual publications. |
| Output classification | Differentiation between research data, materials, analysis code and unrelated resources. |
| Supplementary information sources | Additional coverage relative to implementation complexity and operational constraints. |
| Reliability | Overall retrieval performance when consulting multiple information providers. |

Implementation decisions will prioritize transparent evidence
presentation, conservative classification and maintainability.

Detailed experimental findings and source selection decisions
are documented in the Technical Feasibility Assessment.