# DSC 565 Assignment 4 Task B

Amaan Nazarie

This email agent uses LangChain structured output and a LangGraph memory checkpointer. The examples are fictional. The agent classifies messages and does not send emails.

## Run

Install the packages from requirements.txt. Copy .env.example to .env and choose a provider. For OpenAI, set MODEL_PROVIDER=openai and enter a valid API key in the local .env file. For Ollama, the configured model must already be installed and running. Local models can use substantial memory.

```sh
python -m pip install -r requirements.txt
python task_b.py
```

The script prints the expected category, actual classification, and brief reason. It saves results after each email. Never upload .env or an API key.

## Test status

There are 25 example emails, five for each priority. The live run returned the expected category for the first 16 emails. It was stopped during email 17 because the local model made the computer unresponsive. The last 9 classifications have not been verified. Expected labels are test targets, not reported agent results.

Based on the class Email_Agent_Memory_Part_1 starter.
