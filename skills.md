# 🚀 Hackathon AI Agent Skills Guide: Hindsight & Cascadeflow

Welcome to the **VibewithIndia** agent development workspace! This repository is configured as an agent-native environment for the hackathon. We have pre-packaged and configured specialized AI Agent Skills for **Hindsight** (persistent biomimetic memory) and **Cascadeflow** (intelligent cost & model runtime harness) so that you and your friends can immediately build production-ready, cost-optimized, and self-improving agents.

---

## 🛠️ Included Skills

The following skills are stored in the [skills/](file:///C:/Users/Shiva/VibewithIndia/skills/) directory. They are designed to act as on-demand technical brains, onboarding guides, and workflow engines for your AI coding assistants (e.g., Gemini Antigravity, Claude Code, etc.):

### 1. 🎛️ `cascadeflow`
* **Purpose:** The Agent Runtime Intelligence and Model routing layer.
* **Key Capabilities:**
  * Orchestrates **Drafter & Verifier** model pairs (e.g., trying `gpt-4o-mini` first, checking quality, and escalating to `gpt-4o` or `claude-3-5-sonnet` only when needed).
  * Automatically implements and enforces **token budgets**, **monetary limits** (in USD), **cumulative latency limits**, and **compliance policies** (e.g., GDPR, HIPAA, PCI).
  * Generates an **Audit Trail** and decision traces so you can analyze *why* every single decision was made.
  * Native integrations with **LangChain/LangGraph, OpenAI Agents, CrewAI, PydanticAI, Vercel AI SDK, and n8n**.
* **Primary Command:** Triggered automatically when referencing "cascade", "routing", or "cost control".

### 2. 🧠 `hindsight-architect`
* **Purpose:** Expert Memory Architect for persistent, long-term learning.
* **Key Capabilities:**
  * Analyzes your application to design perfect biomimetic memory banks.
  * Formulates deterministic **tag schemas** for user and data privacy scoping.
  * Sets up **Mental Models** so your agent learns and synthesizes context across sessions rather than just retrieving raw text facts.
* **Primary Command:** Triggered automatically when mentioning "memory design", "retention strategy", or "/hindsight-architect".

### 3. 📖 `hindsight-docs`
* **Purpose:** Contextual documentation browser for Hindsight APIs and SDKs.
* **Key Capabilities:**
  * Instantly answers technical questions regarding memory banks, dispositions (skepticism, literalism, empathy), and directives.
  * Provides accurate templates and code snippets for Python and Node.js SDKs.
* **Primary Command:** Triggered when looking up Hindsight configuration, Python/JS API usage, or "/hindsight-docs".

### 4. 🔄 `hindsight-upgrade`
* **Purpose:** Automatically manages, updates, and reviews version upgrades of the Hindsight skills library.

---

## 👥 How Your Friends Can Use These Skills

To make sure your friends can use the exact same skills and get the same level of intelligence from their coding agents, follow these simple setup instructions:

### Step 1: Clone the Repo
First, have your friends clone this repository:
```bash
git clone https://github.com/saikoushikpallapolu/VibewithIndia.git
cd VibewithIndia
```

### Step 2: Install Skills Globally into their AI Agent
Coding agents look for custom skills in specific global directories. Run the appropriate command based on their operating system and target agent:

#### For Gemini Antigravity (This agent)
* **Windows (PowerShell):**
  ```powershell
  $destination = "$env:USERPROFILE\.gemini\antigravity\skills\"
  New-Item -ItemType Directory -Force -Path $destination
  Copy-Item -Path "skills\*" -Destination $destination -Recurse -Force
  ```
* **macOS / Linux (Bash):**
  ```bash
  mkdir -p ~/.gemini/antigravity/skills
  cp -r skills/* ~/.gemini/antigravity/skills/
  ```

#### For Claude Code
* **Windows (PowerShell):**
  ```powershell
  $destination = "$env:USERPROFILE\.claude\skills\"
  New-Item -ItemType Directory -Force -Path $destination
  Copy-Item -Path "skills\*" -Destination $destination -Recurse -Force
  ```
* **macOS / Linux (Bash):**
  ```bash
  mkdir -p ~/.claude/skills
  cp -r skills/* ~/.claude/skills/
  ```

Once copied, their coding agent will automatically detect and load the `cascadeflow`, `hindsight-architect`, `hindsight-docs`, and `hindsight-upgrade` skills on their next session!

---

## 📤 How to Push Your Code to GitHub

Follow these commands to stage, commit, and push your newly created skills and configuration to the remote repository so your friends can access them:

### 1. Check Git Status
See the newly added `skills/` directory and `skills.md` file:
```bash
git status
```

### 2. Stage All Changes
Add the new skill folders and this documentation file to git tracking:
```bash
git add skills/ skills.md
```

### 3. Commit with a Meaningful Message
Commit the changes locally:
```bash
git commit -m "feat: integrate hindsight and cascadeflow skills for hackathon development"
```

### 4. Push to Remote GitHub Repository
Push the commits to the master/main branch on your remote repository:
```bash
git push origin main
```
*(Note: If your default branch is `master`, use `git push origin master` instead)*

---

## 💡 Hackathon Pro-Tips

1. **Memory Scoping:** Always tag your memories using identity tags (e.g. `userId:{id}`) to prevent memory leaks between users. Let Hindsight handle content classification automatically.
2. **Cost Analysis:** Use cascadeflow's `simulate(...)` before executing production runs to tune your quality gates and project your API credit savings.
3. **Audit Traces:** Always export `session.save("run.jsonl")` at the end of runs. This creates a concrete JSONL file showing exactly how much money and time you saved — a perfect slide asset for your demo pitch!
