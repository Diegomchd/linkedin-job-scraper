# LinkedIn & Job Board Scraper

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat)
![Playwright](https://img.shields.io/badge/Playwright-Async-2EAD33?style=flat)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=flat)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?style=flat)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

An asynchronous Python web scraper for collecting publicly available job postings from LinkedIn and other supported job boards.

The project focuses on asynchronous browser automation, resilient scraping workflows, structured data validation, and standardized CSV and JSON exports.

> **Note:** This project is intended for educational and research purposes. Always respect the terms of service, applicable robots.txt directives, rate limits, and local regulations of the websites you access.

---

## Features

* Asynchronous scraping with Playwright and asyncio
* Extraction of publicly available job posting information
* HTML parsing with BeautifulSoup4
* Data validation and normalization with Pydantic v2
* Retry mechanism with exponential backoff
* Configurable request delays and jitter
* Optional HTTP and SOCKS5 proxy configuration
* Configurable User-Agent handling
* CSV and JSON export
* Separation of scraping, parsing, validation, and exporting layers
* Environment-based configuration using `.env`

---

## Architecture

The application is organized into independent components with clearly defined responsibilities.

```text
                         ┌─────────────────────┐
                         │       main.py       │
                         │    CLI Entrypoint   │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │      scraper.py     │
                         │ Playwright / Async  │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │       parser.py     │
                         │ BeautifulSoup +     │
                         │ Pydantic validation │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │     exporter.py     │
                         │     CSV / JSON      │
                         └──────────┬──────────┘
                                    │
                                    ▼
                              ┌───────────┐
                              │   data/   │
                              └───────────┘
```

### Core Components

| Component            | Responsibility                                                |
| -------------------- | ------------------------------------------------------------- |
| `main.py`            | CLI entrypoint and application orchestration                  |
| `scraper.py`         | Browser automation, navigation, retries, and request handling |
| `parser.py`          | HTML extraction, normalization, and schema validation         |
| `exporter.py`        | Data transformation and CSV/JSON generation                   |
| `config/settings.py` | Application and scraper configuration                         |

---

## Project Structure

```text
linkedin-job-scraper/
│
├── config/
│   └── settings.py          # Application configuration
│
├── src/
│   ├── __init__.py
│   ├── scraper.py           # Async Playwright scraper
│   ├── parser.py            # HTML parsing and data validation
│   └── exporter.py          # CSV and JSON exporters
│
├── data/                    # Generated output files
│
├── main.py                  # CLI entrypoint
├── requirements.txt         # Python dependencies
├── .env.example             # Environment configuration template
├── .gitignore
└── README.md
```

---

## Requirements

* Python 3.10 or higher
* pip
* Git

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/linkedin-job-scraper.git
cd linkedin-job-scraper
```

### 2. Create a virtual environment

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browsers

```bash
playwright install
```

### 5. Configure environment variables

Copy the example configuration file:

```bash
cp .env.example .env
```

On Windows:

```powershell
copy .env.example .env
```

Update the values according to your environment.

---

## Configuration

Configuration can be managed through environment variables.

Example:

```env
SCRAPER_TIMEOUT=30000
REQUEST_DELAY_MIN=1
REQUEST_DELAY_MAX=3
MAX_RETRIES=3

PROXY_URL=
USER_AGENT=
OUTPUT_DIRECTORY=data
```

Sensitive configuration and local environment settings should not be committed to version control.

---

## Usage

Run the scraper with:

```bash
python main.py
```

If the CLI supports search parameters:

```bash
python main.py --query "Python Developer" --location "Remote"
```

To view all available options:

```bash
python main.py --help
```

> Adjust the examples above according to the arguments implemented in `main.py`.

---

## Output

Scraped data is exported to the `data/` directory.

### JSON

```json
[
  {
    "title": "Python Developer",
    "company": "Example Company",
    "location": "Remote",
    "url": "https://example.com/job/123"
  }
]
```

### CSV

```csv
title,company,location,url
Python Developer,Example Company,Remote,https://example.com/job/123
```

The exact fields depend on the schema implemented by the parser.

---

## Design Principles

### Asynchronous Architecture

Playwright is used in asynchronous mode to efficiently handle browser I/O without blocking the application event loop.

### Data Validation

Raw HTML is transformed into structured Python objects and validated using Pydantic. This helps detect malformed or incomplete records before they reach the export layer.

### Resilience

The scraper provides configurable mechanisms for handling transient failures:

* Exponential backoff
* Retry limits
* Request delays
* Randomized jitter
* Configurable timeouts

These mechanisms are intended to improve reliability while maintaining responsible request rates.

### Separation of Concerns

Scraping, parsing, validation, and exporting are implemented as independent components.

This makes it easier to:

* Replace the scraping engine
* Add support for new job boards
* Change output formats
* Test individual components
* Extend the data schema

---

## Testing

If tests are included in the project, run:

```bash
pytest
```

For coverage:

```bash
pytest --cov=src
```

---

## Responsible Usage

This project accesses publicly available web content.

When using it against third-party websites:

* Respect the website's Terms of Service.
* Follow applicable robots.txt policies where relevant.
* Avoid excessive request rates.
* Use reasonable delays and concurrency limits.
* Do not attempt to bypass authentication, access controls, or security mechanisms.
* Do not collect private or sensitive information.
* Comply with applicable laws and regulations.

The intended workflow does not require authentication credentials or session tokens to access public job postings.

---

## Roadmap

* [ ] Support for additional job boards
* [ ] Automated job deduplication
* [ ] Persistent storage with SQLite or PostgreSQL
* [ ] Structured logging
* [ ] Automated test suite
* [ ] Docker support
* [ ] Configurable concurrency limits
* [ ] Job posting change detection
* [ ] Scheduled scraping
* [ ] Metrics and monitoring

---

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/my-feature
```

3. Commit your changes:

```bash
git commit -m "feat: add my feature"
```

4. Push the branch:

```bash
git push origin feature/my-feature
```

5. Open a Pull Request.

Please keep changes focused and follow the existing project structure and coding conventions.

---

## License

This project is licensed under the MIT License.

See the `LICENSE` file for details.

---

## Support

If you find this project useful, consider giving it a star on GitHub.

Feedback, issues, and contributions are welcome.
