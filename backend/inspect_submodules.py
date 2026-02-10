
import agent_framework._agents
import agent_framework.openai
import inspect

def explore_module(module, name):
    print(f"Exploring {name}...")
    for name, obj in inspect.getmembers(module):
        if inspect.isclass(obj):
             print(f"  Found Class: {name}")

try:
    explore_module(agent_framework._agents, "agent_framework._agents")
except Exception as e:
    print(f"Error exploring _agents: {e}")

try:
    explore_module(agent_framework.openai, "agent_framework.openai")
except Exception as e:
    print(f"Error exploring openai: {e}")
