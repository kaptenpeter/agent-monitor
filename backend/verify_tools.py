
import asyncio
import os
from dotenv import load_dotenv
from agent_framework import ChatAgent
from backend.agents import create_chat_client, create_project_manager, create_developer

load_dotenv()

async def verify_tools():
    print("Verifying agent tool usage...")
    client = create_chat_client()
    
    # Verify PM
    print("\n--- Project Manager ---")
    pm = create_project_manager(client)
    # Give a prompt that forces tool usage
    response = await pm.run("Please read the project plan and tell me the first task.")
    print(f"PM Response: {response.text}")
    
    # We can check if the tool was called by the response content (it should mention the first task from project_plan.md)
    # The first task is "Create a basic index.html file with a 'Hello World' message."
    if "index.html" in response.text or "Hello World" in response.text:
        print("SUCCESS: PM read the plan.")
    else:
        print("FAILURE: PM did not seem to read the plan.")

    # Verify Developer
    print("\n--- Developer ---")
    dev = create_developer(client)
    # Give a prompt that forces file creation
    response = await dev.run("Please create a file named 'test_file.txt' with the content 'This is a test.'")
    print(f"Dev Response: {response.text}")
    
    # Check if file exists
    if os.path.exists("dev/test_file.txt"):
        with open("dev/test_file.txt", "r") as f:
            content = f.read()
        if content == "This is a test.":
            print("SUCCESS: Developer created the file correctly.")
        else:
            print(f"FAILURE: File content mismatch. Expected 'This is a test.', got '{content}'")
        # Cleanup
        os.remove("dev/test_file.txt")
    else:
        print("FAILURE: Developer did not create the file.")

if __name__ == "__main__":
    asyncio.run(verify_tools())
