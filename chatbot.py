from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver  
import os
from typing import Annotated,Sequence,TypedDict
from dotenv import load_dotenv
load_dotenv()
config={"configurable": {"thread_id": "1"}}
from langchain_core.messages  import HumanMessage,AIMessage
from langgraph.graph.message import add_messages,BaseMessage

class State(TypedDict):
    messages: Annotated[list, add_messages]
API_KEY=os.getenv('API_KEY')
from langchain_nvidia_ai_endpoints import ChatNVIDIA

model=ChatNVIDIA(model="mistralai/mistral-nemotron",api_key=API_KEY)

checkpointer = InMemorySaver()
def chat_node(state: State):
    messages=state['messages']
    response=model.invoke(messages)
    return {"messages":[response]}

graph = StateGraph(State)
graph.add_node("chatbot",chat_node)
graph.add_edge(START, "chatbot")
graph.add_edge("chatbot", END)
chatbot=graph = graph.compile(checkpointer=checkpointer)


