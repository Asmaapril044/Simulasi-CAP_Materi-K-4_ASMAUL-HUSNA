"""
logger.py — Logging berwarna untuk simulasi CAP
Kelompok 4 — Scalable Systems Design
"""

import time
from colorama import Fore, Style, init

init(autoreset=True)

def header(title: str):
    line = "=" * 65
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{line}")
    print(f"  {title}")
    print(f"{line}{Style.RESET_ALL}\n")

def section(title: str):
    print(f"\n{Fore.YELLOW}{Style.BRIGHT}▶ {title}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'-' * 55}{Style.RESET_ALL}")

def success(msg: str):
    print(f"  {Fore.GREEN}✅ {msg}{Style.RESET_ALL}")

def error(msg: str):
    print(f"  {Fore.RED}❌ {msg}{Style.RESET_ALL}")

def warning(msg: str):
    print(f"  {Fore.YELLOW}⚠️  {msg}{Style.RESET_ALL}")

def info(msg: str):
    print(f"  {Fore.CYAN}ℹ️  {msg}{Style.RESET_ALL}")

def node_log(node_name: str, msg: str, ok: bool = True):
    color = Fore.GREEN if ok else Fore.RED
    icon = "✅" if ok else "❌"
    print(f"  {color}[{node_name}] {icon} {msg}{Style.RESET_ALL}")

def separator():
    print(f"\n{Fore.WHITE}{'─' * 65}{Style.RESET_ALL}\n")

def result_table(headers, rows):
    """Print simple table"""
    col_widths = [max(len(str(h)), max((len(str(r[i])) for r in rows), default=0)) 
                  for i, h in enumerate(headers)]
    
    def row_str(row):
        return " | ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(row))
    
    divider = "-+-".join("-" * w for w in col_widths)
    print(f"\n  {Fore.WHITE}{row_str(headers)}")
    print(f"  {divider}")
    for row in rows:
        print(f"  {row_str(row)}")
    print()

def pause(seconds: float = 0.5):
    time.sleep(seconds)
