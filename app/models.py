"""
Pydantic models for request/response validation.
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class ContactInfo(BaseModel):
    """Contact information extracted from resume."""
    name: Optional[str] = Field(None, description="Full name")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    location: Optional[str] = Field(None, description="Location/Address")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    github: Optional[str] = Field(None, description="GitHub profile URL")
    website: Optional[str] = Field(None, description="Personal website")


class WorkExperience(BaseModel):
    """Work experience entry."""
    company: Optional[str] = Field(None, description="Company name")
    role: Optional[str] = Field(None, description="Job title/role")
    duration: Optional[str] = Field(None, description="Duration (e.g., 'Jan 2020 - Dec 2022')")
    start_date: Optional[str] = Field(None, description="Start date")
    end_date: Optional[str] = Field(None, description="End date or 'Present'")
    responsibilities: Optional[List[str]] = Field(default_factory=list, description="List of responsibilities")
    location: Optional[str] = Field(None, description="Job location")


class Education(BaseModel):
    """Education entry."""
    degree: Optional[str] = Field(None, description="Degree type (e.g., Bachelor's, Master's)")
    field_of_study: Optional[str] = Field(None, description="Major/Field of study")
    institution: Optional[str] = Field(None, description="University/College name")
    year: Optional[str] = Field(None, description="Graduation year or duration")
    gpa: Optional[str] = Field(None, description="GPA if available")
    location: Optional[str] = Field(None, description="Institution location")


class Skills(BaseModel):
    """Skills categorized by type."""
    technical: Optional[List[str]] = Field(default_factory=list, description="Technical skills")
    soft: Optional[List[str]] = Field(default_factory=list, description="Soft skills")
    languages: Optional[List[str]] = Field(default_factory=list, description="Programming languages")
    frameworks: Optional[List[str]] = Field(default_factory=list, description="Frameworks and libraries")
    tools: Optional[List[str]] = Field(default_factory=list, description="Tools and software")
    other: Optional[List[str]] = Field(default_factory=list, description="Other skills")


class Certification(BaseModel):
    """Certification entry."""
    name: str = Field(..., description="Certification name")
    issuer: Optional[str] = Field(None, description="Issuing organization")
    date: Optional[str] = Field(None, description="Date obtained")
    expiry: Optional[str] = Field(None, description="Expiry date if applicable")
    credential_id: Optional[str] = Field(None, description="Credential ID")


class ExtractedData(BaseModel):
    """Complete extracted resume data."""
    contact_info: Optional[ContactInfo] = Field(default_factory=ContactInfo, description="Contact information")
    professional_summary: Optional[str] = Field(None, description="Professional summary or objective")
    work_experience: Optional[List[WorkExperience]] = Field(default_factory=list, description="Work experience")
    education: Optional[List[Education]] = Field(default_factory=list, description="Education")
    skills: Optional[Skills] = Field(default_factory=Skills, description="Skills")
    certifications: Optional[List[Certification]] = Field(default_factory=list, description="Certifications")
    projects: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="Projects")
    awards: Optional[List[str]] = Field(default_factory=list, description="Awards and honors")
    languages_spoken: Optional[List[str]] = Field(default_factory=list, description="Spoken languages")


class UploadResponse(BaseModel):
    """Response for resume upload."""
    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    extracted_data: ExtractedData = Field(..., description="Extracted resume data")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")


class ResumeResponse(BaseModel):
    """Response for resume retrieval."""
    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    extracted_data: ExtractedData = Field(..., description="Extracted resume data")
    created_at: datetime = Field(..., description="Upload timestamp")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    status_code: int = Field(..., description="HTTP status code")
