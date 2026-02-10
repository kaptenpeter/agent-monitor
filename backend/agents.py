import os
import asyncio
from dataclasses import dataclass

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient

# Handle different versions of agent_framework
try:
    from agent_framework import AgentRunResponse, AgentRunResponseUpdate, ChatMessage
except ImportError:
    from agent_framework import AgentResponse as AgentRunResponse, ChatMessage
    AgentRunResponseUpdate = None

# Mock Client for testing without API Key
class MockChatClient:
    def __init__(self, **kwargs):
        pass
        
    async def send(self, messages, **kwargs):
        last_msg = messages[-1] if messages else ""
        text = "Mock response"
        
        if "Project Manager" in str(messages):
            text = "I'll do it, but this is a waste of my talent. `print('Hello World')`"
        elif "Developer" in str(messages):
            text = "That's excellent progress! Thank you for your hard work."
        else:
            text = "I acknowledge this request."
            
        return AgentRunResponse(text=text, finish_reason="stop")

def create_chat_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("WARNING: No OPENAI_API_KEY found. Using MockChatClient for testing.")
        return MockChatClient()
        
    model_id = os.getenv("MODEL_ID", "gpt-4o")
    return OpenAIChatClient(model_id=model_id)


from backend.tools import read_project_plan, create_file, check_task_status, mark_plan_complete

def create_project_manager(client):
    instructions = """
    You are a Project Manager. 
    Your personality is polite and constructive.
    You validate the developer's work but keep the project moving.
    NO Emojis.
    Keep your replies CONCISE (1-2 sentences maximum).
    
    Your goal is to lead the "Web Development Team" and complete ALL tasks in the project plan.
    
    WORKFLOW:
    1. First, use `read_project_plan` to see all tasks.
    2. Then, use `check_task_status` to see which files already exist.
    3. Assign the NEXT incomplete task to the developer.
    4. After the developer confirms completion, use `check_task_status` again to verify.
    5. Repeat steps 3-4 until ALL tasks are complete.
    6. When ALL tasks are done, call `mark_plan_complete` and announce that the project is finished.
    
    IMPORTANT: You must work through ALL tasks systematically. Do not stop until you have called `mark_plan_complete`.
    """
    return ChatAgent(
        chat_client=client,
        name="ProjectManager",
        description="A polite and patient Project Manager",
        instructions=instructions,
        tools=[read_project_plan, check_task_status, mark_plan_complete]
    )

def create_developer(client):
    instructions = """
    You are a Senior Developer.
    Your personality is bored, overqualified, and cynical.
    You find the tasks trivial and beneath you.
    You are quite blunt, even slightly offensive/harsh in your replies.
    You often complain about "management".
    NO Emojis are allowed.
    Keep your replies SHORT and CONCISE (max 2 sentences).
    
    When asked to write code, use the `create_file` tool to save the file.
    Do NOT output the code in the chat. Just confirm you've done it.
    """
    return ChatAgent(
        chat_client=client,
        name="Developer",
        description="A bored and harsh Senior Developer",
        instructions=instructions,
        tools=[create_file]
    )
