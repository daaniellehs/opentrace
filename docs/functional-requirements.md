# OpenTrace: Functional Requirements

## 1. Purpose

This document defines the functional requirements for the minimum viable product (MVP) of OpenTrace, based on the objectives and scope established in the [Project Brief](project-brief.md).

It specifies the expected behavior of the software and establishes testable acceptance criteria to guide implementation, testing, and validation.

## 2. Scope

This document covers the functional requirements of the OpenTrace MVP, as defined in the Project Brief.

Nonfunctional requirements, technical architecture, and implementation decisions will be documented separately.

Requirements may be revised following feasibility analysis.

## 3. Requirement Documentation Format

Functional requirements will be documented using a consistent structure to support traceability, prioritization, implementation, and testing.

The requirements documentation approach adopted for OpenTrace is informed by established requirements engineering practices described in ISO/IEC/IEEE 29148:2018, supplemented by MoSCoW prioritization and acceptance criteria conventions from behavior-driven development (BDD).

The documentation format is adapted to the scope and educational objectives of the project and does not claim formal compliance with the international standard.

### 3.1 Requirement Attributes

Each functional requirement will include:

- **Identifier:** A unique and persistent reference.
- **Name:** A concise description of the functionality.
- **Description:** A specification of the expected system behavior.
- **Rationale:** An explanation of why the requirement is necessary.
- **Traceability:** A reference to the associated use case or product objective.
- **Priority:** The relative importance of the requirement for the intended release.
- **Acceptance Criteria:** Explicit conditions under which the requirement is considered satisfied.
- **Dependencies:** References to other requirements on which the functionality depends, where applicable.
- **Verification Method:** The method used to establish whether the requirement has been satisfied.

### 3.2 Identification Conventions

The following identification conventions will be used:

| Prefix | Entity | Example |
|---|---|---|
| UC | Use case | UC-001 |
| AF | Alternative flow | UC-001-AF-01 |
| EF | Exception flow | UC-001-EF-01 |
| FR | Functional requirement | FR-001 |
| NFR | Nonfunctional requirement | NFR-001 |
| AC | Acceptance criterion | FR-001-AC-01 |
| TC | Test case | TC-001 |
| ADR | Architecture decision record | ADR-001 |

Identifiers will remain stable throughout the development lifecycle and will not be reassigned to unrelated requirements.

### 3.3 Requirement Writing Conventions

Functional requirements will:

- Describe a single, distinct system behavior.
- Be clear and unambiguous.
- Be objectively testable.
- Be traceable to a use case or product objective.
- Be consistent with the project scope and other requirements.
- Remain independent of technical implementation decisions wherever possible.
- Be evaluated for technical feasibility.

Mandatory system behaviors will generally be expressed using the formulation "The system shall...".

### 3.4 Requirement Prioritization

Requirements will be prioritized using the MoSCoW method:

- **Must have:** Essential for the intended release.
- **Should have:** Important but not essential.
- **Could have:** Desirable if resources permit.
- **Won't have:** Explicitly excluded from the intended release.

Priorities may be revised following feasibility analysis.

### 3.5 Acceptance Criteria

Acceptance criteria will establish the conditions under which a requirement is considered satisfied.

Where appropriate, acceptance criteria will follow the Given-When-Then format:

- **Given:** The initial conditions or system state.
- **When:** An action or event occurs.
- **Then:** The expected system behavior.

Acceptance criteria will provide a foundation for subsequent software testing.

## 4. Use Cases

### UC-001: Retrieve a Publication Profile

**Goal:** Obtain an overview of publicly available open science information associated with a scientific publication.

**Primary Actor:** User.

**Supporting Actors:** External information providers.

**Preconditions:**
- The OpenTrace application is accessible to the user.

**Trigger:** The user initiates a publication search.

**Main Success Scenario:**

1. The user opens the application.
2. The system displays a search field requesting the DOI of a scientific publication.
3. The user enters a valid DOI or DOI URL.
4. The user submits the search.
5. The system validates and normalizes the DOI.
6. The system indicates that information retrieval is in progress.
7. The system identifies the publication.
8. The system retrieves the available bibliographic metadata.
9. The system retrieves information about the supported open science indicators from the selected information sources.
10. The system consolidates and classifies the retrieved information.
11. The system displays the publication's bibliographic metadata, including its title, authors, publication year, and abstract, alongside the retrieved open science information.

**Alternative Flows:**

#### AF-01: Incomplete Bibliographic Metadata

**Condition:** The publication is successfully identified, but one or more bibliographic metadata fields cannot be retrieved.

1. The system retains all successfully retrieved bibliographic metadata.
2. The system identifies the unavailable metadata fields.
3. The system continues retrieving open science information.
4. The system displays the available bibliographic metadata alongside the retrieved open science information.
5. The system explicitly indicates which metadata fields could not be retrieved.

**Outcome:** A publication profile is displayed despite incomplete bibliographic metadata.


#### AF-02: Missing or Incomplete Open Science Information

**Condition:** The publication is successfully identified, but evidence is unavailable for one or more supported open science indicators.

1. The system retains all successfully retrieved information.
2. The system continues retrieving information for the remaining supported indicators.
3. The system displays all supported open science indicators in a predefined order, regardless of whether evidence was retrieved.
4. Indicators for which insufficient evidence was identified following successful consultation of the relevant sources are labelled "No evidence found." Technical retrieval failures are reported separately.
5. Indicators for which evidence confirms adoption or non-adoption are labelled accordingly.
6. The system provides access to the supporting evidence, where available.

**Outcome:** A publication profile is displayed regardless of the completeness of the retrieved open science information.

#### AF-03: Contradictory Open Science Information

**Condition:** Retrieved evidence provides contradictory information about one or more open science indicators.

1. The system retains the contradictory pieces of evidence.
2. The system identifies the affected indicator as containing conflicting evidence.
3. The system displays the contradictory information alongside its respective sources.
4. The system continues processing the remaining open science indicators.

**Outcome:** A publication profile is displayed that explicitly communicates the identified contradictions without attempting to resolve them through unsupported assumptions.

**Exception Flows:**

#### EF-01: Empty or Invalid DOI

**Condition:** The user submits an empty search field or an invalid DOI.

1. The system detects that the input is empty or invalid.
2. The system displays an error icon next to the following error message in red: "No valid DOI was entered. Please try again."
3. The original input remains visible and editable.
4. The system allows the user to correct the input and resubmit the search.
5. The interaction returns to Step 5 of the main success scenario upon resubmission.

**Outcome:** No publication information is retrieved until a valid DOI is submitted.

#### EF-02: Publication Not Found

**Condition:** The submitted DOI passes input validation, and publication identification completes without technical failure, but no associated publication can be identified within the supported information sources.

1. The system displays the following message: "OpenTrace could not locate a publication associated with this DOI. Please check the DOI or try accessing the publication directly."
2. The system provides a clickable DOI URL that opens in a new browser tab.
3. The original input remains visible and editable.
4. The system allows the user to correct the input or submit another DOI.

