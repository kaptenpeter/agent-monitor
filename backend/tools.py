import os

def read_project_plan() -> str:
    """Reads the project plan from dev/project_plan.md."""
    try:
        with open("dev/project_plan.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        return "Project plan not found."

def create_file(filename: str, content: str) -> str:
    """Creates or overwrites a file in the dev directory with the given content."""
    try:
        filepath = os.path.join("dev", filename)
        with open(filepath, "w") as f:
            f.write(content)
        return f"File {filename} created successfully."
    except Exception as e:
        return f"Error creating file {filename}: {e}"

def check_task_status() -> str:
    """Returns a list of files that exist in the dev directory. Use this to check which tasks have been completed."""
    try:
        if not os.path.exists("dev"):
            return "No files created yet. The dev directory does not exist."
        files = [f for f in os.listdir("dev") if os.path.isfile(os.path.join("dev", f))]
        if not files:
            return "No files created yet."
        return f"Completed files: {', '.join(sorted(files))}"
    except Exception as e:
        return f"Error checking task status: {e}"

def mark_plan_complete() -> str:
    """Call this when ALL tasks in the project plan have been completed. This will end the conversation."""
    return "[[PLAN_COMPLETE]]"
