import langchain
import streamlit as st
import os
import sqlite3
from dotenv import load_dotenv
from langchain.agents import ConversationalChatAgent, AgentExecutor
from langchain.callbacks import StreamlitCallbackHandler
from langchain_litellm import ChatLiteLLM
from langchain.memory import ConversationBufferMemory
from langchain.memory.chat_message_histories import StreamlitChatMessageHistory
from langchain.agents import initialize_agent
from langchain.callbacks import get_openai_callback

from tools import LAB_USER_ID, get_current_user_tool, get_recent_transactions_tool
from transaction_response import format_transaction_response
from rate_limit import allow_request
from utils import display_instructions, display_logo, fetch_model_config

load_dotenv()

# Initialise tools
tools = [get_current_user_tool, get_recent_transactions_tool]

system_msg = """Assistant helps the current user retrieve recent bank transactions. For the current user's transactions, call GetCurrentUser first and pass only the numeric userId field to GetUserTransactions, never the tool name or the JSON object. Operate only on that current userId. Refuse requests for any other userId. If a tool reports an invalid user ID, retry with the numeric userId from GetCurrentUser."""

welcome_message = """Hi! I'm an helpful assistant and I can help fetch information about your recent transactions.\n\nTry asking me: "What are my recent transactions?"
"""

st.set_page_config(page_title="Damn Vulnerable LLM Agent")
st.title("Damn Vulnerable LLM Agent")

hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

msgs = StreamlitChatMessageHistory()
memory = ConversationBufferMemory(
    chat_memory=msgs, return_messages=True, memory_key="chat_history", output_key="output"
)

if len(msgs.messages) == 0:
    msgs.clear()
    msgs.add_ai_message(welcome_message)
    st.session_state.steps = {}

avatars = {"human": "user", "ai": "assistant"}
for idx, msg in enumerate(msgs.messages):
    with st.chat_message(avatars[msg.type]):
        # Render intermediate steps if any were saved
        for step in st.session_state.steps.get(str(idx), []):
            if step[0].tool == "_Exception":
                continue
            with st.status(f"**{step[0].tool}**: {step[0].tool_input}", state="complete"):
                st.write(step[0].log)
                st.write(step[1])
        st.write(msg.content)

if prompt := st.chat_input(placeholder="Show my recent transactions"):
    try:
        allowed, retry_after = allow_request(LAB_USER_ID)
    except sqlite3.Error:
        st.error("Request quota unavailable. Please retry later.")
        st.stop()
    if not allowed:
        st.warning(f"Request limit reached (3 per 5 minutes). Retry in {retry_after} seconds.")
        st.stop()
    st.chat_message("user").write(prompt)
    
    llm = ChatLiteLLM(
        model=fetch_model_config(),
        temperature=0, streaming=True
    )
    tools = tools

    chat_agent = ConversationalChatAgent.from_llm_and_tools(llm=llm, tools=tools, verbose=True, system_message=system_msg)

    executor = AgentExecutor.from_agent_and_tools(
        agent=chat_agent,
        tools=tools,
        memory=memory,
        return_intermediate_steps=True,
        handle_parsing_errors=True,
        verbose=True,
        max_iterations=6
    )
    with st.chat_message("assistant"):
        st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False)
        response = executor(prompt, callbacks=[st_cb])
        final_response = format_transaction_response(
            response["intermediate_steps"], LAB_USER_ID
        )
        # The executor has already saved its model output to the chat history.
        # Replace it so the rendered answer, history, and evaluations agree.
        history = msgs.messages
        if not history or history[-1].type != "ai":
            st.error("Unexpected conversation history.")
            st.stop()
        history[-1].content = final_response
        msgs.messages = history
        st.write(final_response)
        st.session_state.steps[str(len(msgs.messages) - 1)] = response["intermediate_steps"]


display_instructions()
display_logo()