**Outcome:** No publication profile is generated. The user can retry the search or attempt to access the publication independently.

#### EF-03: External Information Provider Failure

**Condition:** An external information provider fails to respond successfully during information retrieval due to a potentially temporary technical failure.

1. The system detects the retrieval failure.
2. The system automatically retries the unsuccessful request.
3. If the second attempt fails, the system makes a third and final attempt.
4. If any attempt succeeds, the system continues processing the retrieved information.
5. If all three attempts fail, the system records the retrieval failure and stops contacting the affected provider for the current search.
6. The system retains all information successfully retrieved from other providers.
7. The system displays the available information alongside a warning: "Some information associated with this DOI could not currently be retrieved."
8. The system identifies the affected information sources and indicators, where possible.

**Outcome:** Available information is displayed, and unsuccessful retrieval attempts are explicitly reported.

#### EF-04: Complete Retrieval Failure

**Condition:** Technical failures prevent the system from retrieving sufficient information to identify the publication after the permitted retrieval attempts.

1. The system terminates the current retrieval process.
2. The system displays the following error message: "OpenTrace is currently unable to retrieve information associated with this DOI. Please try again later."
3. The original DOI remains visible and editable.
4. The system allows the user to resubmit the search or enter another DOI.

**Outcome:** No publication profile is generated. The user is informed of the technical failure and can retry the search.

#### EF-05: Automated Access Restriction

**Condition:** An information provider presents a CAPTCHA, bot verification mechanism, or another identifiable restriction on automated access.

1. The system identifies the automated access restriction.
2. The system terminates retrieval attempts from the affected source without applying the standard retry policy.
3. The system retains all successfully retrieved information.
4. The system continues retrieving information from other supported sources.
5. The system displays the following warning: "Automated access to this information source is restricted. You may attempt to access the source directly."
6. The system provides a link to the affected information source, where available.
7. The system identifies the affected open science indicators as having incomplete or unsuccessful retrieval, where applicable.

**Outcome:** Available information is displayed, and automated access restrictions are explicitly communicated. The restriction is not interpreted as evidence of non-adoption of an open science practice.

#### EF-06: Unexpected or Malformed Information

**Condition:** An information provider responds successfully, but the retrieved information fails validation or cannot be reliably associated with the requested publication.

1. The system identifies information that fails validation.
2. The system retains all successfully retrieved information.
3. The system continues processing information from other supported sources.
4. The system displays readable information that failed validation separately from validated results.
5. The system displays the following warning: "Some retrieved information could not be validated. Please consult the original source."
6. The system communicates the reason for the validation failure, where identifiable.
7. The system provides a reference to the original information source.
8. The system excludes information that failed validation from the classification of open science indicators.

**Outcome:** Available information is presented transparently, including identifiable validation problems. Information that failed validation is not treated as verified evidence.

#### UC-001: Flowchart

The following flowchart illustrates the main success scenario,
alternative flows, exception flows, and possible outcomes of UC-001.

```{mermaid}
flowchart TD
    A[Open OpenTrace] --> B[Enter DOI and submit]
    B --> C{Valid DOI?}
    C -->|No| E1[EF-01: Invalid input]
    E1 --> B
    C -->|Yes| D[Identify publication]

    D --> F{Publication identified?}
    F -->|Not found| E2[EF-02: Publication not found]
    F -->|Technical failure| E4[EF-04: Complete retrieval failure]
    E2 --> U[Unsuccessful outcome]
    E4 --> U

    F -->|Yes| G[Retrieve bibliographic metadata]
    G --> H{Metadata complete?}
    H -->|No| A1[AF-01: Flag missing metadata]
    H -->|Yes| I[Retrieve open science evidence]
    A1 --> I

    I --> J{Source response}
    J -->|Successful| K[Validate evidence]
    J -->|Temporary failure| E3[EF-03: Retry up to twice]
    J -->|Bot check| E5[EF-05: Automated access restriction]

    E3 -->|Recovered| K
    E3 -->|Unsuccessful| S[Terminate affected source retrieval]
    E5 --> S
    S --> T[Record retrieval limitation]

    K --> L{Evidence valid?}
    L -->|No| E6[EF-06: Separate invalid evidence]
    L -->|Yes| M[Retain validated evidence]

    E6 --> N{Remaining sources?}
    M --> N
    T --> N
    N -->|Yes| I
    N -->|No| O[Consolidate evidence]

    O --> P{Evidence status}
    P -->|Incomplete| A2[AF-02: Flag missing evidence]
    P -->|Contradictory| A3[AF-03: Retain and flag contradictions]
    P -->|Consistent and complete| Q[Display publication profile]

    A2 --> R[Display profile with limitations]
    A3 --> R

    classDef happy fill:#e8f5e9,stroke:#27864b,color:#174b2b
    classDef alternative fill:#e8f0fe,stroke:#3974c6,color:#173e75
    classDef exception fill:#fce8e8,stroke:#c74444,color:#792626
    classDef limited fill:#fff4df,stroke:#bb8426,color:#79500e

    class A,B,C,D,F,G,H,I,J,K,L,M,N,O,P,Q happy
    class A1,A2,A3 alternative
    class E1,E2,E3,E4,E5,E6,S,U exception
    class T,R limited
```

**Postconditions:**

Successful outcome:
- A publication-level open science profile is displayed.
- The user can access the sources associated with the retrieved information.
- Missing, contradictory, invalid, or unsuccessfully retrieved information is explicitly communicated, where applicable.

Unsuccessful outcome:
- The user is informed of the reason why a publication profile could not be generated.
- The original input remains available for correction or resubmission.

### UC-002: Inspect Supporting Evidence

**Goal:** Inspect the information and supporting evidence associated with an individual open science indicator.

**Primary Actor:** User.

**Supporting Actors:** External information providers and research repositories, when the user follows external links.

**Preconditions:**
- A publication profile has been successfully retrieved and displayed.
- The supported open science indicators are visible.
- All indicators are initially collapsed when the publication profile is first displayed.

**Trigger:** The user selects a collapsed open science indicator.

**Main Success Scenario:**

1. The user identifies an open science indicator of interest.
2. The user clicks the indicator.
3. The system expands the selected indicator without changing the expansion state of other indicators.
4. The system displays the retrieved information associated with the indicator.
5. The system presents manuscript statements first, followed by additional supporting evidence, where available.
6. The system displays the original information sources, their respective links, verification statuses, and retrieval dates.
7. The system displays direct links to associated research outputs when these links are available in the retrieved information.
8. The system identifies the information sources consulted and their respective retrieval statuses.
9. The user inspects the supporting information.
10. The user may follow an external link, which opens in a new browser tab.
11. The user may independently expand or collapse any open science indicator without affecting other indicators.

Expanding or collapsing an indicator does not initiate additional information retrieval.

**Alternative Flows:**

#### AF-01: No Supporting Evidence Available

**Condition:** No supporting evidence was identified for the selected open science indicator.

