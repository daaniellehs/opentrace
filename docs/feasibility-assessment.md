# OpenTrace: Technical Feasibility Assessment

## 1. Purpose

This assessment investigates the technical feasibility of the
OpenTrace minimum viable product (MVP) and informs the selection
of information sources, retrieval mechanisms, and software
architecture.

The assessment focuses on identifying a technically achievable
approach to retrieving and presenting publicly available evidence
of open science practices within the available development time.

## 2. Experimental Approach

A purposive sample of 12 publications from different publishers
was used to investigate bibliographic metadata availability,
open science evidence retrieval, and manuscript accessibility.

Additional experiments were conducted on individual publications
and associated research repositories to investigate specific
retrieval mechanisms.

The OpenAIRE experiment included an additional reference
publication and a positive control with known supplementary
datasets, bringing its sample to 14 publications.

The experiments were implemented in Python and are maintained
in the `experiments/` directory.

The experiments are exploratory and do not establish
representative coverage, information accuracy, or the validity
of automated open science classifications.

## 3. Experimental Findings

### 3.1 Crossref

- Successful retrieval for 12 of 12 publications.
- All mandatory bibliographic metadata fields available
  for all publications.
- Abstracts available for 10 of 12 publications.
- Licensing information and full-text links available
  for the individually investigated publication.
- Associated research outputs were not consistently
  identifiable through the retrieved metadata.

### 3.2 Publisher API

The Elsevier API was investigated using a single publication.

- Publication metadata and explicit open access information
  were successfully retrieved through an XML response.
- The response did not contain the full manuscript.
- Rate limiting was encountered.

Publisher-specific integrations introduce additional dependencies
and retrieval mechanisms that may vary between publishers.

### 3.3 OpenAlex

- Successful retrieval for 12 of 12 publications.
- All mandatory bibliographic metadata fields available
  for all publications.
- Abstracts available for 11 of 12 publications.
- Open access classifications available for all publications.
- Potential preprints identified for 6 publications.
- PDF links classified as published versions identified
  for 9 publications.
- An associated OSF registration link was identified
  within the abstract of an individually investigated publication.

OpenAlex demonstrated the broadest coverage of the information
required by the MVP among the investigated metadata providers.

Further investigation demonstrated that individual publications
may have multiple associated manuscript locations, including
published versions, accepted manuscripts, and preprints [11].

OpenAlex's open access classification may reflect the
availability of alternative manuscript versions, including
preprints, even when the publisher's version is restricted [10].

#### 3.3.1 OpenAlex Content API

The OpenAlex Content API was investigated as an alternative
to retrieving manuscripts directly from publisher websites.

The API provides access to available manuscript representations
in PDF and machine-readable TEI XML generated through GROBID [12].

An exploratory request for publication
10.1016/j.chbr.2024.100410 demonstrated:

- Successful authenticated retrieval of GROBID XML.
- Reported availability of both XML and PDF representations.
- Extraction of 100 paragraphs containing 56,490 characters.
- Identification of manuscript sections and headings.
- Identification of explicit preregistration statements.
- Identification of data and code availability statements.
- Identification of associated OSF repository links.

The structured XML representation facilitates targeted
evidence extraction and reduces dependence on PDF text
extraction and publisher-specific retrieval mechanisms.

The experiment demonstrated technical feasibility for one
publication. Coverage across publications and publishers
requires further investigation.

Successful XML retrieval does not independently establish
manuscript completeness, extraction accuracy, or publication
version.

Subsequent availability testing across 14 publications
identified XML and PDF representations for the same nine
publications (64.3%). No publication offered exclusively
PDF content.

Among the 11 publications classified as open access,
nine had available XML representations (81.8%).

These results concern reported availability and do not
establish successful retrieval or extraction.

Independent retrieval of publicly accessible preprint
manuscripts is deferred to future development.

