# Local-RAG

A local RAG (Retrieval-Augmented Generation) system for processing PDF documents, creating embeddings, storing in vector database, and generating responses using a multi-agent architecture.

## Features

- **Document Processing**: PDF parsing and processing using LlamaParse
- **Vector Database**: Milvus integration for storing and retrieving embeddings
- **Multi-Agent Architecture**: Specialized agents for different tasks (question answering, procedure extraction, highlights, etc.)
- **Retrieval System**: Multiple retrieval strategies including LangChain and LlamaIndex retrievers
- **UI Interface**: Gradio-based user interface

## Project Structure

```
Local_RAG/
├── src/
│   ├── agents/          # Multi-agent system
│   ├── config/          # Configuration management
│   ├── document_processing/  # PDF processing and parsing
│   ├── embedding/       # Embedding generation
│   ├── ingestion/       # Data ingestion pipeline
│   ├── retrieval/       # Retrieval strategies
│   ├── vector_store/    # Milvus integration
│   ├── ui/              # Gradio interface
│   └── utils/           # Utility functions
├── architecture/        # Architecture documentation
├── data/                # Data directories
└── README.md
```

## Requirements

- Python 3.10+
- Poetry (for dependency management)
- Milvus (vector database)
- API Keys:
  - LlamaParse API key
  - Google Gemini API key

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Net-AI-Git/Local-RAG.git
cd Local-RAG
```

2. Install dependencies using Poetry:
```bash
poetry install
```

3. Create a `.env` file in the root directory:
```bash
# API Keys
LLAMAPARSE_API_KEY=your-llamaparse-api-key
GEMINI_API_KEY=your-gemini-api-key

# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Optional Paths
VDB_PATH=data/vdb/vectors.milvus
OUTPUT_DIR=data/outputs
PROCESSED_DIR=data/processed
DOCUMENTS_DIR=data/documents
```

4. Start Milvus (if running locally):
```bash
# Follow Milvus installation instructions
```

## Usage

Run the main application:
```bash
poetry run python -m src.main
```

This will start the Gradio UI interface.

## Documentation

Detailed architecture documentation is available in the `architecture/` directory:
- `ארכיטקטורה.md` - Main architecture overview
- `ארכיטקטורה_POC.md` - POC architecture
- `ארכיטקטורה_SPLITTER.md` - Document splitting architecture
- `ארכיטקטורה_RETRIEVERS.md` - Retrieval system architecture
- `ארכיטקטורה_AGENTS.md` - Multi-agent system architecture

## License

[Add your license here]

## Contributing

[Add contributing guidelines here]

