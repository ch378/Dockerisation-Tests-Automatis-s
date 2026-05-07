devoir8-rag-docker/
│
├── api/
│   ├── Dockerfile
│   ├── main.py
│   ├── routes.py
│   ├── requirements.txt
│   ├── documents/
│   │   └── sample.txt
│   └── rag/
│       ├── ingest.py
│       ├── retrieval.py
│       └── generation.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── index.html
│   └── src/
│       └── App.jsx
│
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_ingest.py
│   ├── test_retrieval.py
│   ├── test_chat.py
│   └── data/
│       └── test_documents.txt
│
├── docker-compose.yml
├── docker-compose.test.yml
├── run_tests.sh
└── README.md