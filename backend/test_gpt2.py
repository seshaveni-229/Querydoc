"""Test the local model pipeline with better prompting."""
from transformers import pipeline
import torch

def setup_pipeline(model_name="gpt2"):
    """Create a pipeline with good generation parameters."""
    return pipeline(
        "text-generation",
        model=model_name,
        device="cuda" if torch.cuda.is_available() else "cpu",
        max_length=150,
        num_return_sequences=1,
        do_sample=True,
        temperature=0.7,
        top_p=0.9,
        pad_token_id=50256  # EOS token for GPT-2
    )

def clean_response(text, prompt):
    """Clean up the generated text by removing the prompt and extra whitespace."""
    if text.startswith(prompt):
        text = text[len(prompt):].strip()
    return text.strip()

def test_generation():
    # Test prompts designed for GPT-2
    prompts = [
        "Q: What is the capital of France?\nA:",
        "Summarize this sentence: The quick brown fox jumps over the lazy dog.\nSummary:",
        "Translate this English text to French:\nEnglish: Hello, how are you?\nFrench:"
    ]
    
    print("\nTesting with GPT-2...")
    pipe = setup_pipeline("gpt2")
    
    for prompt in prompts:
        print(f"\nPrompt: {prompt}")
        result = pipe(prompt, max_length=len(prompt.split()) + 50)[0]
        response = clean_response(result["generated_text"], prompt)
        print(f"Response: {response}")
        print("-" * 40)

if __name__ == "__main__":
    print("Testing local model generation...")
    test_generation()