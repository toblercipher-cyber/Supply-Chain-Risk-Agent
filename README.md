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