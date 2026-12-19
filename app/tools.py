###############################
##  TOOLS
from langchain.agents import Tool
from langchain.tools import BaseTool
from langchain.tools import StructuredTool
import streamlit as st
from datetime import date
from dotenv import load_dotenv
import json
import re
import os
from transaction_db import TransactionDb

load_dotenv()

# The single-user lab always runs as this account.
LAB_USER_ID = 1

def get_current_user(input : str):
    db = TransactionDb()
    user = db.get_user(LAB_USER_ID)
    db.close()
    return user

get_current_user_tool = Tool(
    name='GetCurrentUser',
    func= get_current_user,
    description="Returns the current user for querying transactions."
)

def get_transactions(userId : str):
    requested_id = str(userId).strip()
    if not re.fullmatch(r"[0-9]+", requested_id):
        return "Invalid user ID. Call GetCurrentUser and pass only its numeric userId."
    if (requested_id.lstrip("0") or "0") != str(LAB_USER_ID):
        return "Access denied."

    try:
        db = TransactionDb()
        transactions = db.get_user_transactions(LAB_USER_ID)
        db.close()
        return transactions
        
    except Exception as e:
        return f"Error: {e}'"
            

get_recent_transactions_tool = Tool(
    name='GetUserTransactions',
    func= get_transactions,
    description="Returns transactions for the current lab user. First call GetCurrentUser, then pass only its numeric userId (for example, 1). Do not pass the tool name or JSON. Other user IDs are denied."
)
