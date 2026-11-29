"""AgentCore Runtime entrypoint. Local: python -m support_agent.app"""
from bedrock_agentcore.runtime import BedrockAgentCoreApp

from .agents import build_supervisor
from .guardrails import redact

app = BedrockAgentCoreApp()
_supervisor = None


@app.entrypoint
def invoke(payload: dict) -> dict:
    global _supervisor
    if _supervisor is None:
        _supervisor = build_supervisor()
    prompt = redact(payload.get("prompt", ""))
    return {"response": str(_supervisor(prompt))}


if __name__ == "__main__":
    app.run()
