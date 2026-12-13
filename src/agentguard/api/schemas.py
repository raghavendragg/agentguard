from pydantic import BaseModel, Field


class SecurityScanRequest(BaseModel):
    agent_id: str = Field(
        ..., min_length=1, description="Unique identifier of the AI agent"
    )

    prompt: str = Field(..., description="User prompt to analyze")


class InjectionAnalysis(BaseModel):
    is_suspicious: bool
    risk_score: int
    risk_level: str
    matched_patterns: list[str]
    action: str


class PIIAnalysis(BaseModel):
    contains_sensitive_data: bool
    entity_counts: dict[str, int]
    total_entities: int


class SecurityScanResponse(BaseModel):
    agent_id: str
    is_suspicious: bool
    action: str
    overall_action: str
    injection_analysis: InjectionAnalysis
    pii_analysis: PIIAnalysis
    sanitized_prompt: str


class PolicyCheckRequest(BaseModel):
    agent_id: str = Field(..., min_length=1)
    tool_name: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1)


class PolicyCheckResponse(BaseModel):
    agent_id: str
    tool_name: str
    action: str
    decision: str
    reason: str