During subsequent application testing, a discrepancy was identified
between OpenAlex metadata and publisher-reported accessibility.
For [Simmons et al. (2011)](https://doi.org/10.1177/0956797611417632),
OpenAlex classified the publication as closed, although the publisher
provided free access to the full article.

This observed false negative demonstrates that external open access
classifications may underestimate actual accessibility. The underlying
cause of the discrepancy could not be established.

OpenTrace therefore presents closed classifications as
"No open access identified" and retains the original provider
classification and source information.

### 3.4 Direct PDF Retrieval

The first available published-version PDF link was tested
for each eligible publication.

- Three of nine identified PDF links returned PDF content.
- Four requests returned HTTP 403 responses.
- Two requests returned HTML instead of PDF content.
- Three publications had no identified published-version PDF link.

The findings demonstrate that open access status does not
guarantee programmatic manuscript accessibility.

The potential improvement in coverage through alternative
manuscript locations, accepted manuscripts, and preprints
remains to be established.

### 3.5 PDF Text Extraction

PDF text extraction was investigated using the Python library
`pypdf`.

- Readable text was successfully extracted from all three
  accessible PDFs.
- Keyword searches identified potentially relevant terminology
  and repository links.
- Keyword occurrences alone were insufficient to establish
  adoption of an open science practice.
- Manuscript version classifications provided by external
  information sources may be ambiguous.

PDF text extraction was technically feasible for the accessible
documents, although extraction completeness and accuracy were
not independently validated.

### 3.6 Europe PMC

- Matching publication records identified for 7 of 12 publications.
- Abstracts available for 7 of 12 publications.
- PMCIDs identified for 3 publications.
- No successful full-text XML retrieval.
- Two XML requests resulted in timeouts.
- One XML request returned HTTP 503.

Temporary service failures prevent definitive conclusions about
full-text availability. The experiment demonstrated limited
additional benefits within the experimental sample.

### 3.7 Open Science Framework (OSF)

The OSF API was investigated using a registration link identified
through publication metadata retrieved from OpenAlex.

- Public registration metadata successfully retrieved.
- Registration type, timestamp, and registration responses available.
- Original research project identified through the
  `registered_from` relationship.
- Associated project file listings successfully retrieved.
- Different OSF resource types required different API endpoints.

The experiment demonstrated the feasibility of retrieving
registration evidence and discovering associated research
outputs through identified OSF links.

File names alone were insufficient to establish the nature,
quality, or completeness of shared research outputs.

Independent verification of preregistration timing relative
to data collection and analysis was outside the scope of
the experiment.

### 3.8 DataCite

The DataCite REST API was investigated for discovering research
outputs through reverse DOI searches using related identifiers.

Retrieval attempts were unsuccessful during the experiment.
Consequently, no conclusions could be drawn regarding coverage
or suitability.

Direct integration is deferred. OpenAIRE incorporates DataCite
metadata, although their respective coverage may differ.

### 3.9 OpenAIRE ScholeXplorer

ScholeXplorer was investigated as a supplementary mechanism
for discovering research outputs independently of manuscript
accessibility.

The experimental sample included 13 reference publications
and one positive control with known supplementary datasets.

Incoming relationships were investigated for datasets,
software, and other research products.

| Finding | Result |
|---|---:|
| Publications investigated | 14 |
| Publications with retrieved relationships | 5 |
| Retrieved relationships | 50 |
| Supplementary relationships | 6 |
| Citation relationships | 42 |
| Similarity relationships | 1 |
| Compilation relationships | 1 |

Two additional relationships remained unexamined due to
pagination.

Supplementary relationships were identified for two of the
13 reference publications and the positive control. All four
known supplementary datasets associated with the positive
control were successfully identified.

No explicitly supplementary software relationships were
identified. Several software packages were classified as
datasets, and known OSF resources were not consistently
identified.

The experiment demonstrated that relationship semantics are
essential for distinguishing supplementary research outputs
from citations and similarity-based associations.

Resource classifications alone are insufficient to establish
the availability of research data, analysis code, or materials.

ScholeXplorer remains a potential supplementary source for
future evidence discovery.

### 3.10 Operational Constraints

The investigated information providers were assessed with
respect to cost, authentication requirements, rate limits,
and access restrictions.

| Provider | Cost | Authentication | Rate limits |
|---|---|---|---|
| [OpenAlex][1] | Free basic DOI lookups | Optional API key | 10 requests/s anonymously, 30 requests/s with a free key |
| [OpenAlex Content API][12] | Metered downloads within a free daily allowance of $1 | API key required | 30 requests/s with a free key, subject to daily usage limits |
| [Crossref][2] | Free public metadata | Optional contact email | 5 to 10 single-record requests/s |
| [OSF][3] | Free public resources | None for tested public resources | Unconfirmed |
| [Europe PMC][4] | Public API access | None for tested requests | Unconfirmed |
| [Elsevier][5] | Entitlement-dependent | Full-text access may require credentials | Rate limiting observed |
| [DataCite][6] | Free public metadata | Optional authentication | 500 to 3,000 requests per five minutes per IP address [7] |
| [OpenAIRE][8] | Free public metadata | Optional authentication | 60 requests/hour anonymously, 7,200 requests/hour authenticated [9] |

Provider documentation was consulted on December 21 and 22, 2026.
Operational constraints may change over time.

The experiments and provider documentation identified the
following operational constraints:

- Automated manuscript retrieval may be restricted despite
  open access publication status.
- External services may impose request rate limits and
  daily usage allowances.
- Full-text retrieval may require additional authentication
  or access entitlements.
- Repository content may be private, restricted, or embargoed.
- External services may become temporarily unavailable.
- Multiple API requests per publication may substantially
  reduce the number of publications that can be processed
  within provider usage limits.
- External information providers may impose attribution
  and reuse requirements.

The OpenAlex Content API introduces additional usage
constraints for manuscript retrieval [12][13][14].

OpenTrace will minimize unnecessary external requests through
conditional retrieval and caching of previously retrieved
metadata and extracted evidence.

Exhaustion of the available API allowance will result in
partial retrieval, preserving information obtained from
other sources.

The MVP will prioritize publicly accessible resources and
services that do not require paid subscriptions.

Application-level credentials will be managed securely
without requiring users to authenticate with external
information providers.

The application will respect access restrictions, provider
rate limits, attribution requirements, and temporary service
unavailability.

## 4. Selected Technical Approach

### 4.1 Information Sources and Retrieval Mechanisms

| Source or mechanism | Purpose | Priority |
|---|---|---|
| OpenAlex API | Bibliographic metadata, open access classification, preprint discovery and manuscript availability | Primary |
| OpenAlex Content API | Structured manuscript retrieval through GROBID XML | Primary |
| OpenAlex Content API | PDF manuscript retrieval | Fallback |
| OSF API | Registration and associated research output verification | Conditional |
| pypdf | Text extraction from accessible PDF manuscripts | Fallback |
| Crossref | Supplementary bibliographic metadata | Deferred |
| OpenAIRE ScholeXplorer | Associated research output discovery | Deferred |
| Direct external PDF retrieval | Additional manuscript retrieval | Deferred |

### 4.2 Retrieval Strategy

OpenTrace will apply the following retrieval sequence:

1. Validate and normalize the submitted DOI.
2. Check for eligible cached publication metadata and evidence.
3. Retrieve missing or expired publication metadata from
   OpenAlex.
4. Verify that the retrieved publication matches the
   requested DOI.
5. Identify open access status and available preprints.
6. Inspect the available abstract for open science evidence.
7. Determine manuscript availability using OpenAlex metadata.
8. Retrieve and process GROBID XML when available and required.
9. Attempt PDF retrieval and text extraction through the
   OpenAlex Content API when usable XML is unavailable.
10. Extract relevant statements, contextual information,
    and repository links using rule-based processing.
11. Consult supported repositories when relevant identifiers
    or links are identified.
12. Consolidate and classify the retrieved evidence.
13. Store eligible metadata and evidence for future retrieval.
14. Return the publication profile and associated evidence.

Eligible cached information will be reused to avoid unnecessary
retrieval and processing.

Manuscript retrieval will be attempted independently of
the publication's open access classification, subject to
content availability and access restrictions.

Structured XML is preferred because it preserves document
structure and facilitates targeted evidence extraction.

The first successfully retrieved manuscript containing
usable text will be used.

Where multiple manuscript versions are available within
the same format, the following order will be preferred:

1. Published version.
2. Accepted manuscript.
3. Submitted manuscript (preprint).

Manuscript format and publication version will be treated
as separate characteristics. Where the manuscript version
cannot be established, it will remain unknown.

Failure to retrieve manuscript content will not prevent
the assessment of evidence available from other sources.

Complete manuscripts will be processed in memory and
will not be persistently stored.

### 4.3 Evidence Handling

The MVP will:

- Rely on publicly accessible and traceable information.
- Adopt the reported OpenAlex open access classification.
- Identify potential preprints independently of the reported
  open access classification.
- Retain the source, format, and available manuscript version
  associated with retrieved evidence.
- Distinguish reported adoption from verified adoption.
- Require explicit evidence before indicating non-adoption.
- Preserve and communicate conflicting evidence.
- Distinguish missing evidence from unsuccessful retrieval.
- Provide references to the original information sources.
- Retain retrieval timestamps and verification status.
- Avoid inferring adoption from isolated keyword occurrences,
  ambiguous file names, or resource classifications.
- Distinguish supplementary research outputs from unrelated
  citations and similarity-based relationships.
- Respect external access restrictions and rate limits.

The assessment of individual indicators will remain conditional
on the availability of sufficient evidence.

### 4.4 Indicator Classification Decisions

#### Open Access

Open access classification will follow the status reported
by OpenAlex [10].

| OpenAlex classification | OpenTrace status |
|---|---|
| Gold | Open |
| Diamond | Open |
| Hybrid | Open |
| Bronze | Open |
| Green | Open |
| Closed | Closed |
| Missing classification | Insufficient evidence |

The original classification and available access URL will be
retained.

Reported open access does not guarantee programmatic access
to the manuscript.

#### Preregistration

Explicit statements indicating preregistration will be
treated as reported adoption.

Where an associated public registration can be identified
and its relationship to the publication established, the
existence of the registration may be verified.

Independent verification of registration timing relative
to data collection and analysis is deferred.

#### Registered Reports

Registered Report status will require explicit supporting
evidence from publication metadata, manuscript content,
or an associated information source.

The existence of a preregistration alone will not establish
Registered Report status.

#### Preprints

Potential preprint evidence will be identified when a
manuscript location meets all of the following conditions:

- Classified as a submitted manuscript.
- Reported as publicly accessible.
- Associated with an available landing page or PDF URL.

The MVP will retain qualifying locations during processing
and display the first qualifying preprint location.

The absence of a qualifying location will be interpreted as
insufficient evidence.

Open access and preprint indicators may be supported by the
same manuscript location.

#### Open Materials, Analysis Code, and Data

Open materials, analysis code, and data will be assessed as
separate indicators.

Explicit availability statements may establish reported
adoption for the corresponding indicator.

Associated repository records may provide additional
evidence of publicly accessible research outputs.

Verification will require sufficient evidence that the
identified resource is publicly accessible, associated
with the publication, and relevant to the specific indicator.

Multiple distinct resources may be associated with a
single publication.

The identification of a repository link, file name, or
resource classification alone will not establish the
availability of a particular research output.

### 4.5 Data Storage and Caching

The MVP will use relational data storage to support
structured information management, evidence traceability,
and efficient retrieval.

SQLite will serve as the relational database, with
SQLAlchemy providing database interaction and relational
modeling.

The database will support storage of:

- Publication metadata.
- Authors and publication-author relationships.
- Open science indicators.
- Evidence records.
- Source references.
- Retrieval timestamps.
- Cache expiration information.

Normalized DOIs will support publication identification
and duplicate prevention.

Previously retrieved metadata and evidence will be reused
while eligible under the configured cache expiration policy.

Expired records will be eligible for refresh. Unsuccessful
retrieval attempts will not overwrite previously successful
evidence with empty results.

Caching will reduce redundant external requests, manuscript
downloads, processing time, and consumption of provider
usage allowances.

User search histories, API credentials, and complete
manuscripts will not be stored in the database.

### 4.6 Reliability and Security

External information retrieval will incorporate:

- Explicit request timeouts.
- A maximum of three attempts for eligible transient failures.
- Respect for provider rate limits and retry instructions.
- Independent handling of retrieval failures.
- Preservation of successfully retrieved information.
- Validation of external responses and manuscript formats.
- Restrictions on downloaded file sizes and processing time.
- Safe XML parsing with external entity resolution disabled.
- Secure management of API credentials.
- Validation of external URLs and redirects.

The application will communicate retrieval limitations
without exposing credentials, internal error details,
or technical stack traces.

### 4.7 Development and Deployment

The MVP will adopt a modular application architecture
supporting independent development and testing of information
providers, evidence processing, data storage, and presentation.

The development approach will include:

- Version control through Git and GitHub.
- Automated unit and integration testing.
- Reproducible testing using mocked external responses.
- Automated code quality assessment.
- Continuous integration through GitHub Actions.
- Reproducible local execution using a Python virtual environment.
- Containerized execution using Docker.
- Persistent database storage across container restarts.
- Documented installation and configuration procedures.

Public deployment will be pursued subject to hosting
requirements, available resources, and external provider
usage constraints.

## 5. Limitations and Deferred Development

### 5.1 Known Limitations

The following limitations have been identified:

- Incomplete or inconsistent metadata supplied by external
  information providers.
- Limited programmatic accessibility of manuscripts.
- Unconfirmed coverage of the OpenAlex Content API across
  publications and disciplines.
- Dependence on external service availability, authentication,
  rate limits, and usage allowances.
- Variability in manuscript formatting and repository structures.
- Potential errors or omissions introduced during automated
  XML generation and PDF text extraction.
- Limited contextual interpretation through rule-based
  identification.
- Dependence on discoverable links between publications
  and associated research outputs.
- Potential discrepancies between manuscript versions.
- Inconsistent resource classifications across information
  providers.
- Potential differences in evidence coverage between
  publicly accessible and restricted publications.
- Potential discrepancies between cached information and
  subsequently updated external records.

These limitations may reduce evidence coverage and will be
communicated transparently where relevant.

### 5.2 Deferred Development

The following functionality is deferred to future versions:

- Advanced contextual interpretation of manuscript content.
- Natural language processing for evidence extraction.
- Independent verification of preregistration timing relative
  to data collection and analysis.
- Independent validation of ambiguous manuscript versions.
- Optical character recognition for scanned manuscripts.
- Advanced classification of repository contents.
- Advanced deduplication of research output locations.
- Comprehensive reconciliation of conflicting manuscript versions.
- Direct manuscript retrieval from additional external locations.
- Crossref fallback integration.
- Direct DataCite integration.
- OpenAIRE ScholeXplorer integration.
- Europe PMC integration.
- Publisher-specific API integrations.
- Integration with additional research repositories.
- Systematic validation of assessment accuracy and completeness.

These extensions may be reconsidered following completion
of the MVP.

### 5.3 Remaining Feasibility Questions

The following questions remain relevant to the implementation
and evaluation of the MVP:

- How frequently are XML and PDF representations available
  through the OpenAlex Content API?
- How consistently can usable manuscript content be retrieved
  and extracted across publications?
- How reliably can rule-based processing distinguish relevant
  availability statements from unrelated terminology?
- To what extent can identified OSF resources support
  independent verification?
- How effectively can caching reduce external requests
  and manuscript retrieval costs?

These questions will be investigated through targeted
experiments and implementation testing without requiring
a separate comprehensive feasibility assessment.

## 6. Feasibility Conclusion

The experiments support the technical feasibility of the
core information retrieval objectives of OpenTrace within
a restricted MVP scope.

OpenAlex provides a suitable primary information source
for bibliographic metadata, open access classification,
preprint discovery, and manuscript availability.

The OpenAlex Content API offers a promising mechanism for
structured manuscript retrieval through GROBID XML, with
PDF retrieval and text extraction serving as a fallback.

Conditional OSF integration will support the investigation
of registrations and associated research outputs.

The experiments demonstrate the importance of combining
multiple evidence sources. Publication metadata and abstracts
may contain relevant information even when manuscripts cannot
be retrieved. Conversely, manuscript content may identify
research outputs that are absent from scholarly metadata
and relationship databases.

Relational data storage and caching are expected to improve
retrieval efficiency, evidence traceability, and management
of external provider usage allowances.

The principal technical limitation remains the availability
and accessibility of publication-specific evidence.
Comprehensive coverage of all open science indicators
cannot be guaranteed.

The MVP will prioritize:

- Functional end-to-end DOI retrieval.
- Structured manuscript retrieval and evidence extraction.
- Transparent presentation of available evidence.
- Relational data management and caching.
- Reliable handling of incomplete information and retrieval
  failures.
- Maintainable and modular application design.
- Automated testing and continuous integration.
- Reproducible and containerized execution.
- A deployable application within the available development time.

The selected technical approach supports continued
implementation, subject to the documented limitations,
remaining feasibility questions, and scope decisions.

## 7. References

- [OpenAlex API documentation][1]
- [Crossref REST API rate limits][2]
- [OSF API documentation][3]
- [Europe PMC RESTful Web Service][4]
- [Elsevier Article Retrieval API][5]
- [DataCite REST API documentation][6]
- [DataCite API rate limits][7]
- [OpenAIRE ScholeXplorer API documentation][8]
- [OpenAIRE API terms of use][9]
- [OpenAlex open access classifications][10]
- [OpenAlex manuscript locations][11]
- [OpenAlex Fulltext documentation][12]
- [OpenAlex API authentication and rate limits][13]
- [OpenAlex API pricing examples][14]

[1]: https://help.openalex.org/api/
[2]: https://www.crossref.org/blog/announcing-changes-to-rest-api-rate-limits/
[3]: https://developer.osf.io/
[4]: https://europepmc.org/RestfulWebService
[5]: https://dev.elsevier.com/documentation/ArticleRetrievalAPI.wadl
[6]: https://support.datacite.org/docs/api
[7]: https://support.datacite.org/docs/rate-limit
[8]: https://graph.openaire.eu/docs/apis/scholexplorer/api/
[9]: https://graph.openaire.eu/docs/apis/terms/
[10]: https://help.openalex.org/data/works/open-access/
[11]: https://help.openalex.org/data/locations/
[12]: https://help.openalex.org/access/fulltext/
[13]: https://help.openalex.org/api/authentication/
[14]: https://help.openalex.org/access/example-costs/