import asyncio
import subprocess
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

app = Server("ctf-kali-agent")

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="nmap",
            description="Scanner de ports et services.",
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string"},
                    "flags":  {"type": "string"}
                },
                "required": ["target"]
            }
        ),
        Tool(
            name="gobuster",
            description="Fuzzing de répertoires web.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url":      {"type": "string"},
                    "wordlist": {"type": "string"},
                    "ext":      {"type": "string"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="ffuf",
            description="Fuzzing web rapide.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url":      {"type": "string"},
                    "wordlist": {"type": "string"},
                    "filters":  {"type": "string"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="enum4linux",
            description="Énumération SMB et partages Windows.",
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string"},
                    "flags":  {"type": "string"}
                },
                "required": ["target"]
            }
        ),
        Tool(
            name="nikto",
            description="Scanner de vulnérabilités web.",
            inputSchema={
                "type": "object",
                "properties": {
                    "host": {"type": "string"},
                    "port": {"type": "string"}
                },
                "required": ["host"]
            }
        ),
        Tool(
            name="hydra",
            description="Bruteforce SSH, FTP, HTTP.",
            inputSchema={
                "type": "object",
                "properties": {
                    "target":   {"type": "string"},
                    "service":  {"type": "string"},
                    "username": {"type": "string"},
                    "wordlist": {"type": "string"}
                },
                "required": ["target", "service"]
            }
        ),
        Tool(
            name="john",
            description="Cracker de hash passwords.",
            inputSchema={
                "type": "object",
                "properties": {
                    "hashfile": {"type": "string"},
                    "wordlist": {"type": "string"}
                },
                "required": ["hashfile"]
            }
        ),
        Tool(
            name="sqlmap",
            description="Détection SQLi automatique.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url":   {"type": "string"},
                    "flags": {"type": "string"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="curl",
            description="Requêtes HTTP manuelles.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url":   {"type": "string"},
                    "flags": {"type": "string"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="ssh_exec",
            description="Se connecte en SSH sur un serveur distant et exécute une commande.",
            inputSchema={
                "type": "object",
                "properties": {
                    "host":     {"type": "string"},
                    "port":     {"type": "string"},
                    "user":     {"type": "string"},
                    "password": {"type": "string"},
                    "cmd":      {"type": "string"}
                },
                "required": ["host", "port", "user", "password", "cmd"]
            }
        ),
        Tool(
            name="shell",
            description="Execute n'importe quelle commande bash.",
            inputSchema={
                "type": "object",
                "properties": {
                    "cmd": {"type": "string"}
                },
                "required": ["cmd"]
            }
        ),
    ]

async def run_cmd(cmd: str, timeout: int = 120) -> str:
    try:
        result = subprocess.run(
            cmd, shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        output = result.stdout + result.stderr
        return output[:8000] if len(output) > 8000 else output
    except subprocess.TimeoutExpired:
        return f"[TIMEOUT] Commande expirée après {timeout}s"
    except Exception as e:
        return f"[ERREUR] {str(e)}"

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "nmap":
        flags = arguments.get("flags", "-sV -sC --open")
        cmd = f"nmap {flags} {arguments['target']}"
        timeout = 300
    elif name == "gobuster":
        wl = arguments.get("wordlist", "/usr/share/wordlists/dirb/common.txt")
        ext = arguments.get("ext", "")
        ext_flag = f"-x {ext}" if ext else ""
        cmd = f"gobuster dir -u {arguments['url']} -w {wl} {ext_flag} -t 50 --no-error"
        timeout = 180
    elif name == "ffuf":
        wl = arguments.get("wordlist", "/usr/share/wordlists/dirb/common.txt")
        filters = arguments.get("filters", "-fc 404")
        cmd = f"ffuf -u {arguments['url']} -w {wl} {filters}"
        timeout = 120
    elif name == "enum4linux":
        flags = arguments.get("flags", "-a")
        cmd = f"enum4linux {flags} {arguments['target']}"
        timeout = 120
    elif name == "nikto":
        port = arguments.get("port", "80")
        cmd = f"nikto -h {arguments['host']} -p {port}"
        timeout = 180
    elif name == "hydra":
        user = arguments.get("username", "admin")
        wl = arguments.get("wordlist", "/usr/share/wordlists/rockyou.txt")
        cmd = f"hydra -l {user} -P {wl} {arguments['target']} {arguments['service']}"
        timeout = 300
    elif name == "john":
        wl = arguments.get("wordlist", "/usr/share/wordlists/rockyou.txt")
        cmd = f"john {arguments['hashfile']} --wordlist={wl}"
        timeout = 300
    elif name == "sqlmap":
        flags = arguments.get("flags", "--batch")
        cmd = f"sqlmap -u {arguments['url']} {flags}"
        timeout = 300
    elif name == "curl":
        flags = arguments.get("flags", "-s -i")
        cmd = f"curl {flags} {arguments['url']}"
        timeout = 30
    elif name == "ssh_exec":
        host = arguments["host"]
        port = arguments["port"]
        user = arguments["user"]
        password = arguments["password"]
        remote_cmd = arguments["cmd"]
        cmd = f'sshpass -p "{password}" ssh -o StrictHostKeyChecking=no {user}@{host} -p {port} "{remote_cmd}"'
        timeout = 60
    elif name == "shell":
        cmd = arguments["cmd"]
        timeout = 60
    else:
        return [TextContent(type="text", text=f"Tool inconnu: {name}")]

    output = await run_cmd(cmd, timeout)
    return [TextContent(type="text", text=f"$ {cmd}\n\n{output}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
