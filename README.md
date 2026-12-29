# OpenTrace

[![Continuous Integration](https://github.com/daaniellehs/opentrace/actions/workflows/ci.yml/badge.svg)](https://github.com/daaniellehs/opentrace/actions/workflows/ci.yml)

OpenTrace is a web application that identifies publicly available
evidence of open science practices associated with academic
publications.

Users submit a Digital Object Identifier (DOI) to retrieve
publication metadata, assess open science indicators, and
inspect the supporting evidence.

![OpenTrace publication assessment interface](docs/images/opentrace.png)

## Live Application

[Launch OpenTrace](https://opentrace.up.railway.app/)

[Explore the API documentation](https://opentrace.up.railway.app/docs)

The public demonstration is hosted on Railway. Initial requests
may take longer when the application resumes after inactivity.

### Usage Limits

To manage external API consumption and maintain service
availability, the public application applies the following
limits per IP address.

| Request type | Limit |
|---|---|
| Publication searches, including refreshes | 10 per minute |
| Forced assessment refreshes | 3 per minute |

Requests exceeding these limits receive an HTTP 429 response
indicating the remaining waiting time.

The public application is intended for individual publication
assessments. Researchers interested in larger-scale use are
encouraged to install OpenTrace locally and configure their
own API credentials.

## Motivation

Information about open science practices is frequently distributed
across publication metadata, manuscripts, supplementary files,
and research repositories.

OpenTrace brings these sources together in a single interface,
allowing researchers to explore the evidence underlying each
assessment.

The application was developed as an educational research software
engineering project exploring automated evidence discovery,
reproducibility, and research transparency.

## Features

- DOI validation and normalization.
- Automated publication metadata retrieval.
- Manuscript retrieval and text extraction.
- Rule-based evidence identification.
- OSF registration and repository inspection.
- Evidence provenance and supporting statements.
- Persistent caching and manual assessment refresh.
- Responsive web interface.
- Interactive API documentation.

## Open Science Indicators

| Indicator | Assessment |
|---|---|
| Open access | Reported publication accessibility |
| Preregistration | Evidence of research registration |
| Registered report | Evidence of registered report publication |
| Preprint | Identification of accessible submitted manuscripts |
| Open materials | Evidence of shared research materials |
| Open analysis code | Evidence of shared analytical code |
| Open data | Evidence of shared research data |

## Evidence Classification

| Status | Meaning |
|---|---|
| Adoption verified | Supporting repository evidence was independently identified |
| Adoption reported | Adoption was reported in an available source |
| Not adopted | Explicit evidence of non-adoption was identified |
| Conflicting evidence | Contradictory evidence was identified |
| No evidence found | No qualifying evidence was identified |
| Retrieval incomplete | Information required for assessment could not be fully retrieved |

Open access and preprint indicators use separate classifications.

The absence of identified evidence does not establish that a
research practice was absent.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| FastAPI | REST API |
| Uvicorn | Application server |
| Pydantic | Data validation |
| HTTPX | Asynchronous HTTP communication |
| defusedxml | XML processing |
| pypdf | PDF processing |
| SQLite | Relational database |
| SQLAlchemy | Database interaction |
| HTML, CSS, JavaScript | User interface |
| pytest | Automated testing |
| Docker | Containerization |
| GitHub Actions | Continuous integration |

## External Services

OpenTrace retrieves information from the following providers.

- [OpenAlex](https://openalex.org/) for publication metadata,
  open access information, and manuscript content.
- [Open Science Framework](https://osf.io/) for registration
  metadata and publicly accessible research outputs.

Availability and completeness depend on external providers.

## Installation

### Prerequisites

- Python 3.13
- Git
- An OpenAlex API key for manuscript content retrieval

### Clone the repository

```bash
git clone https://github.com/daaniellehs/opentrace.git
cd opentrace
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment on Windows using Git Bash.

```bash
source .venv/Scripts/activate
```

Activate the environment on macOS or Linux.

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure environment variables

Obtain an API key from [OpenAlex](https://openalex.org/).

Set the environment variable in Git Bash, Linux, or macOS.

```bash
export OPENALEX_API_KEY="your_api_key"
```

For Windows PowerShell, use:

```powershell
$env:OPENALEX_API_KEY="your_api_key"
```

Never commit API credentials to version control.

### Start the application

```bash
python -m uvicorn app.main:app --reload
```

Open the application in your browser.

- Application: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

## Docker

OpenTrace supports containerized execution using Docker
and Docker Compose.

After cloning the repository, create a `.env` file in the
project root.

```env
OPENALEX_API_KEY=your_api_key
```

Build and start the application.

```bash
docker compose up --build -d
```

Access the application at http://localhost:8000.

View application logs.

```bash
docker compose logs
```

Stop the application.

```bash
docker compose down
```

The SQLite database is stored in a persistent Docker volume.
It survives container replacement and ordinary shutdown.

Running `docker compose down -v` also removes the persistent
database volume.

## Usage

Enter a DOI or DOI URL in the search field.

Example publications:

| DOI | Example |
|---|---|
| `10.1016/j.chbr.2024.100410` | Preregistration and open research outputs |
| `10.1080/01639625.2025.2459699` | OSF repository integration |
| `10.1371/journal.pone.0324134` | Registered report and supplementary files |

Expand individual indicators to inspect supporting evidence,
source references, and retrieval limitations.

Select **Refresh assessment** to request a new assessment
independently of existing cached results.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check application availability |
| POST | `/api/publications/validate` | Validate and normalize a DOI |
| POST | `/api/publications/search` | Retrieve a publication assessment |
| POST | `/api/publications/search?refresh=true` | Refresh an assessment |

Example request:

```bash
curl -X POST http://localhost:8000/api/publications/search \
  -H "Content-Type: application/json" \
  -d '{"doi":"10.1016/j.chbr.2024.100410"}'
```

## Database and Caching

OpenTrace stores structured publication metadata, author
relationships, indicator assessments, and supporting evidence
in SQLite.

Cached assessments reduce repeated external requests and
improve retrieval performance.

Expired assessments are eligible for refresh. Users can also
request a fresh assessment manually.

Complete manuscripts and user search histories are not
persistently stored.

The database location can be configured using the
`DATABASE_PATH` environment variable.

## Testing

Run the automated test suite from the project root.

```bash
python -m pytest -q
```

The test suite covers:

- DOI validation and normalization.
- API request handling.
- Publication metadata processing.
- Manuscript retrieval and extraction.
- Evidence identification and classification.
- Repository integration.
- Database operations and caching.
- External service failures.

## Continuous Integration

GitHub Actions automatically executes the continuous integration
workflow on pushes and pull requests.

The workflow checks:

- Dependency installation and consistency.
- Automated Python tests.
- Docker Compose configuration.
- Docker image construction.
- Application health.
- Frontend availability.
- Database initialization and persistence across container
  replacements.

## Project Structure

```text
opentrace/
├── .github/
│   └── workflows/
├── app/
│   ├── api/
│   ├── database/
│   ├── integrations/
│   ├── schemas/
│   ├── services/
│   ├── static/
│   └── main.py
├── docs/
├── experiments/
├── tests/
├── .dockerignore
├── .gitignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Documentation

Additional documentation is available in the [docs](docs/)
directory, covering project objectives, requirements,
technical feasibility, and software architecture.

## Limitations

OpenTrace is an experimental tool. Its assessments depend on
external metadata, manuscript availability, repository
accessibility, and rule-based classification.

Current limitations include:

- Incomplete or outdated external metadata.
- Restricted manuscript accessibility.
- Imperfect identification of natural language statements.
- Limited repository inspection.
- Potential misclassification of research outputs.
- Limited distinction between original, synthetic, and
  aggregated research data.

Repository verification establishes the identification of
supporting public records or file listings. It does not establish
their quality, completeness, or reproducibility.

OpenTrace does not independently establish whether registration
occurred before data collection or analysis.

Assessments should be interpreted alongside the original sources.

## Future Development

- Additional research repository integrations.
- Improved manuscript and preprint retrieval.
- More granular evidence classifications.
- Independent validation of classification accuracy.
- Expanded research output verification.

## Author

Danielle Stibbe

## License

OpenTrace is distributed under the
[Mozilla Public License 2.0](LICENSE).

The source code may be used, modified, and redistributed
under the terms of this license. Modifications to covered
source files must remain available under the MPL 2.0
when distributed.

## Citation

If you use OpenTrace in your research, teaching, or software
development, please cite the software.

Citation information is available in [CITATION.cff](CITATION.cff)
and through the "Cite this repository" option on GitHub.

When reporting research conducted with OpenTrace, we encourage
users to specify the software version and assessment date to
support reproducibility.

## Disclaimer

OpenTrace was developed for educational purposes. Its automated
assessments should not be used as definitive measures of
research transparency, integrity, or quality.