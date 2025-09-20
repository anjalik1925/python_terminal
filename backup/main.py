import os
import subprocess
import psutil
import re
from rich.console import Console
from rich.table import Table
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from transformers import pipeline

# ---------------- AI/NLP SETUP ----------------
nlp = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

intents = {
    "list files": "ls",
    "show current directory": "pwd",
    "change directory": "cd",
    "make folder": "mkdir",
    "remove file": "rm",
    "check cpu": "cpu",
    "check memory": "mem",
    "show processes": "ps"
}

# ---------------- NATURAL LANGUAGE TO MULTI-COMMANDS ----------------
def natural_to_commands(user_text):
    """
    Convert natural language input into a list of system commands.
    Supports multiple operations separated by 'and', 'then', or ';'.
    """
    steps = []
    parts = re.split(r'\band\b|\bthen\b|;', user_text, flags=re.IGNORECASE)

    for part in parts:
        part = part.strip()
        if not part:
            continue
        lower_part = part.lower()

        # Create folder
        if "create" in lower_part and "folder" in lower_part:
            folder_name = None
            if "called" in lower_part:
                folder_name = part.lower().split("called", 1)[1].strip()
            elif "named" in lower_part:
                folder_name = part.lower().split("named", 1)[1].strip()
            else:
                folder_name = part.split()[-1]
            steps.append(f"mkdir {folder_name}")
            continue

        # Move file
        if "move" in lower_part and "to" in lower_part:
            idx_move = lower_part.index("move")
            idx_to = lower_part.index("to")
            file_name = part[idx_move + len("move"):idx_to].strip()
            dest = part[idx_to + len("to"):].strip()
            steps.append(f"move {file_name} {dest}")
            continue

        # Remove file
        if "remove" in lower_part and "file" in lower_part:
            found = False
            for w in part.split():
                if "." in w:
                    steps.append(f"rm {w}")
                    found = True
                    break
            if not found:
                steps.append(f"rm {part.split()[-1]}")
            continue

        # Change directory
        if "change" in lower_part and "directory" in lower_part:
            if "to" in lower_part:
                path_name = part.lower().split("to", 1)[1].strip()
                steps.append(f"cd {path_name}")
            else:
                steps.append(f"cd {part.split()[-1]}")
            continue

        # Fallback to NLP
        labels = list(intents.keys())
        result = nlp(part, labels)
        best_label = result["labels"][0]
        steps.append(intents[best_label])

    return steps

# ---------------- TERMINAL SETUP ----------------
console = Console()
commands = ["ls", "cd", "pwd", "mkdir", "rm", "cpu", "mem", "ps", "clear", "help", "exit", "ai"]
command_completer = WordCompleter(commands, ignore_case=True)
session = PromptSession(completer=command_completer)

# ---------------- EXECUTE COMMAND ----------------
def execute_command(cmd):
    try:
        if cmd.startswith("cd "):
            path = cmd.split(" ", 1)[1]
            if os.path.isdir(path):
                os.chdir(path)
                return f"[green]Changed directory to[/green] [yellow]{os.getcwd()}[/yellow]"
            else:
                return f"[red]Directory '{path}' does not exist[/red]"

        elif cmd == "pwd":
            return f"[cyan]{os.getcwd()}[/cyan]"

        elif cmd == "ls":
            items = os.listdir()
            return "\n".join([f"[blue]{item}[/blue]" for item in items])

        elif cmd.startswith("mkdir "):
            folder = cmd.split(" ", 1)[1]
            if not os.path.exists(folder):
                os.mkdir(folder)
                return f"[green]Folder '{folder}' created[/green]"
            else:
                return f"[yellow]Folder '{folder}' already exists[/yellow]"

        elif cmd.startswith("rm "):
            file = cmd.split(" ", 1)[1]
            if os.path.exists(file):
                os.remove(file)
                return f"[red]File '{file}' removed[/red]"
            else:
                return f"[yellow]File '{file}' does not exist[/yellow]"

        elif cmd.startswith("move "):
            parts = cmd.split(" ", 2)
            if len(parts) == 3:
                src, dest = parts[1], parts[2]
                if os.path.exists(src):
                    if not os.path.exists(dest):
                        os.makedirs(dest)
                    os.replace(src, os.path.join(dest, os.path.basename(src)))
                    return f"[green]Moved '{src}' to '{dest}'[/green]"
                else:
                    return f"[yellow]File '{src}' does not exist[/yellow]"
            else:
                return "[red]Error: Invalid move command[/red]"

        elif cmd == "cpu":
            return f"[magenta]CPU Usage: {psutil.cpu_percent()}%[/magenta]"

        elif cmd == "mem":
            return f"[magenta]Memory Usage: {psutil.virtual_memory().percent}%[/magenta]"

        elif cmd == "ps":
            table = Table(title="Processes (Top 10)")
            table.add_column("PID", style="cyan")
            table.add_column("Name", style="green")
            for p in list(psutil.process_iter(['pid', 'name']))[:10]:
                table.add_row(str(p.info['pid']), p.info['name'])
            console.print(table)
            return ""

        elif cmd == "clear":
            os.system("cls" if os.name == "nt" else "clear")
            return ""

        elif cmd == "help":
            return "[yellow]Available commands:[/yellow] " + ", ".join(commands)

        else:
            result = subprocess.getoutput(cmd)
            return f"[white]{result}[/white]"

    except Exception as e:
        return f"[red]Error: {e}[/red]"

# ---------------- TERMINAL LOOP ----------------
def terminal():
    console.print("[bold blue]🚀 Python Terminal (type 'exit' to quit)[/bold blue]")
    while True:
        try:
            cmd = session.prompt(">>> ")
        except KeyboardInterrupt:
            continue
        except EOFError:
            break

        # ---------------- AI COMMAND HANDLING ----------------
        if cmd.lower().startswith("ai "):
            nl_query = cmd[3:]  # remove 'ai ' prefix
            commands_list = natural_to_commands(nl_query)
            for single_cmd in commands_list:
                console.print(f"[yellow]AI → Interpreted as: {single_cmd}[/yellow]")
                output = execute_command(single_cmd)
                if output:
                    console.print(output)
            continue

        if cmd.lower() in ["exit", "quit"]:
            console.print("[bold yellow]Goodbye 👋[/bold yellow]")
            break

        output = execute_command(cmd)
        if output:
            console.print(output)

if __name__ == "__main__":
    terminal()
