
import agent_framework
import pkgutil
import inspect

def explore_module(module, indent=0):
    print(" " * indent + f"Module: {module.__name__}")
    for name, obj in inspect.getmembers(module):
        if inspect.isclass(obj) and "Agent" in name:
             print(" " * (indent + 2) + f"Found Class: {name}")

    if hasattr(module, "__path__"):
        for importer, modname, ispkg in pkgutil.iter_modules(module.__path__):
            print(" " * (indent + 2) + f"Submodule: {modname}")
            try:
                submod = importer.find_module(modname).load_module(modname)
               # explore_module(submod, indent + 4) # too recursive
            except:
                pass

print("Exploring agent_framework...")
explore_module(agent_framework)

try:
    import azure.ai.agents
    print("\nExploring azure.ai.agents...")
    explore_module(azure.ai.agents)
except ImportError:
    pass
