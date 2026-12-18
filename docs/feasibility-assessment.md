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

Pending investigation.

### 3.7 OSF

Pending investigation.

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

Pending completion of the feasibility assessment.