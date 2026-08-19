import os
from dotenv import load_dotenv

load_dotenv()

from colorama import init, Fore, Style
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command, Interrupt

from engine.graph import builder

init(autoreset=True)

checkpointer = MemorySaver()
app = builder.compile(checkpointer=checkpointer)


# ---------------- UI helpers ----------------

WIDTH = 64


def banner():
    print(Fore.CYAN + Style.BRIGHT + "\n" + "=" * WIDTH)
    print(Fore.CYAN + Style.BRIGHT + r"""
   ____  ___ ____  __  __
  / ___||   / ___|/ _|/ /   Supply Chain Risk Agent
  \___ \|  | |   | |_/ /    AI-Powered Risk & Operations
   ___) |  | |___|  _\ \    -----------------------------
  |____/|___\____|_| \_\    LangGraph · RAG · Live APIs
""")
    print(Fore.CYAN + Style.BRIGHT + "=" * WIDTH + "\n")


def section(title: str, emoji: str = ">", color=Fore.YELLOW):
    print("\n" + color + Style.BRIGHT + f"{emoji}  {title}")
    print(color + "-" * WIDTH)


def box(text: str, color=Fore.GREEN):
    print(color + "+" + "-" * (WIDTH - 2) + "+")
    for line in text.splitlines():
        for chunk in [line[i:i + WIDTH - 6] for i in range(0, len(line), WIDTH - 6)] or [""]:
            print(color + "| " + Style.RESET_ALL + chunk.ljust(WIDTH - 6) + color + " |")
    print(color + "+" + "-" * (WIDTH - 2) + "+")


def ask(prompt: str) -> str:
    return input(Fore.MAGENTA + Style.BRIGHT + prompt + Style.RESET_ALL).strip()


def spinner_msg(msg: str):
    print(Fore.BLUE + f"  {msg}...")


def success(msg: str):
    print(Fore.GREEN + Style.BRIGHT + f"  {msg}")


def fail(msg: str):
    print(Fore.RED + Style.BRIGHT + f"  {msg}")


# ---------------- Output formatting ----------------

def format_output(result: dict):
    if result.get("Final_Report"):
        section("FINAL RISK REPORT", "R", Fore.GREEN)
        box(result["Final_Report"], Fore.GREEN)
        success(f"Voice briefing saved -> {result.get('Audio_URL', 'N/A')}")

    elif result.get("Simple_Analysis"):
        section("SIMPLE DOCUMENT ANALYSIS", "D", Fore.CYAN)
        box(result["Simple_Analysis"].get("summary", "No summary generated."), Fore.CYAN)

    else:
        fail("Investigation ended without a final result (rejected or empty).")


def handle_interrupt(interrupt_obj: Interrupt) -> str:
    data = interrupt_obj.value
    section("HUMAN REVIEW REQUIRED", "H", Fore.YELLOW)
    print(Fore.WHITE + data.get("question", "Approve?"))
    if data.get("risk_analysis"):
        print()
        box(str(data["risk_analysis"]), Fore.YELLOW)

    decision = ask("\n> Type 'approve' or 'reject': ").lower()
    while decision not in ("approve", "reject"):
        decision = ask("  Please type 'approve' or 'reject': ").lower()
    return decision


# ---------------- Main investigation flow ----------------

def run_investigation():
    section("NEW INVESTIGATION", "S", Fore.CYAN)

    print(Fore.WHITE + "  [1] Company Database (structured records)")
    print(Fore.WHITE + "  [2] Upload Document (PDF / CSV / JSON / TXT)")
    source_choice = ask("\n> Choose data source: ")

    user_query = ask("\n> Enter your investigation query: ")

    initial_state = {
        "user_Query": user_query,
        "uploaded_document": None,
        "retry_count": 0,
    }

    if source_choice == "2":
        initial_state["uploaded_document"] = ask("> Enter document file path: ")

    thread_config = {"configurable": {"thread_id": "cli-session"}, "recursion_limit": 50}

    spinner_msg("Running investigation")

    # Use stream() to properly handle interrupts in LangGraph 0.3+
    result = None
    for chunk in app.stream(initial_state, config=thread_config):
        if "__interrupt__" in chunk:
            result = chunk
            break
        result = chunk

    while result and result.get("__interrupt__"):
        decision = handle_interrupt(result["__interrupt__"][0])
        spinner_msg("Resuming investigation")
        for chunk in app.stream(Command(resume=decision), config=thread_config):
            if "__interrupt__" in chunk:
                result = chunk
                break
            result = chunk

    # Extract final state from last chunk
    if result and isinstance(result, dict):
        # Get the node output (last key that's not __interrupt__)
        for key, val in result.items():
            if key != "__interrupt__" and isinstance(val, dict):
                result = val
                break

    format_output(result)


# ---------------- Test loop ----------------

if __name__ == "__main__":
    banner()
    print(Fore.YELLOW + "CLI Test Mode - FastAPI not connected yet\n")

    while True:
        try:
            run_investigation()
        except Exception as e:
            fail(f"Error: {e}")

        print()
        again = ask("> Run another investigation? (y/n): ").lower()
        if again != "y":
            print(Fore.CYAN + Style.BRIGHT + "\nExiting Supply Chain Risk Agent. Goodbye!\n")
            break