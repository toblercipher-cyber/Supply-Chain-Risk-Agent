# CLAUDE.md

# AI SUPPLY CHAIN RISK OPERATIONS AGENT
# Project-Level Development Rules for Freebuff

---

## 1. PROJECT STATUS

This project is an already-developed AI Supply Chain Risk Operations Agent.

The implementation is NOT starting from scratch.

The following components have already been created:

- FastAPI backend
- LangChain components
- LangGraph workflow
- State management
- Query Optimizer
- Conditional Source Router
- PostgreSQL Retriever
- PostgreSQL Analysis
- Document Classifier
- Document RAG Retriever
- RAG Analysis
- Parallel Live Data workflow
- Weather API integration
- Route API integration
- News API integration
- Evidence Merger
- Evidence Evaluator
- Risk Analysis
- Iterative workflow
- Human-in-the-loop workflow
- Final Report generation
- ElevenLabs Text-to-Speech integration
- LLM integrations

IMPORTANT:

The project is currently entering the TESTING and INTEGRATION phase.

Do NOT treat this project as a new project.

Do NOT rebuild existing components unless there is a proven technical reason.

---

# 2. PRIMARY OBJECTIVE

Your primary responsibility is:

1. Understand the existing project.
2. Understand the existing architecture.
3. Understand the existing workflow.
4. Inspect the existing implementation.
5. Test the existing implementation.
6. Fix genuine bugs.
7. Preserve the intended architecture.
8. Avoid unnecessary refactoring.
9. Avoid unnecessary file creation.
10. Keep all modifications aligned with the existing workflow.

The goal is to make the EXISTING project stable and production-quality.

The goal is NOT to redesign the project.

---

# 3. ARCHITECTURE MUST BE PRESERVED

The existing architecture is intentional.

The workflow is conceptually:

USER
 ↓
FastAPI Backend
 ↓
Input Validation
 ↓
Query Optimizer
 ↓
Conditional Source Router
 ├── PostgreSQL Branch
 │      ↓
 │   PostgreSQL Retriever
 │      ↓
 │   DB Analysis
 │
 └── Document RAG Branch
        ↓
     Document Classifier
        ↓
     Relevant / Irrelevant
        ├── Relevant
        │     ↓
        │   Document Retriever
        │     ↓
        │   RAG Analysis
        │
        └── Irrelevant
              ↓
           Human Review
              ├── Approve
              │    ↓
              │  Continue processing
              │
              └── Reject
                   ↓
                  END

DB Analysis OR RAG Analysis
 ↓
Parallel Live Data Analysis
 ├── Weather API
 ├── Route API
 └── News API
 ↓
Evidence Merger
 ↓
Evidence Evaluator
 ├── ENOUGH
 │     ↓
 │   Risk Analysis
 │
 └── NOT ENOUGH
       ↓
     Query Optimizer
       ↓
     Targeted Retrieval
       ↓
     Iterative Investigation
       ↓
     Evidence Evaluation

Risk Analysis
 ↓
Human Review
 ├── APPROVE
 │     ↓
 │   Final Report
 │     ↓
 │   ElevenLabs
 │     ↓
 │    END
 │
 └── REJECT
       ↓
     Feedback
       ↓
     Investigation Loop

This architecture must NOT be changed casually.

---

# 4. DO NOT MERGE THE TWO RETRIEVAL SYSTEMS

There are two intentionally separate retrieval paths:

## PostgreSQL Retrieval

Used when the user wants to investigate company/internal structured data.

Flow:

Conditional Router
→ PostgreSQL Retriever
→ DB Analysis

## Document RAG

Used when the user provides documents for investigation.

Flow:

Conditional Router
→ Document Classifier
→ Document Retriever
→ RAG Analysis

These two systems must remain logically separate.

DO NOT create a single generic retriever that combines PostgreSQL and Document RAG unless explicitly requested.

DO NOT add unnecessary source-condition checks inside every downstream node.

