<img width="1041" height="573" alt="End" src="https://github.com/user-attachments/assets/3a98c456-051a-4fcf-8858-0def97bf6ef4" />

<img width="1042" height="569" alt="Report_AFter_Human_Lopp" src="https://github.com/user-attachments/assets/0050f204-18ac-46bc-b741-9d35596484cc" />

<img width="1047" height="525" alt="Human_approval" src="https://github.com/user-attachments/assets/1056b780-1c14-40fe-abb6-ca9c844d4171" />

<img width="1043" height="286" alt="USER-QUERy" src="https://github.com/user-attachments/assets/44b8fb8a-8e3d-4f5e-8e6f-8f833726c2aa" />

<img width="987" height="578" alt="CLI-BASE-UI" src="https://github.com/user-attachments/assets/8a93ada6-2b7d-4ba2-930e-9396744c5e77" />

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
