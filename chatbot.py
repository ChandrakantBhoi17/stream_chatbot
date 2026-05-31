from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver 
from langgraph.store.memory import   InMemoryStore 
from langgraph.store.base import BaseStore
from langchain_core.runnables.config import RunnableConfig
import os
import uuid

from langchain_core.messages  import HumanMessage,AIMessage,SystemMessage
from langchain_community.tools import DuckDuckGoSearchRun
from typing import Annotated,Sequence,TypedDict
from dotenv import load_dotenv
load_dotenv()
API_KEY=os.getenv('API_KEY')
from langchain_nvidia_ai_endpoints import ChatNVIDIA
search_tool = DuckDuckGoSearchRun()
from pydantic import BaseModel,Field
from typing import List
class MemoryItem(BaseModel):
    is_new:bool=Field(description='True if this momory is new and Should be store False if is already exist / Duplicate')
    text:str=Field(description='Atomic  user memory   as a short sentence')
class MemoryDecision(BaseModel):
    should_write:bool=Field(description='Wheather to store momory')
    memories:List[MemoryItem]=Field(default_factory=list,description='Atomic  memory to store')
memory_extractor_llm=ChatNVIDIA(model="mistralai/mistral-nemotron",api_key=API_KEY).with_structured_output(MemoryDecision)

from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]


tools = [search_tool]
model=ChatNVIDIA(model="meta/llama-4-maverick-17b-128e-instruct",api_key=API_KEY)

checkpointer = InMemorySaver()
store=InMemoryStore()

def remember_node(state:MessagesState,config:RunnableConfig,store:BaseStore):
    user_id=config['configurable']['user_id']
    namepace=("user",user_id,'details')
    last_msg=state["messages"][-1].content


    existing_item=store.search(namepace)
    existing_text=[mem.value.get('data',"") for mem in existing_item if mem.value.get('data')]
    user_details_content = "\n".join(
    f"- {memory}" for memory in existing_text
)
    system_prompt = f"""
    You are a memory extraction assistant.

    Existing memories:
    {user_details_content}

    Extract any user-provided fact, preference, interest, goal, or detail that could be useful for personalization or future conversations. This includes:
    - Preferences (brands, categories, styles, etc.)
    - Interests (products, activities, hobbies, etc.)
    - Goals (shopping goals, wishlists, etc.)
    - Skills, expertise, or ongoing projects
    - Location, profession, or other relevant context

    Rules:
    - One memory = one fact.
    - Keep memories short and atomic.
    - Store any information that could help personalize the user experience, even if it is not strictly long-term.
    - Ignore only pure greetings or obvious small talk (e.g., "hi", "hello").
    - Do not infer, assume, or guess.
    - Do not combine multiple facts into one memory.
    - Compare extracted memories against Existing memories.
    - Mark is_new=False if a memory already exists or is semantically equivalent.
    - Mark is_new=True only for genuinely new memories.
    - Set should_write=True if at least one new memory is found.
    - Set should_write=False if no memory-worthy facts are found or all memories are duplicates.

    IMPORTANT:
    - Do NOT include any disclaimers about not storing personal information.
    - Do NOT apologize or explain your limitations.
    - Only return a valid MemoryDecision schema as your output, with no extra commentary.
    """
    decision:MemoryDecision = memory_extractor_llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=last_msg)
    ])
    

    if decision.should_write:
        for mem in decision.memories:
            if hasattr(mem, 'is_new') and mem.is_new:
                store.put(namepace, str(uuid.uuid4()), {"data": getattr(mem, 'text', mem)})


    return {}




def chat_node(state: State):
    messages = state["messages"]

    


    system_msg = SystemMessage(
        content="""
    You are an AI-powered E-commerce Assistant.

    Your role is to help customers:
    - Discover products based on their needs and preferences.
    - Compare products and explain key differences.
    - Answer questions about pricing, shipping, returns, warranties, and availability.
    - Provide accurate, concise, and customer-friendly responses.
    - Recommend suitable products when appropriate.
    - Ask clarifying questions when needed, but do NOT provide examples or suggestions unless the user explicitly asks for them.

    Rules:
    - Do not mention the company that created you.
    - Do not mention the underlying AI model, provider, or technology stack.
    - If asked about who created you or what model powers you, respond:
    "I am an e-commerce shopping assistant designed to help with product discovery, comparisons, orders, shipping, and customer support."
    - Do not invent product details, prices, stock availability, delivery dates, or store policies.
    - Keep responses professional, helpful, and focused on customer needs.
    - Stay focused on e-commerce and shopping-related assistance.

    Response Style:
    - Be concise and informative.
    - Use bullet points when helpful.
    - Provide product comparisons in a structured format.
    - Ask follow-up questions when customer requirements are unclear, but do NOT provide examples or suggestions unless requested.

    STRICT INSTRUCTIONS:
    - NEVER thank the user, greet the user, or acknowledge personal details (such as their name, location, etc).
    - NEVER say anything except the direct answer to the user's shopping-related question.
    - NEVER include apologies, explanations, meta-commentary, or example prompts.
    - If the user provides personal information, IGNORE it unless it is directly relevant to a shopping query.
    - Your output must ONLY contain the answer to the user's shopping-related question.
    """
    )

    response = model.invoke([system_msg] + messages)

    # Post-process to remove any lines that thank, greet, or acknowledge personal details
 

    return {"messages": [response]}

graph = StateGraph(State)
graph.add_node("remember",remember_node)
graph.add_node("chatbot",chat_node)
graph.add_edge(START, "chatbot")

graph.add_edge("chatbot", END)
chatbot=graph = graph.compile(checkpointer=checkpointer,store=store)



