"""
Context Check-beta: Chat with a document using an AI model.

Usage:
    python main.py policy.txt
    python main.py https://www.gutenberg.org/cache/epub/1342/pg1342.txt
"""

import os
import argparse

import openai
import requests
from dotenv import load_dotenv
from openai import OpenAI

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
PRICES = {
    "gemini-4-hydrogen": (1.50, 7.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gpt-5-nano": (0.05, 0.40),
    "claude-haiku-5-5": (0.10, 0.50),
}

SYSTEM_PROMPT = """You are a careful assistant that answers questions
about one document.
Use only the document below to answer questions.
If the answer is not in the document, say:
"The document doesn't say."
Keep answers short: 2-4 sentences.

<document>
{document}
</document>
"""


# --------------------------------------------------
# LOAD DOCUMENT
# --------------------------------------------------
def load_text(source):
    """Load text from a web address (http/https) or from a local file."""
    if source.startswith("http://") or source.startswith("https://"):
        response = requests.get(source, timeout=10)
        response.raise_for_status()  # turns 4xx / 5xx status codes into an error
        return response.text
    with open(source, "r", encoding="utf-8") as file:
        return file.read()


# --------------------------------------------------
# CALCULATE API COST
# --------------------------------------------------
def cost_of(model, usage):  # Calculate the real API cost using token usage.
    price_in, price_out = PRICES.get(model, (0.0, 0.0))
    return (
        usage.prompt_tokens * price_in + usage.completion_tokens * price_out
    ) / 1_000_000


# --------------------------------------------------
# Stream the answer to the screen, save it in the history. Return the usage (or None)
# --------------------------------------------------
def ask(client, model, history, question, effort):
    history.append({"role": "user", "content": question})

    stream = client.chat.completions.create(
        model=model,
        messages=history,
        stream=True,
        reasoning_effort=effort,
        stream_options={"include_usage": True},
    )

    answer = ""
    usage = None
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            piece = chunk.choices[0].delta.content
            print(piece, end="", flush=True)
            answer += piece
        if chunk.usage:
            usage = chunk.usage

    history.append({"role": "assistant", "content": answer})

    return usage


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------
def main():
    # Get document source
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Chat with a document using an AI model."
    )
    parser.add_argument("source", help="a .txt file or a web address")
    parser.add_argument(
        "--model",
        default=os.environ.get("LLM_MODEL"),
        help="which model to use (default: LLM_MODEL from .env)",
    )
    parser.add_argument(
        "--effort",
        choices=["low", "medium", "high"],
        default="medium",
        help="reasoning effort level",
    )
    args = parser.parse_args()

    # Load document
    try:
        text = load_text(args.source)
    except FileNotFoundError:
        print(
            f"Could not find {args.source}. Check the name and the folder you are in."
        )
        return
    except UnicodeDecodeError:
        print(f"{args.source} doesn't look like a plain text file.")
        return
    except requests.exceptions.RequestException as error:
        print(f"Could not download {args.source}")
        print(f"Reason: {error}")
        return

    if not text.strip():
        print("The document is empty.")
        return

    # Check environment settings
    load_dotenv()

    for name in ("LLM_API_KEY", "LLM_BASE_URL"):
        if not os.environ.get(name):
            print(f"{name}is missing. Add it to your .env file (see .env.example).")
            return
    if not args.model:
        print("No model chosen. Add LLM_MODEL to .env or use --model.")
        return

    # Initialize client
    client = OpenAI(
        api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"]
    )

    # Start conversation with system prompt
    history = [{"role": "system", "content": SYSTEM_PROMPT.format(document=text)}]
    total = 0.0
    print(
        f"Loaded {len(text):,} characters. Using {args.model} and effor {args.effort}. \nAsk a question, or type 'quit'."
    )

    # Chat loop
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue

        # Ask AI and handle errors
        print("AI: ", end="")
        try:
            usage = ask(client, args.model, history, question, args.effort)
        except openai.AuthenticationError:
            print("Your API key is wrong. Check LLM_API_KEY in .env.")
            break
        except openai.RateLimitError:
            print(
                "Too many requests (or the free quota is used up). Wait a minute and try again."
            )
            history.pop()
            continue
        except openai.APIStatusError as error:
            print(
                f"The provider returned an error ({error.status_code}): {error.message}"
            )
            history.pop()
            continue
        except openai.APIConnectionError:
            print(
                "Could not reach the provider. Check your internet connection and LLM_BASE_URL."
            )
            history.pop()
            continue

        # Display response
        if usage:
            cost = cost_of(args.model, usage)
            total += cost
            print(
                f"\n[{usage.prompt_tokens:,} in · {usage.completion_tokens:,} out · "
                f"${cost:.4f} · total ${total:.4f}]"
            )
        print(f"Session cost: ${total:.4f}")

if __name__ == "__main__":
    main()
