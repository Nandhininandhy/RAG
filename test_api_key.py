"""
Run this on its own to check that your OpenAI API key and internet
connection actually work, separate from the rest of the RAG pipeline.

Usage:
    python test_api_key.py
"""
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

print("=" * 50)
print("OpenAI API key check")
print("=" * 50)

if not api_key:
    print("FAILED: OPENAI_API_KEY is not set.")
    print("-> Create a .env file in this folder (copy .env.example to .env)")
    print("-> Add the line: OPENAI_API_KEY=sk-...your-key...")
    raise SystemExit(1)

print(f"Found a key starting with: {api_key[:7]}... (length {len(api_key)})")

from openai import OpenAI, AuthenticationError, APITimeoutError, APIConnectionError, RateLimitError

client = OpenAI(api_key=api_key, timeout=15.0, max_retries=0)

try:
    print("Sending a tiny test request to api.openai.com ...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Reply with just the word: ok"}],
        max_tokens=5,
    )
    print("SUCCESS:", response.choices[0].message.content)
    print("Your key and connection both work.")

except AuthenticationError:
    print("FAILED: Authentication error -- the key was rejected.")
    print("-> Check for typos, extra spaces, or an expired/revoked key at")
    print("   https://platform.openai.com/api-keys")

except APITimeoutError:
    print("FAILED: Timed out waiting for a response.")
    print("-> This means your machine could not complete the request in time.")
    print("   Likely causes: no internet access right now, a corporate")
    print("   firewall/proxy/VPN blocking api.openai.com, or antivirus")
    print("   software intercepting HTTPS traffic.")
    print("-> Try opening https://platform.openai.com in your browser -- if")
    print("   that also hangs or is blocked, it's a network/firewall issue,")
    print("   not something wrong with this project's code.")

except RateLimitError as e:
    if "insufficient_quota" in str(e):
        print("FAILED: Your key is valid, but your account has no billing credit.")
        print("-> Add a payment method / credit at")
        print("   https://platform.openai.com/settings/organization/billing/overview")
    else:
        print("FAILED: Rate limited -- too many requests too quickly. Wait and retry.")

except APIConnectionError as e:
    print(f"FAILED: Could not connect ({e}).")
    print("-> Check your internet connection, and disable VPN/proxy temporarily to test.")

except Exception as e:
    print(f"FAILED: Unexpected error: {type(e).__name__}: {e}")
