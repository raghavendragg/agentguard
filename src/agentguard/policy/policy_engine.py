from agentguard.policy.agent_policies import AGENT_POLICIES


def evaluate_policy(agent_id: str, tool_name: str, action: str) -> dict:

    # Step 1: Check whether agent exists
    agent_policy = AGENT_POLICIES.get(agent_id)

    if agent_policy is None:
        return {
            "agent_id": agent_id,
            "tool_name": tool_name,
            "action": action,
            "decision": "DENY",
            "reason": "Unknown agent",
        }

    # Step 2: Check allowed tool
    if tool_name not in agent_policy["allowed_tools"]:
        return {
            "agent_id": agent_id,
            "tool_name": tool_name,
            "action": action,
            "decision": "DENY",
            "reason": "Tool not permitted for this agent",
        }

    # Step 3: Check allowed action
    if action not in agent_policy["allowed_actions"]:
        return {
            "agent_id": agent_id,
            "tool_name": tool_name,
            "action": action,
            "decision": "DENY",
            "reason": "Action not permitted for this agent",
        }

    # Step 4: Allow authorized request
    return {
        "agent_id": agent_id,
        "tool_name": tool_name,
        "action": action,
        "decision": "ALLOW",
        "reason": "Policy validation successful",
    }
