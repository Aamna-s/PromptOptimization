"""
Quick test script to verify the playground endpoint
"""
import requests
import json

# Test the playground endpoint
url = "http://localhost:5000/api/evaluation/play"
payload = {
    "prompt_id": "demo_prompt",
    "version": 10,
    "inputs": {
        "input": "I love the new design of the app, but it keeps crashing every time I try to upload a photo."
    }
}

print("Testing playground endpoint...")
print(f"URL: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print("\n" + "="*50 + "\n")

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"\nResponse Body:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
