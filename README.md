# LangGraph-ToolAgent

LangGraph-ToolAgent is a Python-based project that demonstrates how to build intelligent agents using the **LangGraph** framework. These agents can process user queries, invoke tools dynamically, and provide insightful responses. The project integrates **LangChain**, **LangSmith**, and **LangGraph** to create a robust and modular tool-calling agent.

## Features

- **Dynamic Tool Invocation**: The agent can call tools like stock price fetchers, weather information providers, and more based on user queries.
- **Graph-Based Workflow**: Uses LangGraph to define a stateful graph for managing conversation flow.
- **Custom Tools**: Includes tools for:
  - Fetching stock prices
  - Calculating tips
  - Providing weather updates
  - Offering programming help
- **Human-in-the-Loop (HTL)**: Supports human approval for critical actions like buying or selling stocks.
- **Interactive Mode**: Allows real-time conversations with the agent.
- **Visualization**: Generates a visual representation of the agent's workflow graph.
- **Traceability**: Integrated with LangSmith for monitoring and debugging.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/LangGraph-ToolAgent.git
   cd LangGraph-ToolAgent
