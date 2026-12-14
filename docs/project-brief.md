# OpenTrace: Project Brief

## 1. Problem Statement

Open science practices are increasingly encouraged within academia, yet the systematic retrieval and integration of information about their adoption remain challenging. Although some academic journals use open science badges to indicate practices such as preregistration, open data, and open research materials, their adoption is inconsistent across journals and disciplines. Relevant information may instead be distributed across publications, research repositories, registration platforms, and other scholarly infrastructures.

This presents a challenge for initiatives aimed at recognizing and rewarding open science practices. Meaningful recognition requires a systematic, transparent, and scalable approach to identifying and quantifying these practices.

Furthermore, the adoption of open science practices is not always under the control of individual researchers. Some practices depend on journal policies, publishing arrangements, institutional resources, or ethical and legal constraints. Research assessment approaches should therefore account for differences in responsibility, opportunity, and feasibility when evaluating open science contributions.

## 2. Proposed Solution

OpenTrace is envisioned as a software tool for the systematic identification, consolidation, and presentation of information about open science practices in academic research.

The initial version will allow users to submit a publication's Digital Object Identifier (DOI) and retrieve publicly available information about its associated open science practices from multiple sources. The retrieved information will be consolidated into a structured and transparent publication-level profile, including references to the underlying evidence.

### Project Purpose and Positioning

OpenTrace is primarily an independent software engineering exercise intended to develop and demonstrate competencies across the software development lifecycle. Open science serves as a meaningful real-world use case that combines software engineering with domain-specific research expertise.

The project does not intend to replace existing or emerging tools, infrastructures, or frameworks for assessing open science practices, nor does it claim to offer a superior approach. Instead, it provides an opportunity to explore the technical and methodological challenges associated with retrieving, integrating, and interpreting open science evidence.

Any quantitative assessment framework developed in future versions should be regarded as experimental and should not be used for consequential research evaluation without appropriate methodological validation, contextual interpretation, and human oversight.

## 3. Target Users

OpenTrace is envisioned to serve stakeholders involved in conducting, communicating, supporting, monitoring, and evaluating academic research.

### Primary Target Users

The initial version will primarily serve individual users seeking information about the open science practices associated with scientific publications.

- **Academic researchers:** Individuals seeking to document their own open science contributions or investigate the practices associated with other publications.
- **Readers of scientific publications:** Individuals seeking access to underlying research data, analysis code, materials, preregistrations, and other research outputs.
- **Meta-science researchers:** Researchers interested in investigating the adoption and distribution of open science practices.

### Secondary Target Users

Future versions may address the needs of stakeholders who require aggregated information or more comprehensive assessment functionality.

- **Department heads and research group leaders:** Monitoring open science adoption and identifying opportunities to support researchers.
- **Human Resources and academic assessment committees:** Exploring the recognition of open science contributions in recruitment, promotion, and recognition and rewards procedures.
- **University management and research policy officers:** Monitoring institutional progress and evaluating open science initiatives.
- **Journal editors and academic publishers:** Monitoring open science practices and evaluating editorial policies.
- **Funding organizations:** Monitoring open science practices in funded research and evaluating funding policies.
- **Open science advisors, data stewards, and academic libraries:** Identifying opportunities for targeted research support, training, and infrastructure development.
- **Research evaluation organizations and open science networks:** Investigating patterns of open science adoption and exploring alternative approaches to research assessment.

These user groups represent potential beneficiaries of the proposed software rather than established stakeholders whose requirements have been empirically investigated.

## 4. Project Objectives

### 4.1 Product Objectives

The primary objective of OpenTrace is to provide a centralized, accessible, and transparent overview of the open science practices associated with scientific publications.

The minimum viable product (MVP) will enable users to:

- Search for a scientific publication using its DOI, accepting both a standalone DOI and a DOI presented as a URL.
- Retrieve and display bibliographic information about the identified publication, including its title, authors, abstract, publication year, journal, and DOI, where available.
- Retrieve publicly available information about predefined open science indicators from multiple information sources.
- Consolidate the retrieved information into a standardized publication-level profile.
- Present the information through a visual representation, such as badges or a structured overview of open science indicators.
- Distinguish between reported claims, verified evidence, explicit evidence of absence, insufficient evidence, and conflicting evidence.
- Identify indicators that have not been assessed or for which non-applicability is explicitly established.
- Provide access to the original sources supporting each indicator.

The exact set of supported open science indicators will be established during requirements engineering and feasibility analysis.

### 4.2 Learning Objectives

As an independent software engineering exercise, OpenTrace aims to develop practical competencies across the software development lifecycle, building on existing experience in computational research and programming.

The learning objectives include:

