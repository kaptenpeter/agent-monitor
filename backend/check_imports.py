
try:
    import agent
    print("Successfully imported agent")
    print(dir(agent))
except ImportError:
    print("Failed to import agent")

try:
    import agent_framework
    print("Successfully imported agent_framework")
    print(dir(agent_framework))
except ImportError:
    print("Failed to import agent_framework")

try:
    import azure.ai.agents
    print("Successfully imported azure.ai.agents")
    print(dir(azure.ai.agents))
except ImportError:
    print("Failed to import azure.ai.agents")

try:
    from agent import Agent
    print("Successfully imported Agent from agent")
except ImportError:
    print("Failed to import Agent from agent")