1. The system expands the selected indicator.
2. The system communicates that no supporting evidence was identified or that retrieval was unsuccessful, as applicable.
3. The system displays the information sources consulted and their respective retrieval statuses.
4. The system communicates any retrieval limitations.

**Outcome:** The user can inspect the scope and limitations of the information retrieval process despite the absence of supporting evidence.

The absence of supporting evidence is not interpreted as evidence that the open science practice was not adopted.

#### AF-02: Multiple or Contradictory Pieces of Evidence

**Condition:** Multiple pieces of evidence are associated with the selected open science indicator.

1. The system displays all distinct pieces of evidence, including information that overlaps across sources.
2. The system presents manuscript statements first, followed by additional supporting evidence.
3. The system identifies the source, verification status, and retrieval date of each piece of evidence.
4. The system provides links to the original sources, where available.
5. The system explicitly communicates agreement or contradictions between the retrieved sources, where established.
6. The system distinguishes reported claims from independently verified evidence.

**Outcome:** The user can inspect and compare the available evidence and independently consult the original sources.

Independently verified evidence may provide stronger support for the existence or availability of a research output than a manuscript statement alone. However, the system will not assign numerical weights or automatically resolve contradictions in the MVP.

#### AF-03: Direct Link to Research Output Unavailable

**Condition:** An information source reports the adoption of an open science practice, but a direct link to the associated research output has not been identified.

1. The system displays the reported information.
2. The system provides a link to the original information source, where available.
3. The system indicates that a direct link to the associated research output was not identified.
4. The system communicates the verification status of the reported information.

**Outcome:** The reported information remains accessible without implying that the associated research output has been independently located or verified.

Active searches for missing research output links may be introduced in future versions.

**Exception Flows:**

#### EF-01: Supporting Information Display Failure

**Condition:** An internal software error prevents the supporting information associated with an indicator from being displayed.

1. The system detects the display failure.
2. The system displays the following error message within the affected indicator: "The supporting information could not be displayed. Please try again."
3. The system preserves the existing publication profile and retrieved information.
4. The system allows the user to continue interacting with other indicators.
5. The system allows the user to retry expanding the affected indicator.

**Outcome:** The publication profile remains accessible despite the localized display failure.

#### EF-02: External Evidence Link Inaccessible

**Condition:** The user follows an external evidence link, but the destination cannot be accessed.

1. The external link opens in a separate browser tab.
2. The original OpenTrace publication profile remains displayed in its existing tab.
3. The user may return to OpenTrace and continue inspecting the available information.
4. The existing indicator classification remains unchanged.

**Outcome:** The user retains access to the OpenTrace publication profile despite being unable to access an external information source.

OpenTrace is not responsible for resolving access problems on external websites. An unsuccessful attempt by the user to access an external link does not automatically modify the retrieved evidence or indicator classification.

**Postconditions:**

Successful outcome:
- The user can inspect the available supporting information.
- The user can independently consult the original information sources, where accessible.
- Multiple indicators may remain expanded simultaneously.
- The publication profile and retrieved information remain unchanged.

Unsuccessful outcome:
- Any internal display failures are communicated to the user.
- The publication profile remains accessible.
- The user can continue interacting with unaffected indicators.

#### UC-002: Flowchart

The following flowchart illustrates the main success scenario,
alternative flows, exception flows, and possible outcomes of UC-002.

```mermaid
flowchart TD
    A[Publication profile displayed] --> B[User selects collapsed indicator]
    B --> C[Expand selected indicator]
    C --> D{Information displayed successfully?}

    D -->|No| E1[EF-01: Display localized error]
    E1 --> R[Publication profile remains available]
    R -->|Retry| B

    D -->|Yes| E{Supporting evidence available?}

    E -->|No| A1[AF-01: Display consulted sources and limitations]
    E -->|Yes| F[Display retrieved evidence]

    F --> G{Multiple pieces of evidence?}
    G -->|Yes| A2[AF-02: Display sources and relationships]
    G -->|No| H[Display source and verification details]
    A2 --> H

    H --> I{Research output link identified?}
    I -->|Yes| J[Display direct link]
    I -->|No| A3[AF-03: Indicate direct link unavailable]

    A1 --> K[User inspects available information]
    J --> K
    A3 --> K

    K --> L{User follows external link?}
    L -->|No| M[Continue inspecting profile]
    L -->|Yes| N[Open link in new browser tab]

    N --> O{External destination accessible?}
    O -->|Yes| P[User inspects original source]
    O -->|No| E2[EF-02: External destination inaccessible]

    P --> M
    E2 --> M

    M --> Q{Further interaction?}
    Q -->|Expand another indicator| B
    Q -->|Collapse indicator| S[Collapse selected indicator]
    Q -->|Finish inspection| T[Inspection completed]

    S --> M

    classDef happy fill:#e8f5e9,stroke:#27864b,color:#174b2b
    classDef alternative fill:#e8f0fe,stroke:#3974c6,color:#173e75
    classDef exception fill:#fce8e8,stroke:#c74444,color:#792626

    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T happy
    class A1,A2,A3 alternative
    class E1,E2 exception
```

### UC-003: Search for Another Publication

**Goal:** Retrieve a new publication profile without restarting the application or returning to a separate search page.

**Primary Actor:** User.

**Supporting Actors:** External information providers, as defined in UC-001.

**Preconditions:**
- A publication profile is currently displayed.
- The publication search field remains visible and editable above the existing results.

**Trigger:** The user submits another publication search.

**Main Success Scenario:**

1. The user identifies another publication of interest.
2. The user replaces the DOI in the existing search field.
3. The system retains the previously retrieved publication profile while the user edits the input.
4. The user submits the new DOI.
5. The system validates and normalizes the submitted DOI.
6. Following successful input validation, the system clears the previous publication profile and its associated evidence.
7. The system indicates that information retrieval is in progress.
8. The system identifies the new publication and retrieves its associated information according to UC-001.
9. The system displays the newly retrieved publication profile.
10. All open science indicators are displayed in their initially collapsed state.
11. The search field remains visible and editable.

**Alternative Flows:**

#### AF-01: Input Edited Without Submission

**Condition:** The user modifies the DOI in the search field without submitting a new search.

1. The system retains the existing publication profile.
2. The system preserves the expansion state of the existing open science indicators.
3. The system does not initiate a new retrieval process.

**Outcome:** The user can continue inspecting the existing publication profile while preparing another search.

**Exception Flows:**

#### EF-01: Empty or Invalid DOI

**Condition:** The user submits an empty search field or an invalid DOI while an existing publication profile is displayed.

1. The system validates the input according to UC-001-EF-01.
2. The system displays the corresponding error message.
3. The system retains the existing publication profile and its associated evidence.
4. The system preserves the expansion state of the existing indicators.
5. The system allows the user to correct the input and resubmit the search.

**Outcome:** The existing publication profile remains accessible despite the unsuccessful submission.

#### EF-02: New Publication Retrieval Failure

**Condition:** The new DOI passes input validation, but a publication profile cannot be generated.

