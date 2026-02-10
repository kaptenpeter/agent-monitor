
try:
    from agent_framework import ChatAgent
    print("Success: from agent_framework import ChatAgent")
except ImportError as e:
    print(f"Error: {e}")
    try:
        from agent_framework._agents import ChatAgent
        print("Success: from agent_framework._agents import ChatAgent")
    except ImportError as e2:
        print(f"Error: {e2}")

try:
    from backend.agents import create_project_manager, create_developer, create_chat_client
    print("Success: Imported backend.agents")
except ImportError as e:
    print(f"Error importing backend.agents: {e}")
