"""Test the HuggingFace client with local fallback."""
import os
from app.ai.hf_client import hf_generate
from dotenv import load_dotenv

load_dotenv()

def test_generation():
    prompts = [
        "Question: What is the capital of France? Answer:",
        "Summarize: The quick brown fox jumps over the lazy dog.",
        "Translate to French: Hello, how are you?"
    ]
    
    # Using GPT-2 models since they work well locally
    models = [
        "gpt2",             # Base GPT-2
        "distilgpt2",      # Smaller, faster version
    ]
    
    for model in models:
        print(f"\nTesting model: {model}")
        for prompt in prompts:
            try:
                response = hf_generate(prompt, model=model, max_new_tokens=50)
                print(f"\nPrompt: {prompt}")
                print(f"Response: {response}")
            except Exception as e:
                print(f"Error with {model}: {str(e)}")
        print("-" * 40)

if __name__ == "__main__":
    print("Testing HF client with local fallback...")
    test_generation()