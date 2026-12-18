# OpenTrace: Functional Requirements

## 1. Purpose and scope

This document specifies the expected behavior of the OpenTrace minimum viable product (MVP), as defined in the [Project Brief](project-brief.md). OpenTrace retrieves publication-specific evidence of open science practices using a DOI and presents the evidence and its limitations.

Nonfunctional requirements, architecture and detailed tests are documented separately. Requirements remain subject to feasibility analysis.

## 2. Documentation conventions

Each in-scope requirement has a stable identifier, a testable statement, a reference to its use case and a MoSCoW priority (Must, Should or Could). Deferred functionality has a stable identifier and a Won't priority for this release, without use case traceability. Identifiers are not reassigned to unrelated requirements. Detailed acceptance tests will reference requirement IDs in the test suite. Separate acceptance criteria are included only when needed to clarify behavior. This lightweight format is informed by ISO/IEC/IEEE 29148:2018; it does not claim formal compliance.

## 3. Use cases

The primary actor is the user. External information providers support publication and evidence retrieval.

### UC-001: Retrieve a Publication Profile

**Goal:** Obtain an overview of publicly available open science evidence for a publication.

**Main flow:** The user opens OpenTrace, enters a DOI and submits it. The system normalizes and validates the input, indicates retrieval progress, identifies the publication, retrieves bibliographic metadata and open science evidence, and displays a classified publication profile.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-001-AF-01 | Incomplete metadata | Display available fields and placeholders. |
| UC-001-AF-02 | Missing or incomplete evidence | Display all supported indicators with appropriate statuses and limitations. |
| UC-001-AF-03 | Contradictory evidence | Retain and flag competing evidence. |
| UC-001-EF-01 | Empty, invalid or multiple DOI input | Explain the error; retain editable input; do not retrieve. |
| UC-001-EF-02 | Publication not found | Explain the unsuccessful search and provide a DOI resolver link. |
| UC-001-EF-03 | Temporary provider failure | Apply retry policy if implemented; retain partial results and report limitations. |
| UC-001-EF-04 | Publication cannot be identified | Explain the failure; allow another search. |
| UC-001-EF-05 | Automated access restricted | Stop requests to that source; continue with eligible alternatives. |
| UC-001-EF-06 | Invalid or mismatched information | Exclude the information; identify its source and explain why it was excluded. |

### UC-002: Inspect Supporting Evidence

**Goal:** Inspect evidence for an indicator without leaving the publication profile.

**Main flow:** With a profile displayed, the user expands an indicator, inspects evidence, source links, verification status and limitations, and optionally visits an external source. Indicators expand and collapse independently without further retrieval.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-002-AF-01 | No supporting evidence | Show consulted sources and limitations. |
| UC-002-AF-02 | Multiple or contradictory sources | Show distinct evidence, agreement or conflicts, and source links. |
| UC-002-AF-03 | Direct research output link unavailable | Retain reported evidence without implying verification. |
| UC-002-EF-01 | Evidence display failure | Preserve the profile and allow another attempt. |
| UC-002-EF-02 | External link inaccessible | Original profile remains available; classification is unchanged. |

### UC-003: Search for Another Publication

**Goal:** Retrieve another publication without restarting OpenTrace.

**Main flow:** With a profile displayed, the user edits the persistent DOI field and submits a new search. After successful validation, the system clears the previous profile and follows UC-001. The new profile starts with all indicators collapsed.

| ID | Alternative or exception | Expected outcome |
|---|---|---|
| UC-003-AF-01 | Input edited without submission | Preserve the previous profile and expansion state. |
| UC-003-EF-01 | Invalid submission | Show the input error and preserve the previous profile. |
| UC-003-EF-02 | New retrieval fails | Show the applicable UC-001 error without restoring or mixing previous results. |

## 4. Functional requirements

Must requirements are essential to a useful and scientifically responsible MVP; Should requirements are important but may be deferred; Could requirements are optional enhancements. Won't requirements are listed as deferred functionality in Section 5.2. All priorities are subject to feasibility. UC references identify the primary associated use cases. Optional behavior mentioned in use cases is subject to its corresponding requirement priority.

For mixed-scope Must requirements, the following enhancements are not release blockers: legacy DOI representations and leading punctuation handling (FR-002/004, Should); expandable identification diagnostics and supplementary metadata fallback (FR-011/014, Should); trailing punctuation suggestions (FR-011, Could); detailed repository file inspection (FR-021, Could, provided no unsupported verification is claimed); manuscript section headings and page numbers (FR-023, Could). Core error handling, source attribution and evidence verification remain mandatory.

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

Supported inputs: standalone DOI, HTTP or HTTPS DOI resolver URL (`doi.org` or legacy `dx.doi.org`), and `doi:` prefix, with optional surrounding whitespace. Normalize by removing surrounding whitespace and recognized prefixes, removing only explicitly supported leading punctuation, and lowercasing ASCII letters. Preserve internal and trailing punctuation. Reject publication titles and ordinary publisher URLs. Exact syntax, leading punctuation and URL encoding rules remain to be established.

