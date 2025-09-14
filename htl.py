from dotenv import load_dotenv
load_dotenv()

from langchain.chat_models import init_chat_model
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
import random
import datetime

# Global portfolio to track holdings
portfolio = {}

class State(TypedDict):
    messages: Annotated[list, add_messages]

@tool
def get_stock_price(symbol: str) -> float:
    '''Return the current price of a stock given the stock symbol'''
    stock_prices = {
        "MSFT": 200.3, 
        "AAPL": 100.4, 
        "AMZN": 150.0, 
        "GOOGL": 120.5,
        "TSLA": 180.2
    }
    return stock_prices.get(symbol.upper(), 0.0)

@tool
def buy_stocks(symbol: str, quantity: int, total_price: float) -> str:
    '''Buy stocks - requires human approval'''
    
    # This is the HTL part - interrupt for human approval
    decision = interrupt(f"Do you want to buy {quantity} shares of {symbol} for ${total_price:.2f}?")
    
    if decision.lower() == "yes":
        if symbol in portfolio:
            portfolio[symbol] += quantity
        else:
            portfolio[symbol] = quantity
        return f"Successfully bought {quantity} shares of {symbol} for ${total_price:.2f}"
    else:
        return f"Purchase cancelled."

@tool  
def sell_stocks(symbol: str, quantity: int) -> str:
    '''Sell stocks - requires human approval'''
    
    if symbol not in portfolio or portfolio[symbol] < quantity:
        return f"You don't have enough {symbol} stocks to sell."
    
    current_price = get_stock_price(symbol)
    total_value = quantity * current_price
    
    # HTL - ask for approval
    decision = interrupt(f"Do you want to sell {quantity} shares of {symbol} for ${total_value:.2f}?")
    
    if decision.lower() == "yes":
        portfolio[symbol] -= quantity
        if portfolio[symbol] == 0:
            del portfolio[symbol]
        return f"Successfully sold {quantity} shares of {symbol} for ${total_value:.2f}"
    else:
        return f"Sale cancelled."

@tool
def check_portfolio() -> str:
    '''Check current portfolio'''
    if not portfolio:
        return "Your portfolio is empty."
    
    holdings = []
    for symbol, quantity in portfolio.items():
        price = get_stock_price(symbol)
        value = quantity * price
        holdings.append(f"{symbol}: {quantity} shares worth ${value:.2f}")
    
    return "Your portfolio:\n" + "\n".join(holdings)

# Setup tools and graph
tools = [get_stock_price, buy_stocks, sell_stocks, check_portfolio]

# Fix: Use correct model provider format
llm = init_chat_model("google_genai:gemini-2.0-flash")
llm_with_tools = llm.bind_tools(tools)

def chatbot_node(state: State):
    msg = llm_with_tools.invoke(state["messages"])
    return {"messages": [msg]}

memory = MemorySaver()
builder = StateGraph(State)
builder.add_node("chatbot", chatbot_node)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", "chatbot")
builder.add_edge("chatbot", END)
graph = builder.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "htl_demo"}}

print("HTL Trading Assistant - Human approval required for trades")
print("=" * 50)

# Simple demo
print("\nDemo: Buy 10 MSFT stocks")
state = graph.invoke({"messages": [{"role": "user", "content": "Buy 10 MSFT stocks"}]}, config=config)

# Check for interrupt (human approval needed)
interrupt_value = state.get("__interrupt__")
if interrupt_value:
    print(f"\nHuman approval needed: {interrupt_value}")
    decision = input("Your decision (yes/no): ")
    state = graph.invoke(Command(resume=decision), config=config)

print(f"Result: {state['messages'][-1].content}")

# Interactive mode
print("\n" + "=" * 50)
print("Interactive mode - type 'quit' to exit")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() == "quit":
        break
    
    state = graph.invoke({"messages": [{"role": "user", "content": user_input}]}, config=config)
    
    # Handle human approval
    interrupt_value = state.get("__interrupt__")
    if interrupt_value:
        print(f"\nApproval needed: {interrupt_value}")
        decision = input("Your decision (yes/no): ")
        state = graph.invoke(Command(resume=decision), config=config)
    
    print(f"Bot: {state['messages'][-1].content}")

print("Goodbye!")