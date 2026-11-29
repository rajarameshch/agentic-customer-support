# Agentic Customer Support

Supervisor agent that routes to specialist agents (orders, billing, FAQ) and escalates to a human ticket.
Built with Strands Agents on Amazon Bedrock, deployable to Bedrock AgentCore Runtime.

```
customer -> redact PII -> Supervisor -> order_support | billing_support | general_faq
                                     \-> create_ticket (escalation)
```

## Layout
- `src/support_agent/backends.py` - business logic and policy (refund limits), framework-free, unit tested
- `src/support_agent/tools.py` - Strands `@tool` wrappers
- `src/support_agent/agents.py` - specialists + supervisor
- `src/support_agent/guardrails.py` - input redaction (add Bedrock Guardrails via env)
- `src/support_agent/app.py` - AgentCore entrypoint

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env          # set region/model; needs AWS credentials with Bedrock access
pytest
python -m support_agent.app   # serves on :8080
curl -s localhost:8080/invocations -H 'content-type: application/json' \
  -d '{"prompt":"Where is order A1001?"}'
```

## Deploy to AgentCore
```bash
pip install bedrock-agentcore-starter-toolkit
agentcore configure -e src/support_agent/app.py
agentcore launch
```

## Next steps
Real CRM/OMS via MCP servers, Bedrock Knowledge Base for RAG, AgentCore Memory/Identity/Observability,
and an eval set of real tickets (resolution rate, escalation accuracy, refund correctness).