The Conditional Source Router is responsible for choosing the appropriate source branch.

---

# 5. DOCUMENT CLASSIFIER RULE

The Document Classifier belongs to the Document RAG branch.

It must NOT be moved to the global beginning of the workflow without a strong technical reason.

Its purpose is to determine whether an uploaded document is relevant to the supply-chain investigation.

Conceptually:

Document Input
 ↓
Document Classifier
 ↓
Relevant?
 ├── YES → Document Retrieval → RAG Analysis
 └── NO → Human Review

Do not change this responsibility.

---

# 6. LANGGRAPH WORKFLOW RULES

The project intentionally uses multiple LangGraph workflow patterns.

These include:

- Sequential workflow
- Conditional workflow
- Parallel workflow
- Iterative workflow
- Human-in-the-loop workflow

When modifying the graph:

- Preserve existing nodes.
- Preserve intended edges.
- Preserve conditional routing.
- Preserve loops.
- Preserve human approval/rejection behavior.
- Do not remove workflow patterns merely to simplify code.
- Do not introduce unnecessary workflow branches.

Before modifying graph topology, inspect the complete graph first.

---

# 7. SEQUENTIAL WORKFLOW RULE

Use sequential execution only where the existing architecture requires ordered processing.

Do not convert sequential nodes into parallel nodes simply for performance unless there is a proven dependency-free relationship.

Do not convert parallel nodes into sequential execution without a technical reason.

Always consider State dependencies before changing execution order.

---

# 8. PARALLEL WORKFLOW RULE

The live-data investigation contains independent external sources:

- Weather
- Route
- News

These are intended to operate independently when required by the investigation.

Conceptually:

             Parallel Live Data
                    |
        ┌───────────┼───────────┐
        ↓           ↓           ↓
     Weather      Route        News
       API          API         API
        ↓           ↓           ↓
     Analysis     Analysis     Analysis
        └───────────┼───────────┘
                    ↓
             Evidence Merger

Do not merge these API calls into one sequential chain unless technically necessary.

Do not create duplicate analysis nodes.

---

# 9. EXTERNAL API USAGE

The project currently uses external APIs for:

- Weather information
- Route information
- Current news
- ElevenLabs text-to-speech

External API calls must be handled carefully.

Do NOT call an external API unnecessarily.

Before adding a new API call, determine:

1. Is the API actually required?
2. Is its data relevant to the current investigation?
3. Is the data already available?
4. Will the call unnecessarily consume quota?
5. Does the existing architecture already have an appropriate API node?

Do not introduce Tavily or another web-search API unless explicitly requested or technically justified.

---

# 10. API KEYS AND SECRETS — CRITICAL

NEVER expose, print, display, copy, log, commit, or modify API keys.

This includes:

- GROQ_API_KEY
- GEMINI_API_KEY
- MISTRAL_API_KEY
- OPENWEATHER_API_KEY
- GRAPHHOPPER_API_KEY
- NEWS_API_KEY
- ELEVENLABS_API_KEY
- ELEVENLABS_VOICE_ID
- database credentials
- passwords
- tokens
- secrets
- access credentials

Treat all environment variables containing credentials as sensitive.

DO NOT:

- print API keys
- include API keys in error messages
- add API keys to source code
- move API keys from `.env`
- replace existing keys
- regenerate keys
- expose keys in test output
- commit `.env`
- create example files containing real keys

If environment variables are required for testing, verify only whether they EXIST.

Example:

GOOD:

"OPENWEATHER_API_KEY is configured."

BAD:

"OPENWEATHER_API_KEY=AIza...."

Never reveal the actual value.

---

# 11. .ENV PROTECTION

Do not modify `.env` unless explicitly instructed.

Do not delete `.env`.

Do not rename `.env`.

Do not replace existing credentials.

Do not rewrite API keys.

Do not move secrets into Python files.

The `.env` file must remain private.

Ensure `.env` is ignored by Git.

---

# 12. STATE MANAGEMENT