### 4.2 Publication identification

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-008 | Consult eligible identification providers in priority order, stopping once identity is established. | UC-001, UC-003 | Must |
| FR-009 | Accept records only when the normalized DOI matches or a reliable provider-specific mechanism establishes identity. | UC-001, UC-001-EF-06 | Must |
| FR-010 | Distinguish identified, not found, unverified, technical failure, access restricted and mixed inconclusive outcomes; retain consulted provider outcomes. | UC-001-EF-02–06 | Must |
| FR-011 | Explain unsuccessful identification, retain editable input, provide a normalized DOI resolver link and collapsed retrieval details. | UC-001-EF-02–06, UC-003-EF-02 | Must |

Report “not found” only when all eligible identification providers successfully report no match. If no provider verifies identity, do not generate a profile. Failed verification is not proof of nonexistence. If unsuccessful input ends in potentially accidental punctuation, suggest checking it without automatically altering it.

### 4.3 Bibliographic metadata retrieval

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-012 | Retrieve DOI, title, ordered authors, publication year, journal or venue, and publication type. | UC-001, UC-001-AF-01 | Must |
| FR-053 | Retrieve the publication abstract where available. | UC-001, UC-001-AF-01 | Should |
| FR-013 | Standardize compatible metadata without changing meaning, retaining original values during the current search. | UC-001 | Must |
| FR-014 | Prefer authoritative publication metadata, reuse existing information and consult fallback providers only for missing or inaccessible fields; retain field sources. | UC-001, UC-001-AF-01 | Must |
| FR-015 | Display every implemented metadata field, using field-specific placeholders and explaining unavailable or unsuccessfully retrieved information in collapsed source details. | UC-001-AF-01 | Must |
| FR-016 | If contradictory metadata is encountered, display the authoritative or preferred fallback value with a warning and retain competing values and sources in the collapsed details. | UC-001 | Should |

Do not merge individual authors across lists, overwrite valid values with missing ones, invent metadata, or actively seek redundant bibliographic records solely to discover conflicts. Do not equate source priority with independent verification. Missing metadata does not prevent a profile once identity is established.

### 4.4 Open science evidence retrieval

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-017 | Investigate the supported indicators listed below. | UC-001 | Must |
| FR-018 | Reuse retrieved resources across relevant indicators and continue retrieval when the final publication is inaccessible or partially accessible. | UC-001, UC-001-AF-02 | Must |
| FR-019 | Extract relevant statements, context and links from accessible sections of the final publication using deterministic, rule-based processing. | UC-001 | Should |
| FR-020 | Collect publication-specific evidence from eligible external metadata sources, excluding general journal policies as evidence of adoption. | UC-001 | Must |
| FR-021 | Inspect associated research outputs using available repository metadata and file listings to establish association, existence and public accessibility where applicable. | UC-001, UC-002 | Must |
| FR-022 | Consult the configured relevant evidence sources without stopping solely because evidence of adoption was found; retain distinct evidence. | UC-001-AF-02, UC-001-AF-03 | Must |
| FR-023 | Retain evidence, its indicator, source name/type/link, retrieval date, verification status, relevant limitations and output link where available; include manuscript location when reliably available. | UC-002 | Must |
| FR-024 | Record whether evidence was found, no evidence was found, or retrieval was unsuccessful, with a brief explanation of any limitations. | UC-001-AF-02, UC-002-AF-01 | Must |

| Indicator (display order) | Evidence sought |
|---|---|
| Open access | Public accessibility of the publication, with version identified where known. |
| Preregistration | A reported or located registration associated with the publication; timing is not assumed. |
| Registered Report | Publication-specific evidence of the Registered Report format. |
| Preprint | Existence of a reliably associated preprint. |
| Open materials | Publicly available associated research materials. |
| Open analysis code | Publicly available associated analysis code. |
| Open data | Publicly available associated research data. |

Inspect only the final publication for manuscript-based evidence. Do not use preprint or accepted manuscript contents as substitutes. Locating a preprint itself supports the preprint indicator. Record full, partial or unavailable manuscript access and communicate its effects. Do not bypass access restrictions, download complete research outputs, execute scripts or assess research quality. Use a bounded set of providers, not unrestricted internet searches; follow eligible output links already obtained, without actively searching for missing repository links.

### 4.5 Evidence validation and classification

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-025 | Exclude malformed or unrelated information from results and classification; identify its source and explain the exclusion. | UC-001-EF-06 | Must |
| FR-026 | Distinguish reported claims, third-party metadata and independently verified evidence, without implying verification beyond what was established. | UC-001, UC-002 | Must |
| FR-027 | Classify indicators using the available evidence and distinguish absent evidence from unsuccessful retrieval. | UC-001-AF-02 | Must |
| FR-028 | Flag contradictory evidence without automatically resolving it or assigning numerical weights. | UC-001-AF-03, UC-002-AF-02 | Must |

