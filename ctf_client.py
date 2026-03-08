import asyncio
import json
import os
import httpx
import subprocess

MODEL = "llama-3.3-70b-versatile"
API_KEY = os.environ.get("GROQ_API_KEY")

SYSTEM_PROMPT = """Tu es un expert CTF sur Kali Linux.
Tu peux exécuter des commandes en les écrivant dans ce format exact :
EXECUTE: <commande>

Exemple :
EXECUTE: nmap -sV 10.10.10.5
EXECUTE: gobuster dir -u http://10.10.10.5 -w /usr/share/wordlists/dirb/common.txt

Règles :
1. N'exécute AUCUNE commande sans que l'utilisateur te donne une cible explicite
2. Attends toujours qu'on te donne une IP ou une URL avant d'agir
3. Explique ce que tu vas faire avant chaque commande
4. Analyse les résultats et propose les prochaines étapes
5. Note les flags et credentials trouvés
6. Réponds en français"""

async def call_groq(messages):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 4096,
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload
        )
        return response.json()

def execute_command(cmd):
    try:
        result = subprocess.run(
            cmd, shell=True,
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout + result.stderr
        return output[:3000] if len(output) > 3000 else output
    except subprocess.TimeoutExpired:
        return "[TIMEOUT] Commande trop longue"
    except Exception as e:
        return f"[ERREUR] {str(e)}"

async def run():
    if not API_KEY:
        print("[ERREUR] GROQ_API_KEY non trouvée !")
        print("Tape: export GROQ_API_KEY='gsk_...'")
        return

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("\n\033[32m╔══════════════════════════════════╗")
    print("║   CTF AGENT — KALI MCP SHELL     ║")
    print("║   Model: Llama 3.3 70B (Groq)    ║")
    print("║   Tape 'exit' pour quitter        ║")
    print("╚══════════════════════════════════╝\033[0m\n")

    while True:
        user_input = input("\033[33m[CTF]> \033[0m").strip()
        if not user_input: continue
        if user_input.lower() in ["exit", "quit"]: break

        messages.append({"role": "user", "content": user_input})

        while True:
            response = await call_groq(messages)

            if "error" in response:
                print(f"\033[31m[ERREUR API]\033[0m {response['error']}\n")
                break

            content = response["choices"][0]["message"]["content"]
            print(f"\033[36m[Agent]\033[0m {content}\n")
            messages.append({"role": "assistant", "content": content})

            lines = content.split("\n")
            executed = False
            for line in lines:
                if line.startswith("EXECUTE:"):
                    cmd = line.replace("EXECUTE:", "").strip()
                    print(f"\033[35m[TOOL]\033[0m Exécution: {cmd}")
                    output = execute_command(cmd)
                    print(f"\033[90m{output}\033[0m\n")
                    executed = True
                    messages.append({
                        "role": "user",
                        "content": f"Résultat de '{cmd}':\n{output}\nAnalyse et continue."
                    })

            if not executed:
                break

if __name__ == "__main__":
    asyncio.run(run())
