from fastapi import APIRouter

from agentguard.api.schemas import SecurityScanRequest, SecurityScanResponse

from agentguard.security.security_pipeline import analyze_prompt


router = APIRouter(prefix="/api/v1/security", tags=["Security"])


@router.post("/scan", response_model=SecurityScanResponse)
async def scan_prompt(request: SecurityScanRequest):

    result = analyze_prompt(request.prompt)

    return SecurityScanResponse(
        agent_id=request.agent_id, action=result["overall_action"], **result
    )
