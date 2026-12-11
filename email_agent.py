import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

from prompts import profile, triage_system_prompt, triage_user_prompt


class EmailState(MessagesState):
    classification: str
    reasoning: str


def build_agent(schema, rules):
    load_dotenv(Path(__file__).with_name(".env"))
    if os.environ.get("MODEL_PROVIDER", "ollama") == "openai":
        if not os.environ.get("OPENAI_API_KEY"):
            raise SystemExit("Add OPENAI_API_KEY to the local .env file before running.")
        model = init_chat_model("openai:gpt-4o-mini", temperature=0,
                                timeout=60, max_retries=2)
        router = model.with_structured_output(schema)
    else:
        model = ChatOllama(model=os.environ.get("OLLAMA_MODEL", "gemma4:e2b-it-qat"),
                           temperature=0, num_ctx=8192)
        router = model.with_structured_output(schema, method="json_schema")
    system_prompt = triage_system_prompt.format(rules=rules, **profile)

    def triage(state):
        result = router.invoke(
            [{"role": "system", "content": system_prompt}] + state["messages"][-5:]
        )
        return {
            "classification": result.classification,
            "reasoning": result.reasoning,
            "messages": [{"role": "assistant", "content": result.model_dump_json()}],
        }

    graph = StateGraph(EmailState)
    graph.add_node("triage", triage)
    graph.add_edge(START, "triage")
    graph.add_edge("triage", END)
    return graph.compile(checkpointer=InMemorySaver())


def classify_email(agent, email, thread_id):
    prompt = triage_user_prompt.format(
        author=email["from"],
        to="Amaan Nazarie <amaan@example.com>",
        subject=email["subject"],
        body=email["body"],
    )
    result = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        {"configurable": {"thread_id": thread_id}},
    )
    return result["classification"], result["reasoning"]
