import json
import re

def extract_json(text: str) -> dict:
    """
    Extracts and parses JSON from a string, handling markdown code blocks and common formatting issues.
    """
import json
import re
import time
import random
from functools import wraps
from google.api_core.exceptions import ResourceExhausted, ServiceUnavailable, InternalServerError

def extract_json(text: str) -> dict:
    """
    Extracts JSON from a string that might contain markdown code blocks.
    """
    try:
        # Try direct parsing first
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Look for markdown code blocks
    match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.DOTALL)
    if match:
        json_str = match.group(1)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
            
    # Try to find the first { and last }
    start = text.find('{')
    end = text.rfind('}')
    
    if start != -1 and end != -1:
        json_str = text[start:end+1]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
            
    raise ValueError(f"Could not extract valid JSON from response: {text[:100]}...")

def retry_with_backoff(retries=3, backoff_in_seconds=1):
    """
    Decorator to retry a function with exponential backoff.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            x = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except (ResourceExhausted, ServiceUnavailable, InternalServerError) as e:
                    if x == retries:
                        raise e
                    sleep = (backoff_in_seconds * 2 ** x +
                             random.uniform(0, 1))
                    time.sleep(sleep)
                    x += 1
                    print(f"Retrying {func.__name__} due to {e} (Attempt {x}/{retries})")
                except Exception as e:
                    raise e
        return wrapper
    return decorator
