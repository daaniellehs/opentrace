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
published versions, accepted manuscripts, and preprints.

OpenAlex's open access classification may reflect the
availability of alternative manuscript versions, including
preprints, even when the publisher's version is restricted.

### 3.4 PDF Retrieval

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

### 3.8 DataCite

The DataCite REST API was investigated for discovering research
outputs through reverse DOI searches using related identifiers.

Retrieval attempts were unsuccessful during the experiment.
Consequently, no conclusions could be drawn regarding coverage
or suitability.

Direct integration is deferred because OpenAIRE incorporates
DataCite metadata, although their respective coverage may differ.

### 3.9 OpenAIRE ScholeXplorer

ScholeXplorer was investigated as a supplementary mechanism
for discovering research outputs independently of manuscript
accessibility.

The experimental sample included 13 reference publications
and one positive control with known supplementary datasets.

Incoming relationships were investigated for three resource
types: datasets, software, and other research products.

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

ScholeXplorer is therefore considered a potential supplementary
source of evidence discovery.

### 3.10 Operational Constraints

The investigated information providers were assessed with
respect to cost, authentication requirements, rate limits,
and access restrictions.

| Provider | Cost | Authentication | Rate limits |
|---|---|---|---|
| [OpenAlex][1] | Free basic DOI lookups | Optional API key | 10 requests/s anonymously, 30 requests/s with a free key |
| [Crossref][2] | Free public metadata | Optional contact email | 5 to 10 single-record requests/s |
| [OSF][3] | Free public resources | None for tested public resources | Unconfirmed |
| [Europe PMC][4] | Public API access | None for tested requests | Unconfirmed |
| [Elsevier][5] | Entitlement-dependent | Full-text access may require credentials | Rate limiting observed |
| [DataCite][6] | Free public metadata | Optional authentication | 500 to 3,000 requests per five minutes per IP address [7] |
| [OpenAIRE][8] | Free public metadata | Optional authentication | 60 requests/hour anonymously, 7,200 requests/hour authenticated [9] |

Provider documentation was consulted on December 21 and 22, 2026.
Operational constraints may change over time.

The experiments identified the following access restrictions:

- Automated manuscript retrieval may be restricted despite
  open access publication status.
- External services may impose request rate limits.
- Full-text retrieval may require additional authentication
  or access entitlements.
- Repository content may be private, restricted, or embargoed.
- External services may become temporarily unavailable.
- Multiple API requests per publication may substantially
  reduce the number of publications that can be processed
  within provider rate limits.
- External information providers may impose attribution
  and reuse requirements.

The MVP will prioritize publicly accessible resources and
services that do not require paid subscriptions.

Where necessary, application-level credentials will be
managed securely without requiring users to authenticate
with external information providers.

The application will respect access restrictions, provider
rate limits, attribution requirements, and temporary service
unavailability.

## 4. Selected Technical Approach

### 4.1 Information Sources

The following information sources and retrieval mechanisms
are selected for the MVP.

| Source | Purpose | Priority |
|---|---|---|
| OpenAlex | Bibliographic metadata, abstracts, open access classification, preprint discovery, and manuscript locations | Primary |
| OSF | Registration evidence and associated research outputs | Conditional |
| PDF extraction (`pypdf`) | Identification of manuscript-based evidence and repository links | Conditional |
| OpenAIRE ScholeXplorer | Supplementary research output discovery | Optional |
| Crossref | Fallback bibliographic metadata retrieval | Optional |

Conditional retrieval depends on the availability and
accessibility of the relevant information sources.

Optional integrations may be implemented if their demonstrated
benefits justify the additional development and operational
complexity.

### 4.2 Retrieval Strategy

The MVP will follow the following retrieval sequence:

1. Validate and normalize the submitted DOI.
2. Retrieve publication metadata from OpenAlex and verify
   publication identity.
3. Identify reported open access status, potential preprints,
   and available manuscript locations.
4. Examine available abstracts and metadata for open science
   statements and repository links.