The existing State implementation is part of the architecture.

Before modifying State:

1. Inspect all existing State fields.
2. Search where each field is read.
3. Search where each field is written.
4. Determine whether the field is actually missing.
5. Only then propose a change.

Do NOT create duplicate State fields.

Do NOT rename State fields casually.

If a State field must be renamed:

- identify all usages
- update all dependent nodes
- verify graph compatibility
- clearly explain the change

---

# 13. FUNCTION AND NODE MODIFICATION RULE

When modifying an existing function or node:

DO NOT silently change its entire logic.

Preserve:

- function purpose
- input contract
- output contract
- State interaction
- workflow responsibility
- existing architecture

Only modify the smallest required section.

Prefer:

SMALL FIX

over:

COMPLETE REWRITE

---

# 14. REQUIRED COMMENTS FOR CODE CHANGES

Whenever you modify an existing function, add a clear comment near the changed section.

Example:

```python
# CHANGED BY CLAUDE:
# Added JSON parsing validation because the LLM response
# could previously cause an unhandled parsing error.

project WORKFLOW :-

                         ┌──────────────┐
                         │     USER     │
                         └──────┬───────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ FastAPI Backend │
                       └────────┬────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Input Validation│
                       └────────┬────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Query Optimizer │
                       └────────┬────────┘
                                │
                                ▼
                  ╔══════════════════════════╗
                  ║    CONDITIONAL ROUTER   ║
                  ║  What source to use?    ║
                  ╚════════════╤═════════════╝
                               │
                    ┌──────────┴──────────┐
                    │                     │
                 COMPANY DB           DOCUMENT
                    │                  RAG
                    ▼                     ▼
          ┌─────────────────┐   ┌────────────────────┐
          │ PostgreSQL      │   │ Document Classifier│
          │ Retriever       │   └──────────┬─────────┘
          └────────┬────────┘              │
                   │                ┌──────┴──────┐
                   │                │             │
                   │             RELEVANT     IRRELEVANT
                   │                │             │
                   │                ▼             ▼
                   │          ┌────────────┐  ┌─────────────┐
                   │          │ Document   │  │Human Review │
                   │          │ RAG        │  │ Proceed?    │
                   │          │ Retriever  │  └──────┬──────┘
                   │          └─────┬──────┘         │
                   │                │           ┌────┴────┐
                   │                │         YES        NO
                   │                │          │          │
                   │                │          ▼          ▼
                   │                │      RAG Analysis  END
                   │                │
                   ▼                ▼
              ┌────────────┐  ┌────────────┐
              │ DB Analysis│  │RAG Analysis│
              └─────┬──────┘  └─────┬──────┘
                    │               │
                    └───────┬───────┘
                            ▼
                 ╔══════════════════════╗
                 ║  PARALLEL LIVE DATA  ║
                 ╚══════════╤═══════════╝
                            │
                  ┌─────────┼─────────┐
                  ▼         ▼         ▼
               Weather    Route      News
                 API       API        API
                  │         │         │
                  ▼         ▼         ▼
               Weather    Route      News
               Analysis  Analysis  Analysis
                  │         │         │
                  └─────────┼─────────┘
                            ▼
                   ┌─────────────────┐
                   │ Evidence Merger │
                   └────────┬────────┘
                            │
                            ▼
                   ┌─────────────────┐
                   │Evidence Evaluator│
                   └────────┬────────┘
                            │
                     ┌──────┴──────┐
                     │             │
                  ENOUGH       NOT ENOUGH
                     │             │
                     ▼             ▼
               Risk Analysis   Query Optimizer
                     │             │
                     │             ▼
                     │       Targeted Retrieval
                     │             │
                     │             └──────↩
                     ▼
                Human Review
                  ┌──┴──┐
                  │     │
               APPROVE REJECT
                  │     │
                  ▼     ▼
            Final Report Feedback
                  │     │
                  │     └──────↩
                  ▼
             ElevenLabs
                  │
                  ▼
                 END