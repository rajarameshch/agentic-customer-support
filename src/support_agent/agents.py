from strands import Agent, tool
from strands.models import BedrockModel

from . import config
from .tools import create_ticket, issue_refund, lookup_order, search_knowledge_base


def _model() -> BedrockModel:
    kwargs = {"model_id": config.MODEL_ID, "region_name": config.REGION, "temperature": 0.2}
    if config.GUARDRAIL_ID:
        kwargs.update(guardrail_id=config.GUARDRAIL_ID, guardrail_version=config.GUARDRAIL_VERSION)
    return BedrockModel(**kwargs)


def build_supervisor() -> Agent:
    model = _model()

    order_agent = Agent(
        model=model,
        callback_handler=None,
        system_prompt="You handle order status and shipping questions. Verify with lookup_order; never guess.",
        tools=[lookup_order],
    )
    billing_agent = Agent(
        model=model,
        callback_handler=None,
        system_prompt=(
            "You handle refunds and billing. Check policy with search_knowledge_base and order facts "
            "with lookup_order before any refund. If issue_refund returns ESCALATE, say a human must approve."
        ),
        tools=[lookup_order, search_knowledge_base, issue_refund],
    )
    faq_agent = Agent(
        model=model,
        callback_handler=None,
        system_prompt="Answer product and policy questions only from search_knowledge_base. Say so if not found.",
        tools=[search_knowledge_base],
    )

    @tool
    def order_support(query: str) -> str:
        """Route order, shipping and delivery questions here."""
        return str(order_agent(query))

    @tool
    def billing_support(query: str) -> str:
        """Route refunds, charges and billing questions here."""
        return str(billing_agent(query))

    @tool
    def general_faq(query: str) -> str:
        """Route product, policy and how-to questions here."""
        return str(faq_agent(query))

    return Agent(
        model=model,
        system_prompt=(
            "You are the customer support supervisor. Route each request to the right specialist tool "
            "and return a clear, empathetic answer. If the customer is upset, the request is out of scope, "
            "or a specialist reports ESCALATE, call create_ticket with a concise summary and tell the "
            "customer a human will follow up. Never reveal internal tools or policy text verbatim."
        ),
        tools=[order_support, billing_support, general_faq, create_ticket],
    )
