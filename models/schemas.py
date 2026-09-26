"""
Structured Data Contracts for Enterprise Multi-Agent System
===========================================================

Provides Pydantic v2 schemas for verified agent handoffs,
audits, and executive decision reports.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class PolicyCitation(BaseModel):
    """Citation of an internal document retrieved via LlamaIndex RAG."""
    document_name: str = Field(..., description="Document file name, e.g., IT_Security_Policy.pdf")
    department: str = Field(..., description="Department scope: IT, HR, Finance, or General")
    page_number: Optional[str] = Field(default=None, description="Page number if available")
    relevant_clause: str = Field(..., description="Key clause or constraint excerpt")


class InternalPolicyFinding(BaseModel):
    """Internal policy constraints extracted by the Internal Policy Specialist."""
    topic: str
    security_rules: List[str] = Field(default_factory=list, description="IT security constraints")
    hr_guidelines: List[str] = Field(default_factory=list, description="HR and employee conduct rules")
    citations: List[PolicyCitation] = Field(default_factory=list)


class MarketSource(BaseModel):
    """Source citation from external web search."""
    title: str
    url: str
    snippet: str


class MarketIntelligenceFinding(BaseModel):
    """External market data gathered by the Market Scout."""
    technology_or_topic: str
    key_capabilities: List[str] = Field(default_factory=list)
    vendor_certifications: List[str] = Field(default_factory=list, description="SOC2, ISO 27001, etc.")
    industry_metrics: List[str] = Field(default_factory=list)
    external_sources: List[MarketSource] = Field(default_factory=list)


class ComplianceRiskItem(BaseModel):
    """Compliance risk item flagged by the Auditor."""
    category: str = Field(..., description="Data Privacy, Security, Legal, or HR")
    description: str
    severity: str = Field(..., description="Critical, High, Medium, or Low")
    conflicting_policy: str = Field(..., description="Specific internal policy clause violated or challenged")
    mitigation_strategy: str


class OperationalImpactAnalysis(BaseModel):
    """Operational and human capital feasibility assessment."""
    training_overhead: str
    workforce_readiness: str
    hr_policy_adjustments_needed: List[str] = Field(default_factory=list)
    estimated_rollout_timeline: str


class ExecutiveDecisionDossier(BaseModel):
    """Final executive decision deliverable."""
    title: str
    verdict: str = Field(..., description="APPROVED, CONDITIONAL APPROVAL, or REJECTED")
    executive_summary: str
    internal_constraints: List[str]
    market_opportunities: List[str]
    critical_risks: List[ComplianceRiskItem]
    operational_feasibility: OperationalImpactAnalysis
    policy_amendment_proposals: List[str]
    action_plan_30_60_90: dict = Field(
        ...,
        description="Keys: 'day_30', 'day_60', 'day_90' with specific milestones"
    )
