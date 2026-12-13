from fastapi import APIRouter

from agentguard.api.schemas import PolicyCheckRequest, PolicyCheckResponse

from agentguard.policy.policy_engine import evaluate_policy


router = APIRouter(prefix="/api/v1/policy", tags=["Policy"])


@router.post("/evaluate", response_model=PolicyCheckResponse)
async def check_policy(request: PolicyCheckRequest):

    result = evaluate_policy(
        agent_id=request.agent_id, tool_name=request.tool_name, action=request.action
    )

    return PolicyCheckResponse(**result)