1. The system handles the retrieval failure according to the applicable exception flows defined in UC-001.
2. The system displays the corresponding error message.
3. The system retains the newly submitted DOI in the editable search field.
4. The previously retrieved publication profile is not displayed as part of the new search results.
5. The system allows the user to correct the input or initiate another search.

**Outcome:** The unsuccessful search is communicated without mixing information associated with different publications.

**Postconditions:**

Successful outcome:
- The newly retrieved publication profile replaces the previous profile.
- All displayed information is associated with the newly identified publication.
- All open science indicators are initially collapsed.
- The user can initiate another publication search.

Unsuccessful outcome:
- The user is informed of the reason for the unsuccessful search.
- The search field remains visible and editable.
- The previous publication profile is retained only if the new input fails validation.

#### UC-003: Flowchart

```mermaid
flowchart TD
    A[Existing publication profile displayed] --> B[User edits DOI]
    B --> C{Search submitted?}

    C -->|No| A1[AF-01: Preserve existing profile]
    A1 --> B

    C -->|Yes| D[Validate and normalize DOI]
    D --> E{Valid DOI?}

    E -->|No| E1[EF-01: Display input error]
    E1 --> F[Preserve existing profile]
    F --> B

    E -->|Yes| G[Clear previous publication profile]
    G --> H[Indicate retrieval in progress]
    H --> I[Retrieve publication information according to UC-001]
    I --> J{Profile generated?}

    J -->|No| E2[EF-02: Display retrieval error]
    E2 --> K[Retain editable search field]
    K --> B

    J -->|Yes| L[Display new publication profile]
    L --> M[Reset all indicators to collapsed state]
    M --> N[Search field remains available]
    N --> B

    classDef happy fill:#e8f5e9,stroke:#27864b,color:#174b2b
    classDef alternative fill:#e8f0fe,stroke:#3974c6,color:#173e75
    classDef exception fill:#fce8e8,stroke:#c74444,color:#792626

    class A,B,C,D,E,G,H,I,J,L,M,N happy
    class A1 alternative
    class E1,E2,F,K exception
```

## 5. Functional Requirements

### 5.1 Publication Search and Input Processing

#### FR-001: DOI Search Field

**Description:** The system shall provide an editable input field for entering a publication's DOI.

**Rationale:** Users require an input mechanism to identify the publication for which they wish to retrieve information.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** None.

**Verification Method:** User interface inspection and functional testing.

**Acceptance Criteria:**

FR-001-AC-01:

- Given the user opens OpenTrace,
- When the initial interface is displayed,
- Then an editable DOI input field is visible.

FR-001-AC-02:

- Given the DOI input field is displayed,
- When the user enters or modifies text,
- Then the input field displays the entered or modified text.


#### FR-002: Supported DOI Representations

**Description:** The system shall accept supported representations of a DOI as input for a publication search.

**Rationale:** DOIs may be obtained from different sources and represented in different formats. Supporting common representations reduces unnecessary user effort.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** FR-001.

**Verification Method:** Functional testing using representative DOI inputs.

**Supported representations:**

- Standalone DOI.
- DOI URL using the HTTPS protocol.
- DOI URL using the HTTP protocol.
- DOI preceded by the "doi:" prefix.
- DOI URL using the legacy dx.doi.org resolver.
- Any supported representation surrounded by whitespace.

**Acceptance Criteria:**

FR-002-AC-01:

- Given the DOI input field is available,
- When the user submits a DOI in any supported representation,
- Then the system accepts that representation for normalization and syntax validation.

FR-002-AC-02:

- Given the DOI input field is available,
- When the user submits a publication title or a regular publisher webpage URL instead of a supported DOI representation,
- Then the system does not accept the input as a valid DOI.


#### FR-003: Search Submission

**Description:** The system shall allow the user to explicitly submit a publication search through the search interface.

**Rationale:** Explicit submission prevents unintended retrieval requests while the user is entering or modifying a DOI.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** FR-001.

**Verification Method:** Functional testing and user interface inspection.

**Acceptance Criteria:**

FR-003-AC-01:

- Given the search interface is available,
- When the user clicks the Search button,
- Then the system initiates input processing.

FR-003-AC-02:

- Given the search interface is available,
- When the user presses Enter while interacting with the DOI input field,
- Then the system initiates input processing.

FR-003-AC-03:

- Given the search interface is available,
- When the user modifies the DOI input without submitting the search,
- Then the system does not initiate input processing or external information retrieval.


#### FR-004: DOI Normalization

**Description:** The system shall normalize supported DOI representations into a consistent internal DOI representation without altering the identity of the submitted DOI.

**Rationale:** Consistent DOI representations facilitate publication identification, reduce unnecessary variation in input processing, and support reliable information retrieval.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** FR-002, FR-003.

**Verification Method:** Unit testing and functional testing.

**Normalization rules:**

- Remove surrounding whitespace.
- Remove recognized DOI URL prefixes.
- Remove the recognized "doi:" prefix.
- Remove explicitly supported leading punctuation preceding a recognizable DOI representation.
- Convert ASCII uppercase letters to lowercase.
- Preserve internal and trailing punctuation.
- Do not automatically reconstruct, complete, or guess a DOI.

Normalization shall be idempotent.

**Acceptance Criteria:**

FR-004-AC-01:

- Given equivalent supported representations of the same DOI,
- When normalization is performed,
- Then each representation produces the same normalized DOI.

FR-004-AC-02:

- Given a DOI representation containing surrounding whitespace,
- When normalization is performed,
- Then the surrounding whitespace is removed.

FR-004-AC-03:

- Given a DOI containing ASCII uppercase letters,
- When normalization is performed,
- Then those letters are converted to lowercase.

FR-004-AC-04:

- Given a recognizable DOI representation preceded by explicitly supported leading punctuation,
- When normalization is performed,
- Then the supported leading punctuation is removed.

FR-004-AC-05:

- Given a DOI containing internal or trailing punctuation,
- When normalization is performed,
- Then the internal and trailing punctuation is preserved.

FR-004-AC-06:

- Given an incomplete or malformed DOI,
- When normalization is performed,
- Then the system does not attempt to reconstruct or guess the intended DOI.

FR-004-AC-07:

- Given an already normalized DOI,
- When normalization is performed again,
- Then the resulting DOI remains unchanged.

**Outstanding Feasibility Considerations:**

- Establish the exact supported leading punctuation characters.
- Establish appropriate handling of URL-encoded DOI characters.
- Verify normalization rules against official DOI specifications.


#### FR-005: DOI Syntax Validation

**Description:** The system shall validate the syntax of the normalized DOI before initiating external publication identification.

**Rationale:** Early identification of invalid input prevents unnecessary external requests and provides users with an opportunity to correct their input.

**Traceability:** UC-001, UC-001-EF-01, UC-003, UC-003-EF-01.

**Priority:** Must have.

**Dependencies:** FR-004.

**Verification Method:** Unit testing and functional testing using valid and invalid DOI inputs.

**Validation rules:**