- Requirements engineering and project planning.
- Version control and collaborative development workflows.
- Software architecture and modular application design.
- Object-oriented programming and reusable software components.
- External API integration and data validation.
- Backend development and REST API design.
- Frontend development and user interface design.
- Relational database design and management.
- Automated unit, integration, and end-to-end testing.
- Static type checking, code quality assessment, and refactoring.
- Error handling, logging, and software reliability.
- Dependency management and reproducible development environments.
- Continuous integration and continuous delivery (CI/CD).
- Software packaging, versioning, and release management.
- Containerization and application deployment.
- Technical documentation and software maintenance.

These competencies will be developed incrementally throughout the project and are not restricted to the development of the MVP.

The project will prioritize sustainable software development practices over the rapid implementation of additional functionality.

## 5. Value Proposition

The immediate value of OpenTrace lies in reducing the effort required to locate and consolidate information about the open science practices associated with a publication.

Its long-term value lies in exploring how open science contributions could be made measurable, visible, and recognizable.

Future versions could function as an open science meter, translating publicly available evidence into transparent and interpretable quantitative indicators. Such indicators could support the recognition of open science contributions, monitoring of progress, and identification of opportunities for improvement.

The envisioned framework would account for differences in responsibility, applicability, and opportunities to engage in open science practices.

## 6. Project Scope

### 6.1 Minimum Viable Product (MVP)

The MVP will be restricted to the retrieval, consolidation, and presentation of publicly available information about open science practices associated with individual scientific publications.

Publication identification will be restricted to DOI-based searches, and information retrieval will be limited to a predefined set of information sources and open science indicators.

The software will not attempt to retrieve restricted research outputs or access private repositories.

Reported claims may be included alongside independently verified evidence, provided that their respective verification status is clearly communicated.

Incomplete, unavailable, and contradictory information will be explicitly reported rather than silently discarded or resolved through unsupported assumptions.

### 6.2 Future Development

The following functionalities fall outside the scope of the MVP but may be considered in future versions:

- Publication identification using titles, author names, or other bibliographic information.
- Batch processing of multiple publications.
- Generation of downloadable reports.
- Export of structured information in machine-readable formats.
- Persistent storage and retrieval of previous publication profiles.
- Aggregation of information at the researcher, research group, department, institutional, and journal levels.
- Historical and comparative analyses of open science adoption.
- Classification of open science practices according to the responsibilities and opportunities of researchers, journals, institutions, and other stakeholders.
- Development of an experimental, transparent, and configurable quantitative scoring framework.
- User accounts and personalized dashboards.

### 6.3 Methodological Boundaries

OpenTrace will not attempt to:

- Evaluate the scientific quality or integrity of a publication.
- Determine the validity of research findings.
- Assess the methodological quality of preregistrations.
- Evaluate the completeness or quality of shared data, code, or materials.
- Independently reproduce published research findings.
- Infer researchers' intentions or motivations.
- Determine whether researchers have fulfilled all applicable ethical or legal obligations.

The availability of a research output will not be treated as evidence of its quality, completeness, or reproducibility.

The absence of publicly available evidence will not be interpreted as evidence that an open science practice was not adopted.

The MVP will therefore function as an evidence discovery and presentation tool rather than an instrument for formal research assessment.

## 7. Success Criteria

### 7.1 Functional Success Criteria

The MVP will be considered functionally successful if:

- Valid DOI inputs can be processed and associated with the correct publication.
- Available bibliographic information is retrieved and displayed.
- Relevant information about the supported open science indicators is retrieved from the selected information sources.
- Retrieved information is consolidated into a structured and accessible overview.
- Original information sources can be inspected.
- Invalid inputs, unavailable information, and external service failures are handled and communicated appropriately.

### 7.2 Information Quality Criteria

The retrieved information should accurately reflect the evidence available from the consulted sources.

The MVP will be considered successful if:

- Retrieved information is correctly associated with the identified publication.
- Information is presented without misrepresenting the original source.
- Each piece of evidence is traceable to its original source.
- Reported claims are distinguished from independently verified evidence.
- Missing information is distinguished from explicit evidence that a practice was not adopted.
- Contradictory information from different sources is retained and explicitly reported.

The presence of incomplete or contradictory information does not constitute a software failure, provided that these limitations are accurately communicated.

However, failure to retrieve relevant information that is available within a supported source constitutes a retrieval error.

The software is not expected to resolve contradictions or establish the definitive open science status of a publication.

### 7.3 Software Engineering Success Criteria

The development of OpenTrace will also be evaluated according to the software engineering practices employed.

Across the development lifecycle, the project aims to demonstrate that:

- Development is documented through a traceable version control history.
- Functional and nonfunctional requirements are explicitly defined and linked to testable acceptance criteria.
- Significant architectural and methodological decisions are documented and justified.
- The software follows a modular, maintainable, and extensible architecture.
- Core functionality is covered by automated tests.
- Automated testing and code quality assessment procedures are established.
- External service failures and incomplete or conflicting information are handled reliably.
- Development and execution environments are reproducible.
- User and developer documentation is available.
- Software releases are versioned, reproducible, and deployable.

Specific and measurable acceptance criteria will be established during requirements engineering and revised where necessary following feasibility analysis.