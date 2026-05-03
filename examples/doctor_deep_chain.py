from langchain_core.tools import tool

@tool
def aurekai_doctor() -> str:
    """Run Aurekai doctor command."""
    import subprocess
    out = subprocess.run(["akai", "doctor", "--deep"], capture_output=True, text=True)
    return out.stdout + out.stderr

if __name__ == "__main__":
    print(aurekai_doctor.invoke({}))
