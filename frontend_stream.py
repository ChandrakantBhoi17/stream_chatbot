import streamlit as st
from chatbot import chatbot
from langchain_core.messages  import HumanMessage


import uuid

def generate_thread():
    return uuid.uuid4()
if 'history' not  in st.session_state:
    st.session_state['history']=[]

if 'thread_list' not  in st.session_state:
    st.session_state['thread_list']=[]

if 'thread_id' not  in st.session_state:
    thread_id=generate_thread()
    st.session_state['thread_id']=thread_id
    st.session_state['thread_list'].append(thread_id)




for massage in st.session_state['history']:
    with st.chat_message(massage['role']):
        st.text(massage['content'])


user_input=st.chat_input(placeholder='Type here.....')


with st.sidebar:
    st.header("Chats")
    if st.button("New Chat", width="stretch"):
       thread_id=generate_thread()
       st.session_state['history']=[]
       st.session_state['thread_id']=thread_id
       st.session_state['thread_list'].insert(0, thread_id)
       
    for thread in st.session_state['thread_list']:
        # Create a unique key for each button to avoid DuplicateWidgetID errors
          if st.button(str(thread), width="stretch"):
               st.session_state['thread_id']=thread 
               st.session_state['history']=[]
               for msg in chatbot.get_state(config={"configurable": {"thread_id":st.session_state['thread_id']}}).values.get("messages",[]):
                   if isinstance(msg,HumanMessage):
                       role='user'
                   else:
                       role="assistant"
                   st.session_state['history'].append({"role":role,"content":msg.content})

               
              
              
        
    
   
    
    
  

if user_input:
    with st.chat_message('user'):
        st.text(user_input)
        st.session_state['history'].append({"role":"user","content":user_input})
    with st.chat_message('assistant'):
        ai_massage=st.write_stream(chunk.content for chunk,metadata in chatbot.stream({"messages":HumanMessage(content=user_input)},config={"configurable": {"thread_id":st.session_state['thread_id']},"user_id":"user_1"},stream_mode='messages'))
    
        st.session_state['history'].append({"role":"assistant","content":ai_massage})
 

 