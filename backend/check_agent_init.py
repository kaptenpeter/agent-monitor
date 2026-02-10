
import inspect
from agent_framework._agents import ChatAgent
import agent_framework.chatkit

print("ChatAgent __init__ signature:")
print(inspect.signature(ChatAgent.__init__))

print("\nExploring agent_framework.chatkit...")
for name, obj in inspect.getmembers(agent_framework.chatkit):
    if inspect.isclass(obj):
        print(f"  Found Class: {name}")