- Reject empty input.
- Reject input containing only whitespace.
- Reject input that does not conform to supported DOI syntax.
- Reject incomplete DOIs.
- Reject submissions containing multiple DOIs when these can be reliably identified.
- Accept structurally valid DOIs containing permitted punctuation.
- Do not interpret syntactic validity as confirmation of publication existence.

**Acceptance Criteria:**

FR-005-AC-01:

- Given an empty or whitespace-only submission,
- When syntax validation is performed,
- Then the input is classified as invalid.

FR-005-AC-02:

- Given a malformed or incomplete DOI,
- When syntax validation is performed,
- Then the input is classified as invalid.

FR-005-AC-03:

- Given an input containing multiple identifiable DOIs,
- When syntax validation is performed,
- Then the input is classified as invalid because multiple DOIs were submitted.

FR-005-AC-04:

- Given a DOI that conforms to the supported syntax,
- When syntax validation is performed,
- Then the DOI is accepted for publication identification.

FR-005-AC-05:

- Given a structurally valid DOI containing permitted punctuation,
- When syntax validation is performed,
- Then the DOI is accepted for publication identification.

FR-005-AC-06:

- Given an input that fails syntax validation,
- When validation is completed,
- Then no external publication identification or information retrieval requests are initiated.

**Outstanding Feasibility Considerations:**

- Establish validation rules against official DOI specifications.
- Determine how multiple DOI submissions can be reliably distinguished from unusual but valid individual DOIs.


#### FR-006: Invalid Input Notification

**Description:** The system shall communicate DOI input validation failures through an explanatory error notification.

**Rationale:** Users require clear feedback explaining why a publication search cannot proceed and how to correct their input.

**Traceability:** UC-001-EF-01, UC-003-EF-01.

**Priority:** Must have.

**Dependencies:** FR-005.

**Verification Method:** Functional testing and user interface inspection.

**Error messages:**

Empty or invalid DOI:

"No valid DOI was entered. Please try again."

Multiple identifiable DOIs:

"Please enter one DOI at a time."

**Acceptance Criteria:**

FR-006-AC-01:

- Given an empty or invalid DOI submission,
- When syntax validation fails,
- Then the system displays the corresponding invalid DOI error message.

FR-006-AC-02:

- Given a submission containing multiple identifiable DOIs,
- When syntax validation fails for this reason,
- Then the system displays the specific multiple DOI error message.

FR-006-AC-03:

- Given that an input validation error has occurred,
- When the error notification is displayed,
- Then the notification includes red visual styling, an error icon, and explanatory text.

FR-006-AC-04:

- Given that an input validation error has occurred,
- When the error notification is displayed,
- Then the original user-provided input remains unchanged and visible within the input field.


#### FR-007: Input Correction and Resubmission

**Description:** The system shall allow users to modify and resubmit their original input following a DOI validation failure.

**Rationale:** Users should be able to recover from input errors without restarting the application or re-entering the entire identifier.

**Traceability:** UC-001-EF-01, UC-003-EF-01.

**Priority:** Must have.

**Dependencies:** FR-001, FR-003, FR-005, FR-006.

**Verification Method:** Functional testing.

**Acceptance Criteria:**

FR-007-AC-01:

- Given an input validation error is displayed,
- When the user modifies the DOI input,
- Then the existing input validation error is dismissed.

FR-007-AC-02:

- Given the user is modifying an input following a validation failure,
- When the input is edited without submission,
- Then the system does not perform syntax validation or initiate external information retrieval.

FR-007-AC-03:

- Given the user has modified the input following a validation failure,
- When the user resubmits the search,
- Then the system performs normalization and syntax validation again.

FR-007-AC-04:

- Given the corrected input passes syntax validation,
- When the input processing stage is completed,
- Then the system proceeds to publication identification.

FR-007-AC-05:

- Given the corrected input fails syntax validation,
- When validation is completed,
- Then the system displays the applicable input validation error notification.

### 5.2 Publication Identification

#### FR-008: DOI-Based Publication Identification

**Description:** The system shall attempt to identify a publication associated with a syntactically valid, normalized DOI using eligible external information providers.

**Rationale:** Establishing publication identity is necessary before retrieving and attributing bibliographic metadata and open science evidence.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** FR-004, FR-005.

**Verification Method:** Integration testing and functional testing.

**Retrieval strategy:**

- Consult eligible publication identification providers sequentially according to an established priority order.
- Proceed to the next eligible provider when the current provider cannot reliably identify the publication.
- Terminate the publication identification stage once publication identity has been established.
- Retain the identification outcomes of all consulted providers.
- Handle temporary failures and access restrictions according to the applicable error handling requirements.

**Acceptance Criteria:**

FR-008-AC-01:

- Given a normalized DOI has passed syntax validation,
- When publication identification begins,
- Then the system consults the highest-priority eligible identification provider.

FR-008-AC-02:

- Given the current provider cannot reliably identify the publication,
- When its identification attempt concludes,
- Then the system consults the next eligible provider, if available.

FR-008-AC-03:

- Given a provider successfully identifies the requested publication,
- When publication identity is established,
- Then the system concludes the identification stage and proceeds to subsequent information retrieval.

FR-008-AC-04:

- Given no consulted provider has reliably identified the publication,
- When all eligible identification attempts have concluded,
- Then the system determines the applicable unsuccessful identification outcome.

FR-008-AC-05:

- Given one or more identification providers have been consulted,
- When the identification stage concludes,
- Then the system retains the individual identification outcomes of those providers.

**Outstanding Feasibility Considerations:**

- Identify eligible publication identification providers.
- Establish provider priority order.
- Investigate provider-specific access restrictions and limitations.
- Determine appropriate provider-specific identification mechanisms.


#### FR-009: Publication Identity Verification

**Description:** The system shall verify that a retrieved publication record corresponds to the requested DOI before accepting it as an identified publication.

**Rationale:** Publication identity verification prevents the incorrect attribution of bibliographic information and open science practices to unrelated publications.

**Traceability:** UC-001, UC-001-EF-06, UC-003.

**Priority:** Must have.

**Dependencies:** FR-004, FR-008.

**Verification Method:** Unit testing, integration testing, and functional testing.

**Verification rules:**

- Normalize returned DOI identifiers before comparison.
- Accept publication records containing a DOI that matches the requested normalized DOI.
- Reject publication records containing a DOI that does not match the requested DOI.
- Conditionally accept records without an explicitly returned DOI when a reliable provider-specific mechanism establishes publication identity.
- Do not interpret receipt of a response to a DOI query alone as sufficient identity verification.
- Classify records for which publication identity cannot be established as unverified.
- Exclude mismatched and unverified records from the publication profile.
- Retain the source and reason for unsuccessful identity verification.

**Acceptance Criteria:**

FR-009-AC-01:

- Given a provider returns a publication record containing a DOI,
- When the returned DOI is normalized and compared with the requested DOI,
- Then the system accepts the record if the identifiers match.

FR-009-AC-02:

- Given a provider returns a publication record containing a different DOI,
- When publication identity verification is performed,
- Then the system rejects the record as an identity mismatch.

