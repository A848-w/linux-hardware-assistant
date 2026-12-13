import os
import subprocess
from google import genai
from google.genai import types

# 1. Setup Gemini Client
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    api_key = input("Paste your Gemini API Key here: ").strip()

client = genai.Client(api_key=api_key)

# 2. Safe, Allow-Listed Command Runner (No arbitrary shell execution)
def run_safe_command(cmd_list):
    try:
        result = subprocess.run(cmd_list, capture_output=True, text=True, timeout=5, shell=False)
        if result.returncode != 0:
            return f"Command failed or permission denied: {result.stderr.strip()}"
        return result.stdout.strip()
    except FileNotFoundError:
        return f"Tool '{cmd_list[0]}' is not installed on this Linux system."
    except Exception as e:
        return f"Error: {str(e)}"

# 3. Hardware Inspection Tools for the AI
def get_cpu_info() -> str:
    """Gets CPU model, cores, and architecture using lscpu."""
    return run_safe_command(["lscpu"])

def get_memory_info() -> str:
    """Gets total, used, and free RAM using free -h."""
    return run_safe_command(["free", "-h"])

def get_ram_slots_and_max() -> str:
    """Checks RAM slots and max supported capacity (requires root/sudo)."""
    return run_safe_command(["dmidecode", "-t", "memory"])

def get_storage_info() -> str:
    """Gets disks, sizes, and whether SSD is NVMe or SATA using lsblk."""
    return run_safe_command(["lsblk", "-o", "NAME,SIZE,TYPE,TRAN,MODEL"])

def get_gpu_info() -> str:
    """Gets GPU and PCI device details using lspci."""
    return run_safe_command(["lspci"])

# 4. System Instructions (Prevents hallucination/guessing)
system_instruction = """
You are a Linux Hardware Q&A Assistant.
- ALWAYS call the provided tools to inspect the hardware before answering.
- NEVER guess hardware specs.
- If a tool says 'permission denied' (such as dmidecode requiring sudo) or 'tool not installed', clearly tell the user you cannot see that specific detail due to permissions/missing tool rather than guessing.
- Keep answers clear, accurate, and in plain English.
"""

# 5. Start Chat Session with Tool Calling & Follow-up Memory
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=[get_cpu_info, get_memory_info, get_ram_slots_and_max, get_storage_info, get_gpu_info],
        temperature=0.1,
    )
)

print("\n💻 Linux Hardware Assistant Ready! Type 'exit' to quit.\n")
while True:
    user_q = input("You: ")
    if user_q.lower() in ["exit", "quit"]:
        break
    response = chat.send_message(user_q)
    print(f"\nAssistant: {response.text}\n")
