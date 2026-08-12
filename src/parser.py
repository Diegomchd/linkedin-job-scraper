import logging
from typing import Optional, List
from bs4 import BeautifulSoup, Tag
from pydantic import BaseModel, HttpUrl, Field, field_validator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobModel(BaseModel):
    """Pydantic Schema for validated Job Data."""
    job_title: str = Field(..., min_length=1)
    company_name: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1)
    date_posted: Optional[str] = Field(default="N/A")
    full_url: str = Field(...)
    description_snippet: Optional[str] = Field(default="N/A")

    @field_validator("full_url", mode="before")
    @classmethod
    def clean_url(cls, v: str) -> str:
        if isinstance(v, str):
            # Strips tracking query parameters from URL
            return v.split("?")[0].strip()
        return str(v)

class JobParser:
    """HTML Parser utilizing BeautifulSoup4 to extract structured job objects."""

    @staticmethod
    def parse_job_cards(html_content: str) -> List[JobModel]:
        """Parses the raw HTML returned by the guest search endpoint."""
        soup = BeautifulSoup(html_content, "lxml")
        cards = soup.find_all("li")
        extracted_jobs: List[JobModel] = []

        for card in cards:
            try:
                # Selectors configured for Guest Search API markup
                title_elem = card.find("h3", class_=lambda c: c and "base-search-card__title" in c)
                company_elem = card.find("h4", class_=lambda c: c and "base-search-card__subtitle" in c)
                location_elem = card.find("span", class_=lambda c: c and "job-search-card__location" in c)
                link_elem = card.find("a", class_=lambda c: c and "base-card__full-link" in c)
                time_elem = card.find("time")

                if not (title_elem and company_elem and link_elem):
                    continue

                job_title = title_elem.get_text(strip=True)
                company_name = company_elem.get_text(strip=True)
                location = location_elem.get_text(strip=True) if location_elem else "N/A"
                full_url = link_elem.get("href", "").strip()

                date_posted = "N/A"
                if time_elem:
                    date_posted = time_elem.get("datetime") or time_elem.get_text(strip=True)

                snippet = f"Position available at {company_name} in {location}."

                job_data = JobModel(
                    job_title=job_title,
                    company_name=company_name,
                    location=location,
                    date_posted=date_posted,
                    full_url=full_url,
                    description_snippet=snippet
                )
                extracted_jobs.append(job_data)

            except Exception as e:
                logger.debug(f"Failed to parse a job card element: {e}")
                continue

        return extracted_jobs