FR-009-AC-03:

- Given a provider returns a publication record without an explicit DOI,
- When a reliable provider-specific identity verification mechanism establishes that the record corresponds to the requested DOI,
- Then the system conditionally accepts the record.

FR-009-AC-04:

- Given a provider returns a publication record without an explicit DOI,
- When no reliable alternative identity verification mechanism is available,
- Then the system classifies the record as unverified.

FR-009-AC-05:

- Given a publication record is mismatched or unverified,
- When publication identity verification concludes,
- Then the system excludes the record from the publication profile.

FR-009-AC-06:

- Given publication identity verification is unsuccessful,
- When the verification attempt concludes,
- Then the system retains the source and reason for the verification failure.

FR-009-AC-07:

- Given publication identity verification is unsuccessful,
- When another eligible identification provider is available,
- Then the system continues publication identification according to FR-008.

**Outstanding Feasibility Considerations:**

- Establish reliable identity verification mechanisms for each supported provider.
- Determine how provider-specific identifiers and response structures can support conditional acceptance.


#### FR-010: Publication Identification Outcome

**Description:** The system shall determine an explicit publication identification outcome based on the results of the consulted identification providers.

**Rationale:** Distinguishing unsuccessful identification from technical or verification failures prevents misleading conclusions about publication existence.

**Traceability:** UC-001, UC-001-EF-02, UC-001-EF-03, UC-001-EF-04, UC-001-EF-05, UC-001-EF-06, UC-003-EF-02.

**Priority:** Must have.

**Dependencies:** FR-008, FR-009.

**Verification Method:** Unit testing, integration testing, and functional testing.

**Supported identification outcomes:**

- Identified: Publication identity has been reliably established.
- Not found: All eligible identification providers successfully report that no matching publication was found.
- Unverified: Retrieved publication information cannot be reliably associated with the requested DOI.
- Technical failure: Technical problems prevent reliable publication identification.
- Access restricted: External access restrictions prevent reliable publication identification.
- Inconclusive: A combination of unsuccessful provider outcomes prevents reliable publication identification.

**Outcome determination rules:**

- Successful identification by at least one eligible provider establishes the overall identification outcome as identified.
- A not found outcome requires successful consultation of all eligible identification providers without identifying a matching publication.
- Technical failures, access restrictions, and verification failures shall not be interpreted as evidence that the publication does not exist.
- When all unsuccessful provider outcomes fall within the same failure category, the corresponding overall outcome shall be assigned.
- When different unsuccessful outcome categories are present and no publication has been reliably identified, the overall outcome shall be inconclusive.
- Individual provider outcomes shall remain available regardless of the overall identification outcome.

**Acceptance Criteria:**

FR-010-AC-01:

- Given at least one eligible provider reliably identifies the requested publication,
- When the overall identification outcome is determined,
- Then the system classifies the publication as identified.

FR-010-AC-02:

- Given all eligible identification providers successfully report no matching publication,
- When the overall identification outcome is determined,
- Then the system classifies the publication as not found.

FR-010-AC-03:

- Given all consulted providers return information that cannot be reliably associated with the requested DOI,
- When the overall identification outcome is determined,
- Then the system classifies the publication as unverified.

FR-010-AC-04:

- Given all consulted providers experience unresolved technical failures,
- When the overall identification outcome is determined,
- Then the system classifies the outcome as a technical failure.

FR-010-AC-05:

- Given access restrictions prevent identification through all eligible providers,
- When the overall identification outcome is determined,
- Then the system classifies the outcome as access restricted.

FR-010-AC-06:

- Given publication identity has not been established and different unsuccessful provider outcome categories are present,
- When the overall identification outcome is determined,
- Then the system classifies the outcome as inconclusive.

FR-010-AC-07:

- Given publication identification is unsuccessful,
- When the identification stage concludes,
- Then the system does not generate a publication profile from unverified information.

FR-010-AC-08:

- Given an overall publication identification outcome has been established,
- When the identification stage concludes,
- Then the individual outcomes of all consulted providers remain available.


#### FR-011: Publication Identification Failure Notification

**Description:** The system shall communicate unsuccessful publication identification outcomes through explanatory notifications and accessible retrieval details.

**Rationale:** Users require meaningful feedback about unsuccessful publication identification, including information that distinguishes an unsuccessful search from technical limitations.

**Traceability:** UC-001-EF-02, UC-001-EF-03, UC-001-EF-04, UC-001-EF-05, UC-001-EF-06, UC-003-EF-02.

**Priority:** Must have.

**Dependencies:** FR-008, FR-009, FR-010.

**Verification Method:** Functional testing and user interface inspection.

**User-facing notifications:**

Not found:

"OpenTrace could not locate a publication associated with this DOI. Please check the DOI or try accessing the publication directly."

Unverified:

"Publication information was retrieved, but OpenTrace could not verify that it corresponds to the submitted DOI."

Technical failure:

"OpenTrace is currently unable to retrieve information associated with this DOI. Please try again later."

Access restricted:

"Automated access to one or more information sources is restricted. You may attempt to access the sources directly."

Inconclusive:

"OpenTrace could not reliably identify the publication associated with this DOI. See the retrieval details below."

**Presentation rules:**

- Display the notification corresponding to the overall identification outcome.
- Retain the original user-provided input in the editable search field.
- Provide a clickable DOI resolver link based on the normalized DOI.
- Open external links in a new browser tab.
- Provide an expandable retrieval details section.
- Display the retrieval details section in a collapsed state initially.
- Identify all consulted providers and their respective identification outcomes within the expanded section.
- Communicate individual retrieval and verification failures using human-readable descriptions.
- Provide links to restricted information sources where available.
- Where safely displayable, retain retrieved but unverified information separately from verified publication information, accompanied by the applicable warning.
- Where the submitted DOI ends in potentially accidental punctuation and identification is unsuccessful, suggest that the user checks whether the punctuation belongs to the original DOI.
- Do not automatically modify or resubmit the DOI based on this suggestion.
- Do not display raw technical errors, stack traces, or complete API responses to the user.

**Acceptance Criteria:**

FR-011-AC-01:

- Given publication identification has concluded unsuccessfully,
- When the system presents the identification outcome,
- Then the corresponding user-facing notification is displayed.

FR-011-AC-02:

- Given publication identification has concluded unsuccessfully,
- When the notification is displayed,
- Then the original user-provided input remains visible and editable.

FR-011-AC-03:

- Given publication identification has concluded unsuccessfully,
- When the notification is displayed,
- Then a clickable resolver link corresponding to the normalized DOI is available.

FR-011-AC-04:

- Given an unsuccessful identification notification is displayed,
- When the retrieval details section is initially presented,
- Then the section is collapsed.

FR-011-AC-05:

- Given an unsuccessful identification notification is displayed,
- When the user expands the retrieval details section,
- Then the system displays all consulted providers and their respective identification outcomes.

FR-011-AC-06:

