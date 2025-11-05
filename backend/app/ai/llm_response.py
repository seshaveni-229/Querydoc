"""LLM response generation with smart prompting.

This module helps generate high-quality answers from document chunks by:
1. Using smart prompts that encourage accurate, focused responses
2. Including chunk metadata to help with context
3. Formatting answers consistently
"""

def build_answer_prompt(chunks, question: str) -> str:
    """Build a prompt that encourages accurate answers from the chunks."""
    
    # Prepare context sections based on chunk types
    code_chunks = [c for c in chunks if c.get("metadata", {}).get("is_code", False)]
    text_chunks = [c for c in chunks if not c.get("metadata", {}).get("is_code", False)]
    
    prompt_parts = [
        "You are a helpful assistant that answers questions based ONLY on the provided document context.",
        "If the answer cannot be found in the context, say 'I don't find information about that in the document.'",
        "Be direct and concise. Cite specific parts of the document when possible.",
        "\nContext from the document:\n",
    ]
    
    # Add text chunks first
    if text_chunks:
        prompt_parts.extend([
            "Text content:",
            *[f"[Chunk {c['id']}]: {c['text']}" for c in text_chunks],
        ])
        
    # Then add code chunks if any
    if code_chunks:
        prompt_parts.extend([
            "\nCode content:",
            *[f"[Chunk {c['id']}]: {c['text']}" for c in code_chunks],
        ])
    
    # Add the question
    prompt_parts.extend([
        "\nQuestion:", question,
        "\nAnswer using ONLY the information provided above:",
    ])
    
    return "\n\n".join(prompt_parts)

def format_answer(llm_response: str, chunks) -> str:
    """Format the LLM response and add chunk references."""
    # For now just append chunk IDs
    chunk_ids = [c["id"] for c in chunks]
    if not chunk_ids:
        return llm_response
        
    return f"{llm_response}\n\n---\nSource chunks: {', '.join(chunk_ids)}"