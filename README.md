# 🛡️ CTF MCP Agent — Kali Linux

Agent de pentest automatisé intégrant le protocole **MCP (Model Context Protocol)** avec des outils de sécurité réels sur Kali Linux.

## 🧠 Comment ça marche ?

Le protocole MCP permet à un LLM de contrôler des outils système de manière standardisée.
```
LLM (Llama 3.3 70B)
        ↓ MCP
  ctf_server.py
        ↓
nmap | gobuster | hydra | sqlmap | ssh_exec | ...
```

## ⚙️ Outils disponibles

| Outil | Usage |
|-------|-------|
| nmap | Scan de ports et services |
| gobuster | Fuzzing de répertoires web |
| ffuf | Fuzzing HTTP rapide |
| enum4linux | Énumération SMB/Windows |
| nikto | Scanner de vulnérabilités web |
| hydra | Bruteforce SSH, FTP, HTTP |
| john | Crack de hash passwords |
| sqlmap | Exploitation SQLi automatique |
| curl | Requêtes HTTP manuelles |
| ssh_exec | Connexion SSH distante |
| shell | Commandes bash libres |

## 🔧 Installation
```bash
# Cloner le repo
git clone https://github.com/najlaalarche/ctf-mcp-agent.git
cd ctf-mcp-agent

# Créer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install mcp anthropic httpx

# Configurer la clé API Groq (gratuite)
export GROQ_API_KEY="gsk_..."
```

## 🚀 Lancement
```bash
python3 ctf_client.py
```

## 💬 Exemple d'utilisation
```
[CTF]> Scanne 10.10.10.5 et dis moi ce que tu trouves
[TOOL] nmap({"target": "10.10.10.5", "flags": "-sV -sC --open"})
[Agent] J'ai trouvé 2 services ouverts : SSH (22) et HTTP (80)...
```

## 🛠️ Stack technique

- **Python 3.13** + asyncio
- **MCP SDK v1.26.0** (Anthropic)
- **Llama 3.3 70B** via Groq API (gratuit)
- **Kali Linux**

## ⚠️ Avertissement

Cet outil est destiné uniquement à des fins éducatives et à des environnements CTF autorisés. Ne jamais utiliser sur des systèmes sans autorisation explicite.

## 👤 Auteur

**Najlaa Larche** — [LinkedIn](https://www.linkedin.com/in/larche-najlaa-24204a32a) | [GitHub](https://github.com/najlaalarche)
