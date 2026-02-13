"""
Pydantic models for strict data validation and type safety.
Ensures data integrity throughout the extraction pipeline.
"""
from typing import Optional, List
from pydantic import BaseModel, HttpUrl, EmailStr, Field, validator
from enum import Enum


class ExtractionStatus(str, Enum):
    """Status codes for email extraction attempts."""
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    ERROR = "error"
    TIMEOUT = "timeout"
    FORBIDDEN = "forbidden"
    INVALID_URL = "invalid_url"


class LeadInput(BaseModel):
    """Input data model for a single lead."""
    business_name: str = Field(..., min_length=1, description="Business name")
    phone: Optional[str] = Field(None, description="Phone number")
    address: Optional[str] = Field(None, description="Physical address")
    website: Optional[str] = Field(None, description="Website URL")
    
    @validator('website')
    def validate_website(cls, v):
        """Ensure website has proper protocol."""
        if v and v != "N/A" and not v.startswith(('http://', 'https://')):
            return f"https://{v}"
        return v if v != "N/A" else None
    
    class Config:
        str_strip_whitespace = True


class EmailExtractionResult(BaseModel):
    """Result model for email extraction with full metadata."""
    business_name: str
    website: Optional[str]
    emails: List[str] = Field(default_factory=list, description="Extracted emails")
    status: ExtractionStatus
    pages_checked: List[str] = Field(default_factory=list, description="URLs checked")
    error_message: Optional[str] = None
    extraction_time: float = Field(default=0.0, description="Time taken in seconds")
    
    @property
    def primary_email(self) -> str:
        """Return the first email or appropriate status message."""
        if self.emails:
            return self.emails[0]
        return "Not Found" if self.status == ExtractionStatus.NOT_FOUND else "Error"
    
    @property
    def all_emails(self) -> str:
        """Return all emails as comma-separated string."""
        return ", ".join(self.emails) if self.emails else self.primary_email


class LeadOutput(BaseModel):
    """Final output model combining input data with extracted emails."""
    business_name: str
    phone: Optional[str]
    address: Optional[str]
    website: Optional[str]
    email: str
    extraction_status: str
    pages_checked: int = 0
    
    @classmethod
    def from_input_and_result(cls, lead_input: LeadInput, result: EmailExtractionResult):
        """Factory method to combine input lead and extraction result."""
        return cls(
            business_name=lead_input.business_name,
            phone=lead_input.phone,
            address=lead_input.address,
            website=lead_input.website,
            email=result.all_emails,
            extraction_status=result.status.value,
            pages_checked=len(result.pages_checked)
        )
