# OpenTrace: Technical Feasibility Assessment

## 1. Purpose

This assessment investigates the technical feasibility of the
OpenTrace MVP and informs the selection of information sources,
retrieval mechanisms, and software architecture.

## 2. Experimental Approach

A purposive sample of 12 publications from different publishers
was used to investigate metadata availability, open science
evidence retrieval, and manuscript accessibility.

The experiments are exploratory and do not establish
representative coverage or information accuracy.

## 3. Experimental Findings

### 3.1 Crossref

- Successful retrieval for 12 of 12 publications.
- All mandatory bibliographic metadata fields available.
- Abstracts available for 10 of 12 publications.
- Open access licenses and full-text links may be available.
- Associated research outputs are not consistently identified.

### 3.2 Publisher API

- Elsevier returned publication metadata and explicit open
  access information through an XML response.
- The response did not contain the full manuscript.
- Rate limiting was encountered.

### 3.3 OpenAlex

- Successful retrieval for 12 of 12 publications.
- All mandatory bibliographic metadata fields available.
- Abstracts available for 11 of 12 publications.
- Open access classifications available for all publications.
- Potential preprints identified for 6 publications.
- Published PDF links identified for 9 publications.

### 3.4 PDF Retrieval

- Three of nine identified PDF links returned PDF content.
- Four requests returned HTTP 403 responses.
- Two requests returned HTML instead of PDF content.
- Open access status does not guarantee programmatic access.

### 3.5 PDF Text Extraction

- Text was successfully extracted from all three accessible PDFs.
- Keyword searches identified potentially relevant terminology
  and repository links.
- Keyword occurrences alone cannot establish adoption.
- External manuscript version classifications may be ambiguous.

### 3.6 Europe PMC

### 3.6 Europe PMC

- Matching publication records identified for 7 of 12 publications.
- Abstracts available for 7 of 12 publications.
- PMCIDs identified for 3 publications.
- No successful full-text XML retrieval.
- Two XML requests resulted in timeouts.
- One XML request returned HTTP 503.
- Temporary service failures prevent definitive conclusions
  about full-text availability.

Preliminary recommendation: defer Europe PMC integration
due to limited demonstrated benefits in the experimental sample
and additional implementation complexity.

### 3.7 OSF

### 3.7 OSF

- Public registration metadata successfully retrieved.
- Registration type, timestamp, and registration responses
  available.
- Original research project identified through the
  registered_from relationship.
- Project file listings successfully retrieved.
- Different resource types require different API endpoints.
- File names alone are insufficient to establish the nature
  or completeness of shared research outputs.

The experiment demonstrates the feasibility of retrieving
registration evidence and discovering associated research
outputs through identified OSF links.

Independent verification of preregistration timing and
advanced classification of repository contents are deferred.

## 4. Preliminary Design Decisions

- Prioritize publicly accessible information sources.
- Prefer general scholarly information services over
  publisher-specific integrations.
- Consider OpenAlex as the primary metadata provider.
- Retrieve manuscript content conditionally upon accessibility.
- Use conservative, rule-based evidence identification.
- Preserve distinctions between reported and verified adoption.
- Communicate retrieval failures and uncertainty explicitly.
- Respect external access restrictions and rate limits.

These decisions remain preliminary until the feasibility
assessment is completed.

## 5. Limitations and Deferred Development

The following challenges have been identified but do not
require comprehensive solutions within the MVP:

- Advanced contextual interpretation of manuscript content.
- Independent validation of ambiguous manuscript versions.
- Natural language processing for evidence extraction.
- Optical character recognition for scanned manuscripts.
- Detailed classification of repository contents.
- Integration with additional publishers and repositories.
- Systematic validation of assessment accuracy and completeness.

## 6. Final Recommendations

Based on the feasibility experiments, the following
information sources and retrieval mechanisms are recommended
for the MVP:

- OpenAlex as the primary source of bibliographic metadata,
  open access information, preprint discovery, and manuscript
  locations.
- Crossref as a fallback metadata provider and potential
  supplementary evidence source.
- OSF for retrieving registration evidence and information
  about associated research outputs.
- PDF text extraction using pypdf when an accessible,
  eligible manuscript is identified.

Europe PMC, publisher-specific API integrations, and additional
repository integrations are deferred to future versions.

The MVP will prioritize conservative evidence identification
and transparent communication of retrieval limitations over
comprehensive coverage.

The experiments demonstrate technical feasibility for several
core functionalities but do not establish comprehensive
indicator coverage or the accuracy of automated classifications.

The resulting architecture should accommodate future
information sources without requiring substantial changes
to the core application.