import os
from typing import Optional
import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq

# Initialize Chroma client with persistent storage
chroma_client = chromadb.PersistentClient(path="./chroma_db")


# Initialize embeddings model (downloads automatically from HuggingFace)
embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')


# Initialize Groq client (lazy - initialize when needed)
groq_client = None


def create_or_get_collection(repo_name: str):
    """Create or get a Chroma collection for the repository."""
    # Use repo name as collection name (replace slashes with underscores)
    collection_name = repo_name.replace("/", "_").replace("-", "_")
    
    collection = chroma_client.get_or_create_collection(
        name=collection_name,
        metadata={"repo": repo_name}
    )
    return collection


def index_code_files(repo_name: str, code_files: dict):
    """
    Index code files into Chroma vector database.
    
    Args:
        repo_name: GitHub repo name (owner/repo)
        code_files: Dictionary with file paths and content
                   Example: {"path/file.py": "file content", ...}
    """
    collection = create_or_get_collection(repo_name)
    
    # Clear existing documents for this repo
    try:
        collection.delete(where={"repo": repo_name})
    except:
        pass  # Collection might be empty
    
    document_ids = []
    documents = []
    metadatas = []
    
    # Add each file to the collection
    for file_path, content in code_files.items():
        if not content or len(content.strip()) == 0:
            continue
        
        # Create unique ID for this document
        doc_id = f"{repo_name}_{file_path}".replace("/", "_").replace(".", "_")
        
        document_ids.append(doc_id)
        documents.append(content)
        metadatas.append({
            "file_path": file_path,
            "repo": repo_name,
            "file_type": file_path.split(".")[-1] if "." in file_path else "unknown"
        })
    
    if documents:
        # Chroma will automatically create embeddings using the model
        collection.upsert(
            ids=document_ids,
            documents=documents,
            metadatas=metadatas
        )
        print(f"✅ Indexed {len(documents)} files for {repo_name}")


def semantic_search(repo_name: str, query: str, top_k: int = 3) -> list:
    """
    Search for relevant code snippets based on the query.
    
    Args:
        repo_name: GitHub repo name
        query: User's question or search query
        top_k: Number of top results to return
    
    Returns:
        List of relevant code snippets with metadata
    """
    collection = create_or_get_collection(repo_name)
    
    try:
        # Query the collection - Chroma handles embedding automatically
        results = collection.query(
            query_texts=[query],
            n_results=top_k,
            where={"repo": repo_name}
        )
        
        # Format results
        relevant_snippets = []
        if results['documents'] and len(results['documents']) > 0:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                distance = results['distances'][0][i] if results['distances'] else 0
                
                relevant_snippets.append({
                    "content": doc,
                    "file_path": metadata.get("file_path", "Unknown"),
                    "relevance_score": max(0, 1 - (distance / 2)),  # Convert distance to relevance (0-1)
                })
        
        return relevant_snippets
    except Exception as e:
        print(f"❌ Search error: {e}")
        return []


def generate_answer(repo_name: str, question: str, relevant_code: list) -> str:
    """Generate an answer using Groq API with context from relevant code."""
    global groq_client
    
    # ✅ YE ADD KAR (docstring ke baad)
    if groq_client is None:
      groq_client = Groq()  # Auto-reads GROQ_API_KEY from env
    # Build context from relevant code
    context = ""
    if relevant_code:
        context = "Here is relevant code from the repository:\n\n"
        for i, snippet in enumerate(relevant_code, 1):
            context += f"--- File: {snippet['file_path']} (Relevance: {snippet['relevance_score']:.2%}) ---\n"
            context += snippet['content'][:1000]  # Limit to first 1000 chars per file
            context += "\n\n"
    else:
        context = "No specific code files found related to your question."
    
    # Create the prompt
    system_prompt = f"""You are an expert code analyst for the GitHub repository: {repo_name}
    
Your job is to answer questions about the code in this repository. You have access to relevant code snippets that have been retrieved based on semantic search.

Be concise, technical, and helpful. Explain what the code does and how it relates to the user's question.
If you don't have enough information from the provided code to answer, say so clearly."""

    user_message = f"""Repository: {repo_name}

Question: {question}

{context}

Please answer the question based on the code provided above."""

    try:
        # Call Groq API
        message = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # Fast, free model on Groq
            max_tokens=1024,
             messages=[
        {"role": "system", "content": system_prompt},  # ✅ System as message
        {"role": "user", "content": user_message}
    ]
        )
        
        return message.choices[0].message.content
    except Exception as e:
        return f"❌ Error generating answer: {str(e)}"


def ask_question(repo_name: str, question: str) -> dict:
    """
    Main function that orchestrates the RAG process.
    
    Args:
        repo_name: GitHub repo name
        question: User's question
    
    Returns:
        Dictionary with answer and relevant files
    """
    # Step 1: Find relevant code
    relevant_code = semantic_search(repo_name, question, top_k=3)
    
    # Step 2: Generate answer
    answer = generate_answer(repo_name, question, relevant_code)
    
    # Step 3: Return response
    return {
        "question": question,
        "answer": answer,
        "relevant_files": [snippet["file_path"] for snippet in relevant_code],
        "relevance_scores": [snippet["relevance_score"] for snippet in relevant_code]
    }