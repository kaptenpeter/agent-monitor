
import os
import sys

# Ensure root is in path
sys.path.append(os.getcwd())

from backend.agents import create_chat_client, create_project_manager, create_developer

try:
    client = create_chat_client()
    print("Chat client created.")
    
    pm = create_project_manager(client)
    print(f"PM Agent created: {pm.name}")
    
    dev = create_developer(client)
    print(f"Dev Agent created: {dev.name}")
    
    print("Agent verification SUCCESS.")
except Exception as e:
    print(f"Agent verification FAILED: {e}")
