import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from email_agent import build_agent, classify_email
from prompts import task_b_rules


class Router(BaseModel):
    reasoning: str = Field(description="One brief reason for the priority.")
    classification: Literal["lowest", "low", "medium", "high", "highest"]


def main():
    folder = Path(__file__).parent
    emails = json.loads((folder / "task_b_emails.json").read_text())
    agent = build_agent(Router, task_b_rules)
    results = []
    for email in emails:
        actual, reason = classify_email(agent, email, "task-b")
        result = dict(email)
        result["classification"] = actual
        result["reasoning"] = reason
        result["match"] = actual == email["expected"]
        results.append(result)
        (folder / "task_b_results.json").write_text(json.dumps(results, indent=2))
        print(email["id"], email["subject"], flush=True)
        print("Expected:", email["expected"], "| Agent:", actual, flush=True)
        print(reason, "\n", flush=True)

    (folder / "task_b_results.json").write_text(json.dumps(results, indent=2))
    passed = sum(result["match"] for result in results)
    print(f"Task B: {passed}/{len(results)} matched", flush=True)


if __name__ == "__main__":
    main()
