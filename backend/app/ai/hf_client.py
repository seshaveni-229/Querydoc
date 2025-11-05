"""HuggingFace client with fallback to local models.

Attempts to use the Inference API if credentials are available, otherwise
falls back to local transformers pipeline. This provides a robust solution
that works with both API access and local-only setups.
"""
import os
import json
from typing import Generator, Optional, Union, Dict, Any
import requests
from transformers import pipeline

HF_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")

def get_pipeline(task: str = "text-generation", model: str = "facebook/opt-125m", **kwargs) -> Any:
    """Get a pipeline for local inference."""
    return pipeline(task, model=model, **kwargs)
def get_pipeline(task: str = "text-generation", model: str = "gpt2", **kwargs) -> Any:
    """Get a pipeline for local inference with good defaults."""
    return pipeline(
        task,
        model=model,
        max_length=150,
        num_return_sequences=1,
        pad_token_id=50256,  # EOS token for GPT-2
        do_sample=True,
        temperature=0.7,
        top_p=0.9,
        **kwargs
    )

def _hf_request(model: str, payload: dict, stream: bool = False, timeout: int = 60):
    """Try API request first, fall back to local pipeline if needed."""
    if not HF_TOKEN:
        return None  # Trigger fallback to local pipeline
        
    url = f"https://api-inference.huggingface.co/models/{model}"
    headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
    try:
        resp = requests.post(url, headers=headers, json=payload, stream=stream, timeout=timeout)
        resp.raise_for_status()
        return resp
    except Exception as e:
        print(f"API request failed: {str(e)}")
        return None  # Trigger fallback to local pipeline


def hf_generate(prompt: str, model: str = "gpt2", max_new_tokens: int = 150) -> str:
    """Generate text using HF API or local pipeline.
    
    Since we don't have Pro subscription for the Inference API, this will use
    local models by default. We use GPT-2 as it's stable and works well for
    basic text generation tasks.
    """
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": max_new_tokens}}
    
    # Try API first
    resp = _hf_request(model, payload, stream=False)
    if resp is not None:
        try:
            data = resp.json()
        except Exception as e:
            print(f"API response parsing failed: {str(e)}")
            resp = None
    
    # Fall back to local pipeline if API fails
    if resp is None:
        try:
            pipe = get_pipeline("text-generation", model=model)
            result = pipe(prompt, max_new_tokens=max_new_tokens)
            if isinstance(result, list) and result:
                return result[0].get("generated_text", "").strip()
            return str(result).strip()
        except Exception as e:
            print(f"Local pipeline failed: {str(e)}")
            # If all else fails, try one final local fallback
            try:
                pipe = get_pipeline("text-generation", model="facebook/opt-125m")
                result = pipe(prompt, max_new_tokens=max_new_tokens)
                if isinstance(result, list) and result:
                    return result[0].get("generated_text", "").strip()
                return str(result).strip()
            except Exception as e2:
                raise RuntimeError(f"Both API and local inference failed: {str(e2)}")

        if isinstance(e, HTTPError) and e.response is not None and e.response.status_code == 404:
            fallback_models = [
                "google/flan-t5-base",
                "google/flan-t5-large",
                "facebook/bart-large-cnn",
                "distilgpt2",
                "gpt2"
            ]
            tried = []
            for m in fallback_models:
                if m == model:
                    continue
                tried.append(m)
                try:
                    resp = _hf_request(m, payload, stream=False)
                    resp.raise_for_status()
                    data = resp.json()
                    model = m
                    break
                except Exception:
                    data = None
                    continue
            if not data:
                raise RuntimeError(f"Model '{model}' not found and fallbacks {tried} failed")
        else:
            # re-raise other errors
            raise
    # Normalize common shapes
    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"HF error: {data['error']}")
    if isinstance(data, dict) and "generated_text" in data:
        return data["generated_text"]
    if isinstance(data, list) and data and isinstance(data[0], dict):
        return data[0].get("generated_text") or data[0].get("text") or str(data[0])
    return str(data)


def hf_generate_stream(prompt: str, model: str = "google/flan-t5-large", max_new_tokens: int = 150) -> Generator[str, None, None]:
    """Stream response lines from HF. Yields decoded chunks (may be JSON lines).

    Note: streaming via HF REST returns chunked responses; parser here yields
    each non-empty line. Callers should concatenate or handle partial text.
    """
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": max_new_tokens}}
    try:
        resp = _hf_request(model, payload, stream=True)
        resp.raise_for_status()
    except Exception as e:
        # try fallbacks on 404 as above
        from requests.exceptions import HTTPError
        if isinstance(e, HTTPError) and e.response is not None and e.response.status_code == 404:
            fallback_models = [
                "google/flan-t5-base",
                "google/flan-t5-large",
                "facebook/bart-large-cnn",
                "distilgpt2",
                "gpt2"
            ]
            resp = None
            for m in fallback_models:
                try:
                    resp = _hf_request(m, payload, stream=True)
                    resp.raise_for_status()
                    model = m
                    break
                except Exception:
                    resp = None
                    continue
            if resp is None:
                raise RuntimeError(f"Model '{model}' not found and fallback models failed")
        else:
            raise
    for raw in resp.iter_lines(decode_unicode=True):
        if not raw:
            continue
        # Try to parse a JSON line, otherwise yield raw text
        try:
            obj = json.loads(raw)
            # common key
            if isinstance(obj, dict) and "generated_text" in obj:
                yield obj["generated_text"]
            else:
                yield raw
        except Exception:
            yield raw
