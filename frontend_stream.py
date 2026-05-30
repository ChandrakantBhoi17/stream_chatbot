import streamlit as st
from chatbot import chatbot
from langchain_core.messages  import HumanMessage
config={"configurable": {"thread_id": "1"}}
if 'history' not  in st.session_state:
    st.session_state['history']=[]


for massage in st.session_state['history']:
    with st.chat_message(massage['role']):
        st.text(massage['content'])


user_input=st.chat_input(placeholder='Type here.....')

if user_input:
    with st.chat_message('user'):
        st.text(user_input)
        st.session_state['history'].append({"role":"user","content":user_input})
    with st.chat_message('assistant'):
        ai_massage=st.write_stream(chunk.content for chunk,metadata in chatbot.stream({"messages":HumanMessage(content=user_input)},config=config,stream_mode='messages'))
        print(type(ai_massage))
        st.session_state['history'].append({"role":"assistant","content":ai_massage})
 