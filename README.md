# TraceNetX Case File
Trace a fraud complaint through a Relate graph to the dealer nobody reported.

## Use case
One complaint names one first-hop mule account. The relationships behind it are what matter: who paid whom and in what time order, which other victims' accounts feed the same dealer, which IPs are shared, and what investigators already noted about accounts along the way.
Pick an account and the Case File returns its complaints, the time-ordered money trails to the dealer, linked victims and past investigator notes.

## How it uses Relate
- Mode: single file
- Why this mode: the whole case graph is one portable file (`data/tracenetx.rl`). Judges can clone the repo and inspect the money trail with no database server, and an investigator can hand over a case as one file.
- What the graph models:
  - `(:Account {id, role})-[:TRANSFER {amount, at, channel}]->(:Account)`
  - `(:Victim)-[:FILED]->(:Complaint)-[:NAMES]->(:Account)`
  - `(:Account)-[:USED]->(:IP)`
  - `(:Note {text, at})-[:ABOUT]->(:Account)`: investigator memory, recalled in every case whose trails pass through that account
- Trail query: variable-length `TRANSFER*1..6` paths to a `DEALER`, keeping only paths whose timestamps never go backwards.
- Roles are derived from graph structure (`backend/roles.py`), never from account names.

## Setup and run
Prerequisites: Python 3. No database server, no API keys, no LLM.
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python backend/case_file.py ACC_4521      # print a case from the committed store
uvicorn app:app --port 8001               # then open http://localhost:8001/graph/ACC_4521 (visual trail) or /case/ACC_4521
```
Useful routes: `/case/{account}` (page), `/case/{account}/json` (agent-readable JSON), `POST /case/{account}/note` (add a note), `/health`.
To rebuild the store from the CSVs (this drops saved notes): `python backend/case_file.py --build`

## Where the data lives
`data/tracenetx.rl`, built from `backend/transactions.csv` and `backend/complaints.csv`. All data is synthetic.

## Prior work and what's new
TraceNetX (https://github.com/learnfast12/Tracenetx) is my earlier project. The idea, the roles logic (`backend/roles.py`) and the demo CSVs come from it, and it predates the contest.
Built during the contest period: the Relate Case File (`backend/case_file.py`, `data/tracenetx.rl`), the time-ordered dealer-trail queries, the persistent investigator notes, and this app and setup. First commit of the Case File: Dec 7, 2026, `bd9ab1a` in the original repo, then moved here.
This repo is a clean copy, so its history starts on Dec 7. Besides the contest work at the repo root, it includes a labelled reference copy of the earlier project (see below).

## Prior work included for context
`prior-work-tracenetx/` contains my earlier project TraceNetX (ML pipeline, Neo4j graph views, React UI), copied here for context. **It was built before the contest and is not part of the judged work.** It needs Neo4j and a heavier install, and it is not needed to run the Case File. The contest entry is everything at the repo root: `backend/case_file.py`, `graph_view.py`, `app.py` and `data/tracenetx.rl`.
Live demo of the earlier project: https://tracenetx-ten.vercel.app
The demo video also shows the Case File linked into the earlier TraceNetX map. That integrated app needs Neo4j and is not needed to run this repo.

## Tools
Relate (relate-db 1.5.0), FastAPI, pandas. AI tools used: Claude (Anthropic) for planning, code review and debugging, and it wrote `app.py`, `graph_view.py` and the README text. `backend/case_file.py` and `backend/roles.py` were written by me.
