"""
Context Check-beta: Chat with a document using an AI model.

Usage:
    python main.py policy.txt
    python main.py https://www.gutenberg.org/cache/epub/1342/pg1342.txt
"""

import os
import sys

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
def cost_of(model, usage): #Calculate the real API cost using token usage.
    price_in, price_out = PRICES.get(model, (0.0, 0.0))
    return (
        usage.prompt_tokens * price_in
        + usage.completion_tokens * price_out
    ) / 1_000_000


# --------------------------------------------------
# ASK THE AI
#   Send the whole conversation to the AI.
#   Return (answer, usage).
# --------------------------------------------------
def ask(client, model, history, question):
    history.append({
        "role": "user",
        "content": question
    })
    
    response = client.chat.completions.create(
        model=model,
        messages=history,
    )

    answer = response.choices[0].message.content

    history.append({
        "role": "assistant",
        "content": answer
    })

    return answer, response.usage


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------
def main():
    # Get document source
    if len(sys.argv) > 1:
        source = sys.argv[1]
    else:
        source = input("File or web address: ").strip()

    # Load document
    try:
        text = load_text(source)
    except FileNotFoundError:
        print(f"Could not find {source}. Check the file name.")
        return
    except UnicodeDecodeError:
        print("The file doesn't appear to be a plain text file.")
        return
    except requests.exceptions.RequestException as error:
        print(f"Could not load the document: {error}")
        return

    if not text.strip():
        print("The document is empty.")
        return

    print(f"\nLoaded {len(text):,} characters.")

    # Check environment settings
    load_dotenv()

    for name in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"):
        if not os.environ.get(name):
            print(f"{name} is missing. Add it to your .env file.")
            return

    # Initialize client
    client = OpenAI(
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ["LLM_BASE_URL"]
    )
    model = os.environ["LLM_MODEL"]
    print(f"Using {model}.")

    # Start conversation with system prompt
    history = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT.format(document=text)
        }
    ]

    print("\nAsk a question, or type 'quit' to stop.")

    # Chat loop
    while True:
        question = input("\nYou: ").strip()

        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not question:
            continue

        # Ask AI and handle errors
        try:
            answer, usage = ask(
                client,
                model,
                history,
                question
            )

        except openai.AuthenticationError:
            print("Your API key is wrong. Check LLM_API_KEY in .env.")
            break

        except openai.RateLimitError:
            print(
                "Too many requests (or the free quota is used up). "
                "Wait a minute and try again."
            )
            history.pop()
            continue

        except openai.APIStatusError as error:
            print(
                f"The provider returned an error "
                f"({error.status_code}): {error.message}"
            )
            history.pop()
            continue

        except openai.APIConnectionError:
            print(
                "Could not reach the provider. "
                "Check your internet and LLM_BASE_URL."
            )
            history.pop()
            continue

        # Display response
        print(f"\nAI: {answer}")

        # Display token usage and cost
        print(
            f"[{usage.prompt_tokens:,} in · "
            f"{usage.completion_tokens:,} out · "
            f"${cost_of(model, usage):.4f}]"
        )


if __name__ == "__main__":
    main()
