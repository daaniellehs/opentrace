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

### 3.4 PDF Retrieval

The first available published-version PDF link was tested
for each eligible publication.

- Three of nine identified PDF links returned PDF content.
- Four requests returned HTTP 403 responses.
- Two requests returned HTML instead of PDF content.
- Three publications had no identified published-version PDF link.

The findings demonstrate that open access status does not
guarantee programmatic manuscript accessibility.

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

### 3.8 Operational Constraints

The investigated information providers were assessed with
respect to cost, authentication requirements, rate limits,
and access restrictions.

| Provider | Cost | Authentication | Rate limits |
|---|---|---|---|
| [OpenAlex][1] | Free individual DOI lookups | Optional API key | 10 requests/s anonymously, 30 requests/s with a free key |
| [Crossref][2] | Free public metadata | Optional contact email | 5 to 10 single-record requests/s |
| [OSF][3] | Free public resources | None for tested public resources | Unconfirmed |
| [Europe PMC][4] | Public API access | None for tested requests | Unconfirmed |
| [Elsevier][5] | Entitlement-dependent | Required for full-text API access | Rate limiting observed |

Provider documentation was consulted on December 21, 2026.

The experiments identified the following access restrictions:

- Automated manuscript retrieval may be restricted despite
  open access publication status.
- External services may impose request rate limits.
- Full-text retrieval may require additional authentication
  or access entitlements.
- Repository content may be private, restricted, or embargoed.
- External services may become temporarily unavailable.

The MVP will prioritize publicly accessible resources and
services that do not require paid subscriptions.

Where necessary, application-level credentials will be
managed securely without requiring users to authenticate
with external information providers.

The application will respect access restrictions, provider
rate limits, and temporary service unavailability.

## 4. Selected Technical Approach

### 4.1 Information Sources

The following information sources and retrieval mechanisms
are selected for the MVP.

| Source | Purpose | Priority |
|---|---|---|
| OpenAlex | Bibliographic metadata, open access status, preprint discovery, and manuscript locations | Primary |
| OSF | Registration evidence and associated research outputs | Conditional |
| PDF extraction (`pypdf`) | Identification of manuscript-based evidence | Conditional |
| Crossref | Fallback bibliographic metadata retrieval | Optional |

Conditional retrieval depends on the availability and
accessibility of the relevant information sources.

Crossref integration may be implemented if development
time permits.

### 4.2 Retrieval Strategy

The MVP will follow the following retrieval sequence:

1. Validate and normalize the submitted DOI.
2. Retrieve publication metadata from OpenAlex.
3. Identify available open access information, potential
   preprints, manuscript locations, and repository links.
4. Retrieve accessible and eligible published manuscripts
   where available.
5. Identify relevant open science statements and repository
   links using straightforward rule-based procedures.
6. Retrieve publicly accessible OSF information when relevant
   links are identified.
7. Consolidate and present the retrieved evidence.

Unsuccessful retrieval from an individual information source
should not prevent the presentation of information successfully
retrieved from other sources.

### 4.3 Evidence Handling

The MVP will:

- Rely on publicly accessible and traceable information.
- Distinguish reported adoption from verified adoption.
- Require explicit evidence before indicating non-adoption.
- Preserve and communicate conflicting evidence.
- Distinguish missing evidence from unsuccessful retrieval.
- Provide references to the original information sources.
- Avoid inferring adoption from isolated keyword occurrences
  or ambiguous file names.
- Respect external access restrictions and rate limits.

The assessment of individual indicators will remain conditional
on the availability of sufficient evidence.

## 5. Limitations and Deferred Development

### 5.1 Known Limitations

The following limitations have been identified:

- Incomplete or inconsistent metadata supplied by external
  information providers.
- Limited programmatic accessibility of published manuscripts.
- Dependence on external service availability and rate limits.
- Variability in manuscript formatting and repository structures.
- Limited contextual interpretation through rule-based
  identification.
- Dependence on discoverable links between publications
  and associated research outputs.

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
- Integration with Europe PMC.
- Publisher-specific API integrations.
- Integration with additional research repositories.
- Systematic validation of assessment accuracy and completeness.

These extensions may be reconsidered following completion
of the MVP.

## 6. Feasibility Conclusion

The experiments demonstrate that the core information retrieval
and evidence presentation objectives of OpenTrace are technically
feasible within a restricted MVP scope.

OpenAlex provides a suitable primary information source,
supplemented by conditional OSF integration and PDF text
extraction.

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

The feasibility assessment supports progression to software
architecture and implementation, subject to the documented
limitations and scope decisions.


## 7. References

- [OpenAlex API documentation][1]
- [Crossref REST API rate limits][2]
- [OSF API documentation][3]
- [Europe PMC RESTful Web Service][4]
- [Elsevier Article Retrieval API][5]

[1]: https://help.openalex.org/api/authentication/
[2]: https://www.crossref.org/blog/announcing-changes-to-rest-api-rate-limits/
[3]: https://developer.osf.io/
[4]: https://europepmc.org/RestfulWebService
[5]: https://dev.elsevier.com/documentation/ArticleRetrievalAPI.wadl