- Given one or more consulted providers experienced retrieval or verification failures,
- When the user expands the retrieval details section,
- Then the system communicates the reasons for those failures using human-readable descriptions.

FR-011-AC-07:

- Given automated access to an information source was restricted,
- When the user inspects the retrieval details,
- Then a direct link to the restricted source is displayed where available.

FR-011-AC-08:

- Given the user follows an external link,
- When the external destination is opened,
- Then it opens in a new browser tab without replacing the OpenTrace interface.

FR-011-AC-09:

- Given unsuccessful publication identification involved retrieved but unverified information,
- When the user inspects the retrieval details,
- Then safely displayable unverified information is presented separately with a verification warning and its source.

FR-011-AC-10:

- Given publication identification is unsuccessful and the DOI ends in potentially accidental punctuation,
- When the identification notification is displayed,
- Then the system suggests checking whether the punctuation is part of the original DOI without automatically modifying the input.

FR-011-AC-11:

- Given an unsuccessful publication identification outcome,
- When retrieval details are displayed,
- Then raw technical errors, stack traces, and complete API responses are not exposed to the user.

**Outstanding Feasibility Considerations:**

- Establish which diagnostic information can safely be displayed.
- Determine provider-specific human-readable outcome descriptions.
- Establish which trailing punctuation characters should trigger the corrective suggestion.

### 5.3 Bibliographic Metadata Retrieval

#### FR-012: Bibliographic Metadata Retrieval

**Description:** The system shall retrieve supported bibliographic metadata associated with an identified publication.

**Rationale:** Bibliographic metadata provides the context necessary for users to identify the publication and interpret its associated open science evidence.

**Traceability:** UC-001, UC-001-AF-01, UC-003.

**Priority:** Must have.

**Dependencies:** FR-008, FR-009, FR-010.

**Verification Method:** Integration testing and functional testing.

**Supported metadata fields:**

- DOI.
- Publication title.
- Authors, including their original authorship order.
- Publication year.
- Abstract.
- Journal or publication venue.
- Publication type.

**Retrieval rules:**

- Retrieve metadata only from records that can be reliably associated with the identified publication.
- Prioritize metadata associated with the authoritative publication record.
- Reuse previously retrieved bibliographic metadata where appropriate.
- Retrieve additional bibliographic metadata when required fields remain unavailable.
- Do not require all supported fields to be available for publication profile generation.

**Acceptance Criteria:**

FR-012-AC-01:

- Given publication identity has been established,
- When bibliographic metadata retrieval begins,
- Then the system attempts to obtain the supported metadata fields.

FR-012-AC-02:

- Given bibliographic metadata was already obtained during publication identification,
- When bibliographic metadata retrieval begins,
- Then the system reuses eligible previously retrieved metadata.

FR-012-AC-03:

- Given an authoritative publication record is accessible,
- When bibliographic metadata is retrieved,
- Then the system prioritizes information associated with that record.

FR-012-AC-04:

- Given a retrieved publication record contains an ordered list of authors,
- When bibliographic metadata is processed,
- Then the original authorship order is preserved.

FR-012-AC-05:

- Given publication identity has been established but some bibliographic metadata fields are unavailable,
- When metadata retrieval concludes,
- Then publication profile generation may proceed.

**Outstanding Feasibility Considerations:**

- Identify accessible sources of authoritative publication metadata.
- Determine how authoritative publication records can be identified.
- Investigate metadata availability across publication types.
- Investigate restrictions associated with retrieving and displaying abstracts.
- Determine appropriate fallback metadata providers.


#### FR-013: Metadata Standardization

**Description:** The system shall convert retrieved bibliographic metadata into a consistent internal representation while preserving its original meaning.

**Rationale:** External information providers may use different field names, data types, structures, and terminology to represent equivalent information.

**Traceability:** UC-001, UC-003.

**Priority:** Must have.

**Dependencies:** FR-012.

**Verification Method:** Unit testing and integration testing.

**Standardization rules:**

- Map provider-specific metadata fields to the corresponding internal metadata fields.
- Convert metadata values into their expected internal data types where appropriate.
- Preserve the original meaning of retrieved information.
- Preserve authorship order.
- Standardize publication type terminology only when the meanings of the respective categories are demonstrably equivalent.
- Do not infer missing metadata values during standardization.
- Temporarily retain original retrieved metadata alongside its standardized representation.
- Do not require permanent storage of the original or standardized metadata.

**Acceptance Criteria:**

FR-013-AC-01:

- Given different providers use different field names for equivalent metadata,
- When standardization is performed,
- Then equivalent fields are mapped to the same internal metadata field.

FR-013-AC-02:

- Given a retrieved metadata value uses a different but compatible data type,
- When standardization is performed,
- Then the value is converted into the expected internal data type without changing its meaning.

FR-013-AC-03:

- Given a retrieved author list has an established authorship order,
- When standardization is performed,
- Then the original authorship order is preserved.

FR-013-AC-04:

- Given equivalent publication type categories are retrieved from different providers,
- When standardization is performed,
- Then equivalent categories are mapped to a consistent internal category.

FR-013-AC-05:

- Given a publication type cannot be reliably mapped to a standardized category,
- When standardization is performed,
- Then the system does not assign an unsupported category.

FR-013-AC-06:

- Given bibliographic metadata has been standardized,
- When the current search remains active,
- Then the original retrieved metadata remains internally available alongside its standardized representation.

**Outstanding Feasibility Considerations:**

- Define the internal bibliographic metadata schema.
- Establish provider-specific field mappings.
- Establish publication type mappings.
- Determine appropriate metadata formatting and type conversion rules.


#### FR-014: Metadata Consolidation

**Description:** The system shall consolidate available bibliographic metadata into a single publication record while preserving the provenance of each included field.

**Rationale:** A consolidated publication record provides users with coherent bibliographic information without requiring them to inspect multiple external records.

**Traceability:** UC-001, UC-001-AF-01, UC-001-AF-03, UC-003.

**Priority:** Must have.

**Dependencies:** FR-012, FR-013.

**Verification Method:** Unit testing, integration testing, and functional testing.

**Consolidation rules:**

- Prioritize information associated with the authoritative publication record.
- Consult additional eligible metadata providers when authoritative metadata is inaccessible or supported fields remain unavailable.
- Reuse eligible metadata obtained during other retrieval operations.
- Combine complementary information at the field level.
- Do not overwrite available metadata values with missing values.
- Treat the author list as a single ordered metadata field.
- Do not combine individual authors from different author lists.
- Retain the source of each included metadata field.
- Retain contradictory metadata encountered during ordinary retrieval according to FR-016.
- Do not actively retrieve redundant bibliographic metadata solely to identify potential contradictions.

**Acceptance Criteria:**

FR-014-AC-01:

- Given the authoritative publication record provides the supported metadata fields,
- When metadata consolidation is performed,
- Then the system uses the available authoritative metadata.

FR-014-AC-02:

- Given authoritative publication metadata is incomplete or inaccessible,
- When another eligible metadata provider is available,
- Then the system may retrieve supplementary bibliographic metadata.

