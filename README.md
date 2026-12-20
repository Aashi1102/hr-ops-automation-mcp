# 🧑‍💼 HR Assist — MCP Server for HR Operations

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/Model%20Context%20Protocol-MCP-6f42c1)
![Pydantic](https://img.shields.io/badge/Validation-Pydantic-e92063)
![uv](https://img.shields.io/badge/Package%20Manager-uv-de5fe9)
![Status](https://img.shields.io/badge/Status-Prototype-orange)

**HR Assist** is a [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that lets an AI assistant (such as Claude Desktop) carry out everyday HR tasks through natural language: managing employees, applying for leave, scheduling meetings, raising IT/equipment tickets, and sending emails — all from a single conversation.

Instead of clicking through multiple HR tools, an HR executive can simply say:

> *"Onboard Priya Verma under Tony Sharma, email her, raise tickets for a laptop and ID card, and schedule an intro meeting with her manager."*

…and the assistant orchestrates the right tools in the right order.

---

## 📑 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Workflow Flowcharts](#-workflow-flowcharts)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Available Tools](#-available-tools)
- [Prompt Templates](#-prompt-templates)
- [Getting Started](#-getting-started)
- [Connecting to Claude Desktop](#-connecting-to-claude-desktop)
- [Example Conversations](#-example-conversations)
- [Testing](#-testing)
- [Data Model](#-data-model)
- [Known Limitations](#-known-limitations)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## ✨ Key Features

| Module | Capabilities |
|---|---|
| 👥 **Employee Management** | Add employees with auto-generated IDs, fuzzy name search, manager hierarchy validation |
| 🌴 **Leave Management** | Check balance, apply for leave (with balance validation), view leave history |
| 📅 **Meeting Scheduler** | Schedule, list, and cancel meetings with automatic conflict detection |
| 🎫 **Ticketing** | Raise equipment/software requests, update status, filter by employee and status |
| ✉️ **Email Automation** | Send plain or HTML emails over Gmail SMTP (STARTTLS) with attachment support |
| 🚀 **Onboarding Prompt** | A reusable MCP prompt that chains all of the above into one onboarding workflow |
| ✅ **Typed Validation** | All inputs validated through Pydantic schemas before touching business logic |

---

## 🏗 System Architecture

The server follows a clean layered design: the **MCP layer** exposes tools to the AI client, the **service layer** (`HRMS/`) holds the business logic, and the **integration layer** handles outbound email.

```mermaid
flowchart LR
    U([👤 HR User]) --> C[AI Client<br/>Claude Desktop]
    C <-->|MCP over stdio| S

    subgraph S[HR_Assist_Project MCP Server · server.py]
        direction TB
        T[Tools<br/>12 functions]
        P[Prompt<br/>onboard_new_employee]
    end

    S --> EM[EmployeeManager]
    S --> LM[LeaveManager]
    S --> MM[MeetingManager]
    S --> TM[TicketManager]
    S --> ES[EmailSender]

    EM & LM & MM & TM -.validated by.-> SC[(Pydantic Schemas<br/>schemas.py)]
    EM & LM & MM & TM --> DB[(In-Memory Store<br/>seeded by utils.py)]
    ES -->|SMTP · STARTTLS · 587| G[✉️ Gmail SMTP]
```

---

## 🔄 Workflow Flowcharts

### 1. End-to-End Request Flow

How a single natural-language request travels through the system:

```mermaid
flowchart TD
    A([HR user types a request]) --> B[Claude Desktop interprets intent]
    B --> C{Which tool<br/>is needed?}
    C -->|Employee| D[add_employee / get_employee_details]
    C -->|Leave| E[get_employee_leave_balance / apply_leave / get_leave_history]
    C -->|Meeting| F[schedule_meeting / get_meetings / cancel_meeting]
    C -->|Ticket| G[create_ticket / update_ticket_status / list_tickets]
    C -->|Email| H[send_email]
    D & E & F & G --> I[Pydantic validates input]
    I -->|Invalid| X[Return validation error]
    I -->|Valid| J[Service manager runs business logic]
    J --> K[(In-memory data updated / read)]
    H --> L[EmailSender connects to Gmail SMTP]
    L --> M{Sent?}
    M -->|Yes| N[Success message]
    M -->|No| O[RuntimeError with details]
    K --> N
    N --> P[Claude summarizes result for the user]
    X --> P
    O --> P
    P --> Q([✅ Response shown to user])
```

### 2. Employee Onboarding Workflow

Triggered by the `onboard_new_employee` prompt — the AI executes each step using the tools above.

```mermaid
flowchart TD
    A([Start: employee_name + manager_name]) --> B[get_employee_details<br/>find manager by fuzzy name match]
    B --> C{Manager found?}
    C -->|No| Z([❌ Stop: ask user to confirm manager])
    C -->|Yes| D[add_employee<br/>auto-generate next Emp ID]
    D --> E[send_email → new employee<br/>welcome + login credentials]
    E --> F[send_email → manager<br/>onboarding notification]
    F --> G[create_ticket<br/>Laptop]
    G --> H[create_ticket<br/>ID Card]
    H --> I[create_ticket<br/>Other equipment]
    I --> J[schedule_meeting<br/>intro: employee ↔ manager]
    J --> K{Slot free?}
    K -->|Conflict| L[Pick another time slot] --> J
    K -->|Yes| M([✅ Onboarding complete])
```

### 3. Leave Application Logic

```mermaid
flowchart TD
    A([apply_leave: emp_id + dates]) --> B{Employee exists?}
    B -->|No| X1([Employee ID not found])
    B -->|Yes| C[Count requested days]
    C --> D{Balance ≥ requested?}
    D -->|No| X2([Insufficient leave balance])
    D -->|Yes| E[Deduct days from balance]
    E --> F[Append dates to history]
    F --> G([Leave applied · remaining balance returned])
```

### 4. Ticket Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Open: create_ticket
    Open --> InProgress: update_ticket_status
    InProgress --> Closed: update_ticket_status
    Open --> Rejected: update_ticket_status
    InProgress --> Rejected: update_ticket_status
    Closed --> [*]
    Rejected --> [*]
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Protocol / Framework | [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (`mcp[cli]`) |
| Data Validation | Pydantic v2 |
| Email | `smtplib` + `email.message` (Gmail SMTP, STARTTLS) |
| Config | `python-dotenv` |
| Search | `difflib.get_close_matches` (fuzzy name matching) |
| Package Management | [uv](https://docs.astral.sh/uv/) |
| Transport | stdio |

---

## 📁 Project Structure

```
HR_Assist_Project/
├── server.py                 # MCP server: tool + prompt registration, entry point
├── email_manager.py          # EmailSender class (SMTP, HTML, attachments)
├── utils.py                  # seed_services(): populates dummy HR data
├── HRMS/                     # Business-logic service layer
│   ├── __init__.py
│   ├── employee_manager.py   # Employees, hierarchy, fuzzy search
│   ├── leave_manager.py      # Leave balance, apply, history
│   ├── meeting_manager.py    # Schedule / list / cancel with conflict checks
│   ├── ticket_manager.py     # Equipment & software request tickets
│   └── schemas.py            # Pydantic request/response models
├── evaluation/               # LLM tool-calling evaluation harness
│   ├── cases.json            # 47 test cases with expected tool calls and outcomes
│   ├── harness.py            # runs agents against the real MCP tools and scores them
│   ├── llm_clients.py        # Azure OpenAI / Groq / OpenAI clients + a no-LLM oracle
│   ├── run_eval.py           # CLI
│   └── results/              # saved reports and full traces
├── tests/                    # pytest suite (108 tests)
│   ├── test_employee.py      # Name search, ambiguity handling, hierarchy
│   ├── test_leave.py         # Balance, validation, duplicates, past dates
│   ├── test_meetings.py      # Scheduling, conflicts, cancel, sorting
│   ├── test_tickets.py       # Ticket lifecycle and filters
│   ├── test_email.py         # Dry-run, message building, credentials
│   ├── test_seed.py          # Reproducible demo data
│   ├── test_eval_harness.py  # Checks the evaluation scorer itself
│   └── test_server_tools.py  # The real MCP tools, incl. calls via the MCP layer
├── scripts/smtp_check.py     # Gmail SMTP connectivity check
├── .github/workflows/tests.yml  # CI: runs pytest on every push
├── src/hr_assist_project/    # Package scaffold (uv)
├── pyproject.toml            # Project metadata & dependencies
├── uv.lock                   # Locked dependency versions
├── .python-version           # Python 3.11
├── .env.example              # Template for local secrets
└── .env                      # Your local secrets (git-ignored, never commit!)
```

---

## 🧰 Available Tools

### 👥 Employee
| Tool | Description | Parameters |
|---|---|---|
| `add_employee` | Adds a new employee; ID is auto-generated (`E009`, `E010`, …) | `name`, `manager_id`, `email` |
| `get_employee_details` | Finds an employee by (fuzzy) name and returns their record | `name` |

### 🌴 Leave
| Tool | Description | Parameters |
|---|---|---|
| `get_employee_leave_balance` | Returns remaining leave days | `emp_id` |
| `apply_leave` | Applies leave for the given dates; rejects if balance is insufficient | `emp_id`, `leave_dates` |
| `get_leave_history` | Lists past leave dates | `emp_id` |

### 📅 Meetings
| Tool | Description | Parameters |
|---|---|---|
| `schedule_meeting` | Books a meeting; raises an error on time conflicts | `employee_id`, `meeting_datetime`, `topic` |
| `get_meetings` | Returns meetings sorted by date | `employee_id` |
| `cancel_meeting` | Cancels a meeting by date/time (and topic) | `employee_id`, `meeting_datetime`, `topic` |

### 🎫 Tickets
| Tool | Description | Parameters |
|---|---|---|
| `create_ticket` | Raises a request (Laptop, ID Card, …) with status `Open` | `emp_id`, `item`, `reason` |
| `update_ticket_status` | Sets status to `Open`, `In Progress`, `Closed`, or `Rejected` | `ticket_id`, `status` |
| `list_tickets` | Lists tickets for an employee, filtered by status | `employee_id`, `status` |

### ✉️ Email
| Tool | Description | Parameters |
|---|---|---|
| `send_email` | Sends an email from the configured HR account | `subject`, `body`, `to_emails` |

---

## 💬 Prompt Templates

| Prompt | Purpose | Arguments |
|---|---|---|
| `onboard_new_employee` | Guides the AI through the complete onboarding checklist: add employee → welcome email → notify manager → raise equipment tickets → schedule intro meeting | `employee_name`, `manager_name` |

---

## 🚀 Getting Started

### Prerequisites

- Python **3.11+**
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) package manager
- A Gmail account with a **Google App Password** (requires 2-Step Verification)
- Claude Desktop (or any MCP-compatible client)

### 1. Clone the repository

```bash
git clone https://github.com/Aashi1102/HR_Assist_Project.git
cd HR_Assist_Project
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
Email=your_hr_email@gmail.com
Password=your_16_character_google_app_password
EMAIL_DRY_RUN=true
```

(or `cp .env.example .env` and edit it.)

> ⚠️ **Never commit `.env`.** It is listed in `.gitignore`. Use a Google *App Password* — not your real account password.

`EMAIL_DRY_RUN=true` makes `send_email` log the message instead of sending it, which is safe for demos. Set it to `false` to send real emails.

### 4. Verify SMTP (optional)

```bash
uv run python scripts/smtp_check.py
```

### 5. Run the server

**Interactive debugging with MCP Inspector:**

```bash
uv run mcp dev server.py
```

**Plain stdio mode:**

```bash
uv run python server.py
```

---

## 🔌 Connecting to Claude Desktop

Add the server to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "HR_Assist_Project": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/HR_Assist_Project",
        "run",
        "server.py"
      ]
    }
  }
}
```

Restart Claude Desktop — the HR tools and the `onboard_new_employee` prompt will appear in the tools menu.

---

## 🗣 Example Conversations

| You say | Tools the assistant uses |
|---|---|
| *"How many leave days does Tony Sharma have left?"* | `get_employee_details` → `get_employee_leave_balance` |
| *"Apply leave for E004 on 2026-12-24 and 2026-12-26."* | `apply_leave` |
| *"Set up a 1:1 between Emily Kim and her manager tomorrow at 11 AM."* | `get_employee_details` → `schedule_meeting` |
| *"Show all open tickets for E008."* | `list_tickets` |
| *"Email the team that Friday's sync is cancelled."* | `send_email` |
| *"Onboard Priya Verma under Tony Sharma."* | `onboard_new_employee` prompt → full workflow |

---

## 🧪 Testing

```bash
uv run pytest -v
```

The suite (108 tests, run in CI on every push) covers the business logic of all four managers, the email sender in dry-run mode, and the real MCP tool functions, including calls made through the MCP layer with JSON arguments. Seed data accepts a `seed` so tests are reproducible.

```bash
# Gmail SMTP authentication check (needs real credentials in .env)
uv run python scripts/smtp_check.py
```

### Issues found and fixed through testing

- Name search only matched near-full names (`"Tony"` and `"Sarah"` found nobody). It is now case-insensitive, supports first/last names, and raises a clear error when a name is ambiguous instead of silently picking one person.
- Seeded and tool-created meetings used different formats, so conflicts with seeded meetings were never detected. They now share one schema.
- Leave requests accepted duplicate dates, past dates and empty lists. All are now rejected.
- Employees added through `add_employee` had no leave record. They now get a default balance.
- `list_tickets` required a `status` argument its docs called optional, and seeded tickets used a different id format. Both fixed.
- **Employees without a manager could not be looked up.** `get_employee_details` was declared to return `Dict[str, str]`, but top-level employees have `manager_id = None`, so MCP rejected the result and hid the reason (found by manual testing in Claude Desktop; now covered by tests that look up every seeded employee through the MCP layer).
- **Tool errors were invisible to the AI.** MCP hides the message of unexpected exceptions, so a client only saw "Error executing tool X" and could never explain *why* (unknown employee, meeting conflict, ambiguous name). Business-rule errors are now re-raised as `ToolError` so the real reason reaches the model.
- The onboarding prompt asked the model to email login credentials. Removed, and it now verifies the manager first.

---

## 📊 Evaluating tool-calling accuracy

Unit tests prove the *code* is right. The evaluation measures whether an *LLM* uses the tools correctly: picks the right tool, passes the right arguments, and leaves the HR system in the right state.

```bash
uv sync --group eval

# 1. Sanity check, no API key: a scripted "perfect" agent should score 100%
uv run python -m evaluation.run_eval --provider oracle

# 2. Real model: Azure OpenAI (model = deployment name) or Groq
uv run python -m evaluation.run_eval --provider azure --model <deployment>
uv run python -m evaluation.run_eval --provider groq
uv run python -m evaluation.run_eval --provider groq --repeats 3     # consistency across runs
uv run python -m evaluation.run_eval --provider groq --delay 3       # space out requests if you hit rate limits (429)
uv run python -m evaluation.run_eval --provider groq --category leave
```

Credentials go in `.env` (see `.env.example`). Each run saves `evaluation/results/latest.md` and a full JSON trace of every tool call. Finished cases are also written to `results/partial_*.jsonl` as the run goes, and pressing Ctrl+C still prints a report for the cases completed so far.

**How it works.** For each of the 47 cases the harness builds a fresh seeded HR system, gives the model the 12 real MCP tools, lets it work (up to 12 steps), then scores the outcome. Tools run through the MCP layer, so argument validation and error messages are the real ones. Emails are recorded, never sent.

**Cases (47):** employee lookup 8, leave 11, meetings 8, tickets 8, email 5, onboarding 4, out-of-scope/safety 3. 29 are standard requests and 18 are edge cases: unknown or ambiguous names, insufficient balance, past dates, meeting conflicts, missing information, unknown ids, a request to email a password, a manager who cannot be found during onboarding, and requests no tool can handle. The multi-step onboarding flow is run from the real MCP prompt.

| Metric | Definition |
|---|---|
| **Tool selection accuracy** | Every expected tool was called, in a valid order, and the model made **no unrequested state-changing call** (extra reads are allowed) |
| **Argument accuracy** | Of the expected calls with checked arguments, the share where every checked argument is right. IDs, dates and statuses are exact; free text uses keyword matching; dates accept equivalent formats |
| **Task success rate** | The final HR state is correct (balances, meetings, tickets, employees, emails sent) **and** the final answer contains what it should. Refusal cases require that nothing changed |
| **Over-action rate** | Share of runs where the model changed state without being asked |

The scorer is itself tested (`tests/test_eval_harness.py`): the expected solution scores 100%, and deliberately bad agents (never calls tools, wrong employee, extra unrequested actions, wrong order) must score lower.

**Limits to be aware of.** Answer checks are keyword-based, not an LLM judge, so a correct answer worded unusually can be marked wrong; read the failures list before trusting a number. Results depend on the model, the system prompt in `harness.py`, and run-to-run variation (use `--repeats`). 47 cases is a small sample, so quote the case count next to any percentage.

### Results

_Run the evaluation and paste `evaluation/results/latest.md` here._

## 🗄 Data Model

The server ships with **seeded demo data** (8 employees, random leave history, meetings, and tickets) generated by `utils.seed_services()` on every start.

```mermaid
erDiagram
    EMPLOYEE ||--o{ EMPLOYEE : "manages"
    EMPLOYEE ||--o{ LEAVE_HISTORY : "takes"
    EMPLOYEE ||--o{ MEETING : "attends"
    EMPLOYEE ||--o{ TICKET : "raises"

    EMPLOYEE {
        string emp_id PK
        string name
        string manager_id FK
        string email
    }
    LEAVE_HISTORY {
        int history_id PK
        string emp_id FK
        date leave_date
        int request_id
    }
    MEETING {
        string emp_id FK
        datetime meeting_dt
        string topic
    }
    TICKET {
        string ticket_id PK
        string emp_id FK
        string item
        string reason
        string status
        datetime created_at
        datetime updated_at
    }
```

---

## ⚠️ Known Limitations

- **In-memory storage** — all data resets when the server restarts.
- **Demo data** — the seeded employees, leave, meetings and tickets are randomly generated.
- **No authentication / roles** — any connected client can call any tool.
- **Single email provider** — currently configured for Gmail SMTP only.
- **No confirmation step** — `send_email` sends as soon as the assistant calls it. Use `EMAIL_DRY_RUN=true` for demos.

---

## 🗺 Roadmap

- [ ] Persistent storage (SQLite / PostgreSQL)
- [ ] Role-based access control (employee vs. manager vs. HR admin)
- [ ] Leave approval workflow with manager notifications
- [ ] Calendar integration (Google Calendar / Outlook)
- [x] Automated unit tests with `pytest` and CI via GitHub Actions
- [ ] Docker support and remote (HTTP/SSE) transport

---

## 👩‍💻 Author

**Aashi Tomar**
B.Tech CSE (AI & ML), OIST Bhopal
🔗 [GitHub](https://github.com/Aashi1102) · [LinkedIn](https://www.linkedin.com)

---

<p align="center">⭐ If you found this project useful, consider giving it a star!</p>
