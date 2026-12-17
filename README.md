<div align="center">

# RecallDesk

### Memory-Powered Customer Support Agent

**Support that remembers. Conversations that matter.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Hindsight](https://img.shields.io/badge/Hindsight-Persistent_Memory-7C3AED?style=for-the-badge)
![Gemini](https://img.shields.io/badge/Gemini-4285F4?style=for-the-badge&logo=google)
![Band AI](https://img.shields.io/badge/Band_AI-Codex-10B981?style=for-the-badge)

**Team She InnovAItes | Hack With Hyderabad 4.0**

[![Live Demo](https://img.shields.io/badge/Launch-Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit)](https://recalldesk-sheinnovaites.streamlit.app)

</div>

---

![RecallDesk Dashboard](screenshots/01_dashboard.png)

---

RecallDesk is a Streamlit prototype for e-commerce support. Select a synthetic customer, ask a question, and compare two Gemini replies side by side. One reply uses that customer’s Hindsight memories. The other skips retrieval. You can inspect the records behind the first reply.

[Try the comparison](#try-the-comparison) · [Run locally](#run-locally) · [Public deployment](#public-read-only-deployment) · [Verification](#verified-checks-and-limitations)

## The problem and approach

A returning customer asks, “Do you remember my previous complaint and preferred notification method?” The question alone gives a support agent neither detail. Asking the customer to repeat both creates extra work. Guessing risks confusing a previous complaint with a new one.

RecallDesk looks up relevant history in a separate memory bank for the selected customer. It asks Gemini to use the supplied evidence, preserve exact details, and say what is missing. The support agent can check the retrieved text against the draft before relying on it.

## Try the comparison

Use a configured instance with populated demo banks, or [set up the app locally](#run-locally).

1. Select **C001** in the sidebar and open **Memory Comparison**.
2. Leave the default question in place and select **Compare Responses**.
3. Expand **View Retrieved Memories**. Check whether the reply preserves the complaint and notification preference. In an earlier read-only check, C001 returned a delayed delivery and an email preference.
4. Select **C002** and repeat. The same check returned a damaged product and an SMS preference for C002. The history available to a fresh installation depends on its configured banks.

| Comparison | Memory ON | Memory OFF |
|---|---|---|
| Hindsight | Queries the selected customer’s bank | Skips retrieval |
| Gemini input | Customer ID, question and retrieved context, if available | Customer ID, question and a notice that history is unavailable |
| What to inspect | Compare the answer with the retrieved records | Check that the answer acknowledges unavailable history |

The comparison runs both modes regardless of the sidebar toggle. Each mode makes its own generation request when its inputs are available. If one fails, the other result stays visible. The toggle controls the single response in **Customer Support**.

## Dashboard features

| Tab | What you can do |
|---|---|
| 💬 **Customer Support** | Ask a question, generate a draft and inspect the retrieved memory count and text. |
| 🧠 **Memory Comparison** | Run the same question with and without history. |
| ➕ **Add Customer Memory** | Review the read-only notice or, when writes are enabled, confirm and save customer information. |
| 📋 **Ticket History** | Inspect CSV complaints, support actions, statuses, preferences and feedback for the selected customer. |
| 📊 **Dataset Analytics** | Explore ticket counts, the resolution distribution and a system overview. |

## System architecture

```mermaid
flowchart TD
    CSV["Synthetic ticket CSV"] --> Data["dataset_utils.py · pandas"]
    Data --> UI["app.py · Streamlit dashboard"]
    UI --> Query["agent.py · customer ID and question"]
    Query -->|Memory ON| Recall["Recall from selected bank"]
    Banks[("Hindsight customer banks")] -->|Relevant records| Recall
    Recall --> Clean["Remove empty and duplicate records"]
    Clean --> Prompt["Build Gemini prompt"]
    Query -->|Memory OFF| Prompt
    Prompt --> Gemini["Gemini"]
    Gemini --> Reply["Support draft or comparison panel"]
    Clean -->|Show evidence| Reply
    CSV -.-> Import["Optional load_dataset.py import"]
    Import --> Guard{"Server permits writes?"}
    UI -->|Confirmed manual save| Guard
    Guard -->|Yes| Retain["Retain and validate receipt"]
    Retain --> Banks
    Guard -->|No| Block["No write"]
```

### How Hindsight memory works

- **Bank selection.** [agent.py](agent.py) trims and lowercases the customer ID, checks that it is alphanumeric and adds the `recalldesk-` prefix. For example, `CUST1001` maps to `recalldesk-cust1001`. The application uses this mapping for both retrieval and storage.
- **Retrieval.** With memory enabled, `recall` receives the bank ID and current question. RecallDesk skips empty records and compares normalized text to remove duplicates, keeping the more detailed version.
- **Retention.** Confirmed entries and optional historical ticket imports go through a server-side write check. A save counts as confirmed only when the synchronous `retain` receipt reports success for one item in the intended bank. New records can take time to become searchable. Asking a support question does not save the conversation.

### How Gemini drafts a response

The prompt asks Gemini to keep dates, order IDs, customer preferences and resolution statuses exactly as supplied. It distinguishes ticket IDs from order IDs and recorded actions from completed resolutions. It asks for clarification when records conflict and calls for explicit acknowledgement of missing details. These are prompt instructions, so review generated text against the evidence.

RecallDesk drafts replies. It cannot issue refunds, arrange replacements, track orders or send notifications.

## Synthetic dataset

The [historical support CSV](data/RecallDesk_Synthetic_Support_Tickets_50.csv) contains **50 tickets for 10 customers**, five tickets each. [dataset_utils.py](dataset_utils.py) adds two demo profiles, **C001** and **C002**, for **12 selectable customers**. Those two profiles have no CSV tickets and can still have Hindsight memories.

| Historical status | Tickets |
|---|---:|
| Resolved | 39 |
| Partially Resolved | 4 |
| Unresolved | 4 |
| Pending | 3 |
| **Total** | **50** |

> [!IMPORTANT]
> **78% is the historical ticket resolution rate.** The CSV marks 39 of 50 tickets as resolved. This figure measures neither Gemini accuracy nor RecallDesk’s ability to resolve customer issues.

## Project structure

```text
RecallDesk/
├── app.py                         Streamlit dashboard
├── agent.py                       Hindsight and Gemini integration
├── dataset_utils.py               CSV profiles, ticket filters and statistics
├── load_dataset.py                Optional historical ticket importer
├── data/
│   └── RecallDesk_Synthetic_Support_Tickets_50.csv
├── test_agent.py                  Live support and customer memory checks
├── test_gemini.py                 Live Gemini connectivity check
├── test_hindsight.py              Live retention and recall check
├── .env.example                   Placeholder configuration
├── .gitignore                     Exclusions for local files and secrets
├── requirements.txt               Pinned direct dependencies
└── README.md
```

## Run locally

Start in the project root with Python and pip available. The verified local environment used **Python 3.13.5**. [requirements.txt](requirements.txt) pins Streamlit, pandas, python-dotenv, hindsight-client and google-genai.

### 1. Create a virtual environment and install dependencies

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

**macOS or Linux**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
```

### 2. Configure the environment

Use [.env.example](.env.example) as the template. Replace the placeholders in your local `.env` or configure the server environment. Keep credentials private. The copy commands above preserve an existing `.env`.

| Variable | Purpose |
|---|---|
| `HINDSIGHT_API_URL` | Base URL of your Hindsight service for recall and retention. |
| `HINDSIGHT_API_KEY` | Server-side credential for that Hindsight service. |
| `GEMINI_API_KEY` | Server-side credential for Gemini generation. |
| `GEMINI_MODEL` | Gemini model identifier available to your account. |
| `HINDSIGHT_BANK_ID` | Bank used only by the standalone Hindsight test. Choose an isolated test bank. |
| `ALLOW_MEMORY_WRITES` | Defaults to `false`. Only `true`, ignoring case and surrounding whitespace, permits saves and imports. |

### 3. Start Streamlit

```bash
python -m streamlit run app.py
```

Open the local address printed by Streamlit. The dashboard reads the bundled CSV directly. A fresh checkout does **not** populate Hindsight. For a comparison with history, connect to an existing synthetic demo environment or prepare an isolated test environment first.

## Public read-only deployment

1. Use `app.py` as the Streamlit entry point. Include `requirements.txt` and the CSV at the path shown above. Use the locally checked Python version where available.
2. Supply the service credentials, Hindsight URL and Gemini model through the host’s server-side environment or secrets settings. Keep `.env` and `.streamlit/secrets.toml` out of version control.
3. Set `ALLOW_MEMORY_WRITES=false`. Leave the importer and standalone scripts out of the startup command.
4. Open **Add Customer Memory**. Confirm the read-only notice is visible and the text area, confirmation checkbox and **Save to Hindsight** button are disabled. Check that all five tabs remain available.

The server checks the flag immediately before calling `retain`. The sidebar memory toggle controls retrieval only. **Read-only visitors can still select customers, view history and consume service quota.** Use synthetic data exclusively in public banks. Separate bank names do not provide user authentication or access control.

## Optional imports and live checks

> [!WARNING]
> **Do not run `load_dataset.py`, `test_agent.py` or `test_hindsight.py` unnecessarily against existing demo banks.** With writes enabled, they can add persistent records. Keep public writes disabled and use an isolated Hindsight environment for write testing. Changing `HINDSIGHT_BANK_ID` alone only redirects `test_hindsight.py`.

| Script | Behavior when run directly |
|---|---|
| [load_dataset.py](load_dataset.py) | Validates and sorts tickets, skips previously recorded ticket IDs and retains historical records in customer banks when writes are enabled. |
| [test_agent.py](test_agent.py) | With writes enabled, stores sample histories for C001 and C002 and generates replies to compare memory behavior. |
| [test_hindsight.py](test_hindsight.py) | With writes enabled, retains a sample in the configured test bank and attempts to recall it. |
| [test_gemini.py](test_gemini.py) | Makes a live generation request even in read-only mode. |

The importer records confirmed ticket IDs in the local, Git-ignored `data/import_progress.json`. That file does not track which remote environment received a ticket. A missing or stale checkpoint can cause repeated writes or skipped tickets. Check the destination and its contents before importing or retrying an uncertain save.

## Development with Band AI Desktop

**She InnovAItes** used Band AI Desktop to coordinate development and review. The RecallDesk development agent traced customer bank selection, reproduced a false save confirmation and a lost comparison result with mocked services, and implemented receipt validation and independent failure handling. Follow-up checks covered read-only controls, the server guard, credential handling and dependency compatibility. The deployed app can run without Band.

## Verified checks and limitations

These results summarize recorded development checks. The standalone scripts above are live checks and do not reproduce the offline mock tests.

| Scope | Observed result |
|---|---|
| Earlier read-only Hindsight inspection | Found all 12 expected banks. Stored document hashes matched all 50 CSV ticket records in the expected banks. Four sampled customers returned relevant history. |
| Earlier Gemini inspection | The configured model was discoverable and advertised generation support. This check did not evaluate generated answers. |
| Local environment | Nine local Python files compiled, including two ignored backup copies. All five dependency pins matched the installed versions and `pip check` found no broken requirements. |
| Offline Streamlit tests | All five tabs and 12 customers loaded. Memory OFF skipped recall. An individual comparison failure preserved the other reply. |
| Offline write controls | Ten missing, disabled or invalid flag cases blocked writes. Disabled widgets and a pending submission after switching writes off were checked. Enabled-mode mocks confirmed receipt handling and checkpoint updates only for confirmed imports. |

Live generation quality, end-to-end writes against a deployed service and public hosting behavior remain unverified. The sample recall checks do not establish an accuracy score or prove isolation for every query.

## Future enhancements

- Turn the dataset’s five before/after scenario pairs into repeatable checks for preference and status recall.
- Add automated offline regression tests for partial failures, write permissions and import retries.
- Add authentication, customer-level access checks and usage limits before considering real customer data.

## Demo materials

| Material | Placeholder |
|---|---|
| Screenshot | Add a side-by-side Memory Comparison screenshot using synthetic data. |
| Live demo | Add the verified read-only deployment link. |
| Walkthrough video | Add the recorded demo link. |


---

## What Makes RecallDesk Different?

- **Persistent Intelligence:** Remembers customer history across interactions.
- **Customer-Specific Memory:** Maintains separate Hindsight memory banks.
- **Explainable Responses:** Displays retrieved memories alongside AI responses.
- **Comparative Demonstration:** Shows the difference between Memory ON and Memory OFF.
- **Controlled Memory Writes:** Protects public demonstration data from unauthorized modification.
- **AI-Assisted Development:** Uses Band AI Desktop and Codex for debugging and verification.

## Application Showcase

### Intelligent Customer Support

Personalized responses grounded in retrieved customer memories.

![Customer Support](screenshots/02_customer_support.png)

### Memory ON vs Memory OFF

The same query demonstrates the difference between memory-enabled and stateless responses.

![Memory Comparison](screenshots/memory_on_vs_off.png)

In this sample comparison, Memory ON retrieved 30 memory records, while Memory OFF retrieved zero.

### Read-Only Public Demo

Public visitors can explore existing memories without modifying them.

![Read Only Mode](screenshots/04_read_only_mode.png)

### Historical Support Tickets

Customer-specific complaints, solutions and resolution statuses.

![Ticket History](screenshots/05_ticket_history.png)

### Dataset Analytics

Visualization of 50 synthetic historical support tickets.

![Dataset Analytics](screenshots/06_dataset_analytics.png)

The 78% historical resolution rate represents dataset statistics, not AI accuracy.

## Band AI Development Showcase

### Agent Configuration

![Agent Setup](screenshots/01_Band_AI_Agent_Setup.png)

### Project Analysis Task

![Analysis Task](screenshots/02_Band_AI_Task.png)

### Project Verification

![Verification Results](screenshots/03_Band_AI_Result.png)

### Code Improvements

![Code Improvements](screenshots/04_Band_AI_Code_Improvements.png)

### Security Improvements

![Security Improvements](screenshots/05_Band_AI_Security.png)

---

## Technology Resources

- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Hindsight Documentation](https://hindsight.vectorize.io/)
- [Vectorize](https://vectorize.io/)
- [Google Gemini](https://ai.google.dev/)
- [Streamlit](https://streamlit.io/)

---

<div align="center">

**RecallDesk | Team She InnovAItes**

Remember the customer. Understand the context. Improve the experience.

</div>