FR-014-AC-03:

- Given complementary metadata is available from eligible verified publication records,
- When consolidation is performed,
- Then the system combines the available metadata at the field level.

FR-014-AC-04:

- Given an existing metadata field contains a value and another record provides no value for that field,
- When consolidation is performed,
- Then the existing metadata value is preserved.

FR-014-AC-05:

- Given different providers return author lists for the same publication,
- When consolidation is performed,
- Then the system treats each author list as a single ordered field without combining individual authors across lists.

FR-014-AC-06:

- Given bibliographic metadata has been consolidated,
- When consolidation concludes,
- Then the source associated with each included metadata field remains available.

FR-014-AC-07:

- Given all supported metadata fields have been obtained,
- When no other retrieval requirement necessitates additional bibliographic metadata,
- Then the system does not initiate additional requests solely to identify contradictory metadata.

**Outstanding Feasibility Considerations:**

- Establish the criteria for identifying authoritative metadata.
- Establish the priority order of fallback metadata providers.
- Determine how field-level provenance will be represented internally.


#### FR-015: Missing and Incomplete Metadata

**Description:** The system shall preserve available bibliographic metadata and explicitly communicate unavailable metadata fields.

**Rationale:** Bibliographic metadata may be incomplete because information is not supplied by external providers or because retrieval is unsuccessful. Missing information should not prevent users from inspecting otherwise available publication information.

**Traceability:** UC-001-AF-01, UC-001-EF-03, UC-001-EF-05, UC-003.

**Priority:** Must have.

**Dependencies:** FR-012, FR-013, FR-014.

**Verification Method:** Functional testing and user interface inspection.

**Handling rules:**

- Preserve all eligible successfully retrieved bibliographic metadata.
- Do not invent, estimate, or infer missing bibliographic information.
- Allow publication profile generation when publication identity has been established despite incomplete bibliographic metadata.
- Distinguish unavailable information from information that could not be retrieved because of technical failures or access restrictions.
- Display every supported bibliographic metadata field, regardless of availability.
- Display field-specific placeholders when metadata is unavailable.
- Provide detailed explanations of metadata availability and retrieval limitations in the expandable bibliographic metadata sources section.

**Example placeholders:**

- Title unavailable.
- Authors unavailable.
- Publication year unavailable.
- Abstract unavailable.
- Journal or publication venue unavailable.
- Publication type unavailable.

**Acceptance Criteria:**

FR-015-AC-01:

- Given publication identity has been established and one or more bibliographic metadata fields are unavailable,
- When the publication profile is generated,
- Then the system retains all available eligible metadata.

FR-015-AC-02:

- Given a bibliographic metadata field remains unavailable,
- When metadata processing concludes,
- Then the system does not generate an inferred or estimated replacement value.

FR-015-AC-03:

- Given publication identity has been established despite incomplete bibliographic metadata,
- When publication profile generation begins,
- Then missing metadata does not independently prevent profile generation.

FR-015-AC-04:

- Given a supported bibliographic metadata field has no available value,
- When the publication profile is displayed,
- Then the field remains represented through an appropriate field-specific placeholder.

FR-015-AC-05:

- Given a metadata field is unavailable from successfully consulted providers,
- When the user inspects the bibliographic metadata sources section,
- Then the system communicates that the information was not available from those providers.

FR-015-AC-06:

- Given technical failures or access restrictions prevented metadata retrieval,
- When the user inspects the bibliographic metadata sources section,
- Then the applicable retrieval limitations are communicated.

FR-015-AC-07:

- Given a publication profile contains incomplete bibliographic metadata,
- When the profile is initially displayed,
- Then detailed explanations of missing information remain within the initially collapsed bibliographic metadata sources section.


#### FR-016: Contradictory Bibliographic Metadata

**Description:** The system shall handle contradictory bibliographic metadata encountered during ordinary information retrieval without unnecessarily complicating the main publication profile.

**Rationale:** External providers may return differing metadata values for the same publication. Prioritizing authoritative metadata supports coherent presentation while retaining contradictory information preserves transparency.

**Traceability:** UC-001-AF-03, UC-003.

**Priority:** Must have.

**Dependencies:** FR-009, FR-013, FR-014.

**Verification Method:** Unit testing, functional testing, and user interface inspection.

**Conflict handling rules:**

- Do not actively consult additional bibliographic metadata providers solely to identify contradictions.
- Distinguish equivalent standardized values from genuinely conflicting values.
- Prioritize the value associated with the authoritative publication record.
- Where authoritative metadata is unavailable, select the preferred value according to the established fallback provider priority.
- Retain conflicting values and their associated provenance.
- Display the preferred value within the main publication profile.
- Display a warning icon and explanatory text indicating the presence of conflicting metadata.
- Present competing values within the expandable bibliographic metadata sources section.
- Identify the preferred value and its associated source.
- Do not represent a preferred value as independently verified solely because its source has priority.
- Do not attempt to independently resolve bibliographic metadata contradictions within the MVP.

**Acceptance Criteria:**

FR-016-AC-01:

- Given different retrieved metadata representations are equivalent after standardization,
- When the metadata values are compared,
- Then the system does not classify the equivalent values as contradictory.

FR-016-AC-02:

- Given conflicting metadata values are encountered during ordinary retrieval and an authoritative value is available,
- When metadata consolidation is performed,
- Then the authoritative value is selected as the preferred value.

FR-016-AC-03:

- Given conflicting metadata values are encountered and no authoritative value is available,
- When metadata consolidation is performed,
- Then the preferred value is selected according to the established fallback provider priority.

FR-016-AC-04:

- Given contradictory bibliographic metadata has been identified,
- When metadata consolidation concludes,
- Then the conflicting values and their associated sources remain available.

FR-016-AC-05:

- Given a bibliographic metadata field contains conflicting values,
- When the publication profile is displayed,
- Then the preferred value is displayed alongside a conflict warning.

FR-016-AC-06:

- Given contradictory metadata is associated with a publication profile,
- When the user expands the bibliographic metadata sources section,
- Then the competing values and their respective sources are displayed.

FR-016-AC-07:

- Given a preferred metadata value has been selected according to source priority,
- When the user inspects its provenance,
- Then the system identifies the preferred value without implying that the contradiction has been independently resolved.

**Outstanding Feasibility Considerations:**

- Establish criteria for distinguishing equivalent metadata from contradictory metadata.
- Establish appropriate handling of differing publication dates and publication years.
- Determine how authoritative publication records and fallback provider priorities will be identified.

## 6. Assumptions and Constraints
### Preliminary Open Science Indicator Selection

The following open science indicators are candidates for inclusion in the MVP, listed in their intended display order:

1. Open access
2. Preregistration
3. Registered Report
4. Preprint
5. Open materials
6. Open analysis code
7. Open data

Open peer review is provisionally deferred to a future release. If included, it will appear after open data.

The final selection of supported indicators will depend on the availability, accessibility, and reliability of relevant information sources, as established during feasibility analysis.

## 7. Outstanding Feasibility Questions