Use the following classification statuses:

| Status | Meaning |
|---|---|
| Adoption verified | Independent evidence establishes adoption. |
| Adoption reported | Adoption is reported but not independently verified. |
| Not adopted | Explicit evidence establishes non-adoption. |
| No evidence found | Relevant configured retrieval succeeded, but no relevant evidence was identified. |
| Retrieval incomplete | Retrieval limitations prevent a complete assessment. |
| Conflicting evidence | Relevant evidence contains contradictions. |

Verified adoption takes precedence over reported adoption when evidence agrees. Flag contradictions rather than automatically resolving them. Missing evidence never establishes non-adoption. A registration record alone does not establish prospective timing, and a public repository alone does not establish that the relevant files are available.

### 4.6 Results presentation

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-029 | Indicate retrieval progress and display the publication profile after successful identification. | UC-001, UC-003 | Must |
| FR-030 | Display all supported indicators in the agreed order, with concise status labels, icons, colors and relevant warnings, regardless of evidence availability; do not rely solely on color. | UC-001-AF-02, UC-001-AF-03 | Must |

### 4.7 Evidence inspection and traceability

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-031 | Allow independent expansion and collapse of each indicator, initially collapsed, without new retrieval. | UC-002 | Must |
| FR-032 | Display distinct evidence, manuscript statements first, followed by other sources, with provenance, verification status, agreement or contradictions, and relevant source retrieval outcomes. | UC-002-AF-01–03 | Must |
| FR-033 | Provide source and research output links where available, opening external links in a new tab; explain missing output links without implying verification. | UC-002-AF-03, UC-002-EF-02 | Must |
| FR-034 | Provide initially collapsed bibliographic metadata source details containing field provenance, missing information and competing values. | UC-001-AF-01, UC-002 | Should |

### 4.8 Error handling and recovery

| ID | Requirement: The system shall… | Traceability | Priority |
|---|---|---|---|
| FR-035 | Retry eligible temporary provider failures twice after the initial attempt, then stop retrying the unsuccessful request. | UC-001-EF-03 | Should |
| FR-036 | Stop retrieval from restricted sources without retrying or bypassing restrictions; continue with other eligible sources. | UC-001-EF-05 | Must |
| FR-037 | Preserve valid partial results and communicate affected sources or indicators; exclude invalid or unrelated information and identify its source and the reason for exclusion. | UC-001-EF-03, UC-001-EF-05–06 | Must |
| FR-038 | Handle localized display failures without losing the publication profile and allow the user to retry. | UC-002-EF-01 | Could |

Do not retry definitive not-found responses or invalid input. Show human-readable explanations, not raw API responses or stack traces. Use the following messages as the agreed baseline:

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

- DOI-based, single-publication searches only, with seven intended indicators subject to feasibility.
- No permanent storage of retrieved publication records is required.
- Respect provider access, licensing and rate limits. Never bypass access restrictions.
- Retrieval coverage varies with source accessibility. Comparisons across publications must not assume equivalent coverage.

### 5.2 Deferred functionality

Won't means excluded from the current release, not necessarily from future releases. These features have no current use case traceability.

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

The following questions must be investigated before finalizing the implementation scope and software architecture.

| Area | Questions to investigate |
|---|---|
| Publication identification | Which providers can reliably identify publications using DOIs? How can publication identity be verified? |
| Provider eligibility | Which sources offer free access, acceptable usage conditions, sufficient rate limits, and permission to retrieve and display information without requiring users to obtain API keys, subscriptions, or institutional access? |
| Open science evidence | Which sources provide publication-specific evidence for each of the seven intended indicators? |
| Manuscript extraction | Can publicly accessible final publications be inspected reliably using rule-based extraction? |
| Research output verification | Can associated research outputs, their accessibility, file listings, and registration timing be reliably established? |
| Evidence classification | Which indicator-specific rules can distinguish reported adoption, verified adoption, non-adoption, missing evidence, retrieval limitations, and contradictions? |
| Bibliographic metadata | Which metadata fields are available? How should differences in field structures, publication years, and publication types be handled? Can abstracts be retrieved and displayed? |
| DOI processing | What syntax, URL encoding, leading punctuation, and multiple DOI detection rules are appropriate? |
| Reliability | What request timeouts, retry delays, rate limits, and diagnostic information are appropriate? |

These questions will be addressed through documentation reviews and small, focused technical experiments (technical spikes).

Given the educational purpose of OpenTrace, free and publicly accessible information sources shall be prioritized. Free API keys managed internally are acceptable, provided they are stored securely and never exposed to users or committed to the repository.

The intended MVP scope may be revised based on the feasibility assessment.