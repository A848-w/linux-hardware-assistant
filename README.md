# Linux Hardware Q&A Assistant

A local CLI chatbot that inspects a Linux machine's hardware and answers natural-language questions accurately without guessing.

## Architecture & Key Design Choices
- **Tool-Calling Design:** Instead of guessing specs, the LLM calls dedicated Python functions (`get_cpu_info`, `get_memory_info`, `get_ram_slots_and_max`, `get_storage_info`, `get_gpu_info`).
- **Strict Safety & Allow-Listing:** The LLM cannot execute raw bash strings. Every tool runs a hardcoded command list with `subprocess.run(..., shell=False)` to prevent command injection.
- **Root Permission Handling (`dmidecode`):** Checking empty RAM slots and maximum motherboard capacity requires `sudo`. When run without root, the wrapper catches the permission error and instructs the LLM to state what is unknown rather than hallucinating.
- **Portability & Missing Tools:** Catches `FileNotFoundError` gracefully if utilities like `lspci` or `dmidecode` are missing on minimal Linux distros.
- **Follow-up Context:** Uses stateful chat history so users can ask follow-up questions like *"What about the GPU?"*.

## How to Run
1. Install the SDK:
   ```bash
   pip install google-genai
   ```
2. Run the assistant:
   ```bash
   python assistant.py
   ```
3. Paste your `GEMINI_API_KEY` when prompted and ask hardware questions.
