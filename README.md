# SahayakAI: Policy Document Generative Search System

[**Try the SahayakAI 2.0 live demo**](https://sahayak-ai.ankit-sharma-5649.chatgpt.site/) · [Open two sample policies](https://sahayak-ai.ankit-sharma-5649.chatgpt.site/?view=documents&sample=1)

The public demo runs in your browser. Ask a question, open the cited PDF page or compare two policies. PDFs and chats stay in this browser and are removed when you clear site data. The demo uses extractive search with optional MiniLM reranking.

## Original research project

SahayakAI is a specialized Retrieval-Augmented Generation (RAG) system designed to accurately answer complex questions based **only** on a confidential policy document (Group Life Insurance Policy in this demonstration).

This project was developed by systematically experimenting across the three core layers of the RAG pipeline Embedding, Search and Generation, to optimize for accuracy, context fidelity and retrieval efficiency.

## ✨ Features

  * **Robust RAG Architecture:** Clear separation of concerns across three layers for modular development.
  * **Optimized Chunking:** Uses **Sentence-Based/Contextual Splitting** for high-quality, semantically coherent document chunks.
  * **Mandatory Search Components:** Implements a **Query Caching** mechanism and a mandatory **Cross-Encoder Re-ranking Block** for superior retrieval relevance.
  * **Exhaustive Prompting:** Utilizes a highly constrained prompt template (with a Few-Shot strategy) to minimize LLM hallucination and ensure strict reliance on the provided policy context.
  * **Cost-Effective:** Uses local SentenceTransformer models for embedding and re-ranking.

## ⚙️ Architecture and Strategies

SahayakAI is built on three layers, with the best strategies from each experiment compiled into the final system:

| Layer | Component | Final Strategy Chosen | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Embedding** | **Chunking** | Sentence-Based/Contextual Splitting | Ensures complete policy sentences/ideas are kept intact. |
| | **Model** | SentenceTransformers (`all-MiniLM-L6-v2`) | Provides fast, cost-effective, high-quality local embeddings. |
| **2. Search** | **Vector DB** | ChromaDB (Persistent) | Stores and manages the vector embeddings. |
| | **Re-ranker** | Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) | Refines the Top 10 search results to the final Top 3 most relevant chunks. |
| **3. Generation** | **Model** | OpenAI (`gpt-3.5-turbo`) | Synthesizes the final answer. |
| | **Prompting** | Exhaustive Template + Few-Shot | Maximizes accuracy and ensures strict adherence to the policy context. |

## 📂 Project Structure

| File/Folder | Description |
| :--- | :--- |
| `SahayakAI.ipynb` | **THE FINAL SUBMISSION.** The compiled notebook showcasing the single, best-performing system architecture. |
| `1_Embedding Layer.ipynb` | Experiments and choice of chunking and embedding models. |
| `2_Search Layer.ipynb` | Experiments, Caching implementation, and Re-ranking block optimization. |
| `3_Generation Layer.ipynb` | Prompt design, few-shot strategy, and LLM output variations. |
| `Data.pdf` | The source policy document used for the project. |
| `chroma_db_store/` | Persistent storage directory for the ChromaDB vector store. |
| `processed_chunks.json` | Saved chunks from the best strategy in Layer 1. |
| `search_context_for_generation.json` | Saved Top 3 context chunks for Layer 3 synthesis. |

## 📝 Compliance and Validation

This project adheres to all mandatory requirements:

| Requirement | Implementation Check |
| :--- | :--- |
| **3 Test Queries** | 3 self-designed queries included and tested across all layers. |
| **Re-ranking Block** | Successfully implemented using `cross-encoder/ms-marco-MiniLM-L-6-v2`. |
| **Caching Mechanism** | Implemented using an in-memory dictionary checked before every vector search. |
| **Exhaustive Prompt** | Designed and used a highly constrained template (including a check for insufficient context). |
| **Variations** | Experiments conducted on chunking, embedding models, prompt design (Few-Shot), and model choices. |

-----

*Developed by Nitya Singh.*