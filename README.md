 Python Terminal

## Overview
Python Terminal is a custom command-line interface (CLI) built in Python that mimics a real system terminal. It supports standard terminal operations, system monitoring, and AI-driven natural language commands.

---

## Features

### Standard Terminal Commands
- `ls` – List files in the current directory
- `pwd` – Show current working directory
- `cd <directory>` – Change directory
- `mkdir <folder>` – Create a new folder
- `rm <file>` – Remove a file
- `cpu` – Show CPU usage
- `mem` – Show memory usage
- `ps` – List top running processes

### AI-Driven Commands
- Users can type natural language queries such as:
  - `ai create a folder called demo`
  - `ai move file.txt to temp`
  - `ai remove oldfile.txt`
- The AI interprets the commands and executes them automatically.

---

## Requirements
- Python 3.7+
- Libraries:
  - `transformers`
  - `psutil`
  - `rich`
  - `prompt_toolkit`

Install dependencies using:


pip install transformers psutil rich prompt_toolkit
How to Run
Open a terminal or command prompt.

Navigate to the project directory:


cd D:\python_terminal
Run the Python terminal:


python main.py
Start typing commands or AI queries with the ai prefix.

Example Commands

ai create folder demo
ai move file.txt to temp
ai remove oldfile.txt
Author
Anjali Kumari
GitHub: https://github.com/anjalik1925











