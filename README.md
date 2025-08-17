# Compliance RAG: Building a Multi-Framework Compliance Assistant

This project demonstrates how to build a Retrieval-Augmented Generation (RAG) assistant for compliance professionals. It uses Python, Semantic Kernel, and Qdrant to create a tool that can answer questions about compliance controls across multiple frameworks.

## The Problem: "Swivel-Chair" Compliance

Compliance analysts often have to jump between different regulatory frameworks (like APRA CPS 234, ISO 27001, CDR, and ITGC) to find evidence that satisfies multiple requirements. This "swivel-chair" approach is time-consuming and error-prone.

## The Solution: A Compliance RAG Assistant

This project builds a command-line assistant that can:

* **Ingest compliance data** from a simple YAML file.
* **Embed and index** the data in a Qdrant vector store.
* **Answer questions** by searching for relevant evidence across multiple frameworks and synthesizing an answer using a large language model.

## Project Structure

```
compliance-rag/
├── compliance_rag/
│   ├── __init__.py
│   ├── cli.py          # Command-line interface
│   ├── ingest_yaml.py  # Data ingestion from YAML
│   ├── models.py       # Data models for vector store
│   ├── rag.py          # RAG logic (search + answer generation)
│   └── search.py       # Vector search functions
├── data/
│   └── controls.yaml   # Sample compliance data
├── .gitignore
├── env.yml             # Conda environment definition
└── pyproject.toml      # Python project definition
```

## Setup and Installation

1. **Create and activate the Conda environment:**

    ```bash
    conda env create -f env.yml
    conda activate compliance-rag
    ```

2. **Set up your OpenAI API key:**

    Copy the `.env.sample` file to `.env` and add your OpenAI API key:

    ```bash
    cp .env.sample .env
    # Now edit .env and add your key
    ```

## Usage

The primary interface is a command-line tool.

### 1. Ingest Data

First, ingest the sample compliance data from `data/controls.yaml`:

```bash
python -m compliance_rag.cli ingest data/controls.yaml
```

### 2. Ask Questions

Now you can ask the assistant questions. You can also filter by one or more frameworks.

**Example 1: Broad question about access control**

```bash
python -m compliance_rag.cli ask "Show evidence that satisfies APRA CPS 234 and ISO access control" \
  --framework APRA:CPS234:Controls/Testing/Incident --framework ISO27001:A.5.15
```

**Example 2: Specific question about logging**

```bash
python -m compliance_rag.cli ask "How do our sign-in logs meet both ISO 27001 logging and CDR minimum controls?" \
  --framework ISO27001:A.8.15 --framework CDR:Schedule2:Req1
```

## The Journey: Challenges and Solutions

Building this project involved a few interesting challenges:

### 1. Semantic Kernel API Changes

The `semantic-kernel` library is evolving. During development, we encountered an `ImportError` because the vector store symbols had been moved.

* **Error:** `ImportError: cannot import name 'vectorstoremodel' from 'semantic_kernel.data'`
* **Solution:** We updated the code in `models.py` and `search.py` to use the new API, which involved changing import paths and class names (e.g., `vectorstoremodel` to `vector_store_model` and `VectorStoreRecordKeyField` to `VectorStoreRecordKey`).

### 2. Qdrant Point ID Format

Qdrant requires that point IDs are either an unsigned integer or a UUID. Our initial `control_id` values (like `AC-001`) were strings, which caused a `Bad Request` error.

* **Error:** `Unexpected Response: 400 (Bad Request)` with the message `value AC-001 is not a valid point ID`.
* **Solution:** We kept the `control_id` as a string for filtering but used a separate `id` field with a `uuid4` default as the primary key for Qdrant.

### 3. Python Module Imports

When running the CLI, we initially encountered a `ModuleNotFoundError` because the `compliance_rag` directory was not being treated as a package.

* **Error:** `ModuleNotFoundError: No module named 'rag'`
* **Solution:** We renamed the directory to `compliance_rag` (using an underscore) and added an empty `__init__.py` file to make it a proper Python package. This allowed the CLI to import the other modules correctly.

This project is a great starting point for anyone looking to build their own RAG-based assistants for specialized domains.
