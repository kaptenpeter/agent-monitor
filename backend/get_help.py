
import sys
from agent_framework._agents import ChatAgent

with open("backend/chat_agent_help.txt", "w") as f:
    sys.stdout = f
    help(ChatAgent)
