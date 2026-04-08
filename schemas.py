from __future__ import annotations

from typing import List
from pydantic import BaseModel, Field


class DriverFinding(BaseModel):
    title: str = Field(..., description="Short label for the driver")
    explanation: str = Field(..., description="1-3 sentence explanation")
    evidence: List[str] = Field(default_factory=list, description="Bulleted evidence from tools")
    supporting_factors: List[str] = Field(default_factory=list)


class Recommendation(BaseModel):
    action: str
    reasoning: str
    expected_benefit: str
    tradeoff: str


class BatteryAnalysisReport(BaseModel):
    historical_revenue: float
    perfect_revenue: float
    revenue_gap: float
    primary_driver: DriverFinding
    secondary_driver: DriverFinding
    recommendations: List[Recommendation]
    executive_summary: str