5. Attempt to retrieve publicly accessible manuscript versions
   in the following order of preference:
   - Published version.
   - Accepted manuscript.
   - Submitted manuscript or preprint.
6. Extract text from the first successfully retrieved
   manuscript containing usable text.
7. Identify relevant open science statements and repository
   links using straightforward rule-based procedures.
8. Retrieve publicly accessible OSF information when relevant
   links are identified.
9. Retrieve supplementary research output relationships
   through OpenAIRE when enabled.
10. Consolidate and present the retrieved evidence.

Evidence discovery will operate independently of the reported
open access classification.

Unsuccessful retrieval from an individual information source
should not prevent the presentation of information successfully
retrieved from other sources.

Manuscript content will be processed in memory without
permanent storage.

### 4.3 Evidence Handling

The MVP will:

- Rely on publicly accessible and traceable information.
- Adopt the reported OpenAlex open access classification.
- Identify potential preprints independently of the reported
  open access classification.
- Retain the manuscript version associated with retrieved
  evidence.
- Distinguish reported adoption from verified adoption.
- Require explicit evidence before indicating non-adoption.
- Preserve and communicate conflicting evidence.
- Distinguish missing evidence from unsuccessful retrieval.
- Provide references to the original information sources.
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
by OpenAlex.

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

#### Preprints

Potential preprint evidence will be identified when a
manuscript location meets all of the following conditions:

- Classified as a submitted manuscript.
- Reported as publicly accessible.
- Associated with an available landing page or PDF URL.

The MVP will display the first qualifying preprint location.

The absence of a qualifying location will be interpreted as
insufficient evidence.

Open access and preprint indicators may be supported by the
same manuscript location.

#### Associated Research Outputs

Supplementary research output relationships may provide
evidence of associated datasets, software, or research
materials.

Multiple distinct supplementary resources may be associated
with a single publication.

The identification of an associated resource does not
independently establish its public accessibility, contents,
or relevance to a specific open science indicator.

## 5. Limitations and Deferred Development

### 5.1 Known Limitations

The following limitations have been identified:

- Incomplete or inconsistent metadata supplied by external
  information providers.
- Limited programmatic accessibility of manuscripts.
- Dependence on external service availability and rate limits.
- Variability in manuscript formatting and repository structures.
- Limited contextual interpretation through rule-based
  identification.
- Dependence on discoverable links between publications
  and associated research outputs.
- Potential discrepancies between manuscript versions.
- Inconsistent resource classifications across information
  providers.
- Potential differences in evidence coverage between
  publicly accessible and restricted publications.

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
- Direct DataCite integration.
- Integration with Europe PMC.
- Publisher-specific API integrations.
- Integration with additional research repositories.
- Systematic validation of assessment accuracy and completeness.

These extensions may be reconsidered following completion
of the MVP.

## 6. Feasibility Conclusion

The experiments demonstrate that the core information retrieval
objectives of OpenTrace are technically feasible within a
restricted MVP scope.

OpenAlex provides a suitable primary information source,
supplemented by conditional OSF integration, PDF text extraction,
and potentially OpenAIRE research output discovery.

The experiments demonstrate the importance of combining
multiple evidence sources. Publication metadata and abstracts
may contain relevant information even when manuscripts cannot
be retrieved. Conversely, manuscript content may identify
research outputs that are absent from scholarly metadata
and relationship databases.

The principal technical limitation is the availability and
accessibility of publication-specific evidence. Comprehensive
coverage of all open science indicators cannot be guaranteed.

The MVP will prioritize:

- Functional end-to-end DOI retrieval.
- Transparent presentation of available evidence.
- Straightforward and maintainable implementation.
- Reliable handling of incomplete information and retrieval
  failures.
- Automated testing and reproducible development.
- A deployable application within the available development time.

The software architecture should support future extensions
while minimizing unnecessary implementation complexity.

The feasibility assessment supports continued implementation,
subject to the documented limitations and scope decisions.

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

[1]: https://help.openalex.org/api/authentication/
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