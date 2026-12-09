# Context Check

**Measure a document, then ask an AI model to summarize it or answer questions about it.**

Context Check is a Python command-line application that loads a document from your computer or a URL, sends it to an AI model, and lets you interact with its contents through a terminal conversation.

It works with any provider that supports the OpenAI-compatible API format, including **Groq, OpenAI, Google Gemini, Anthropic Claude, OpenRouter, and Ollama**.

## Features

- **Document loading:** Read `.txt` files from your computer or download documents from URLs.
- **Document measurement:** Count characters and estimate document size in tokens.
- **AI conversations:** Ask questions about your document and receive context-based answers.
- **Streaming responses:** Display AI responses as they are generated.
- **Multiple providers:** Connect to different AI providers using their OpenAI-compatible API endpoints.
- **Model selection:** Choose a model through `.env` or the `--model` command-line argument.
- **Usage tracking:** Display input tokens and output tokens after each request.
- **Cost estimation:** Calculate estimated API costs based on token usage and model pricing.
- **Conversation history:** Maintain conversation context throughout the session.

## Requirements

- Python 3.10 or newer.
- An API key from a supported AI provider (or a locally running Ollama server).
- Internet connection for cloud-based providers and URL document loading.

## Installation

**1. Clone the repository**

```bash
git clone <your-repository-url>
cd context-check
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it:

Windows (Git Bash):

```bash
source venv/Scripts/activate
```

Windows (PowerShell):

```powershell
venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install openai requests python-dotenv
```

**4. Configure environment variables**

Copy the example environment file:

```bash
cp .env.example .env
```

On Windows Command Prompt:

```cmd
copy .env.example .env
```

Open `.env` and configure your provider:

```env
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-20b
```

Replace these values with the credentials and model of your chosen provider.

Never commit your `.env` file or expose your API key publicly.

## Supported Providers

Context Check uses the OpenAI Python SDK with a configurable API base URL.

| Provider | API Base URL | Example Model |
|---|---|---|
| Groq | `https://api.groq.com/openai/v1` | `openai/gpt-oss-20b` |
| OpenAI | `https://api.openai.com/v1` | `gpt-5-nano` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | A supported Gemini model |
| OpenRouter | `https://openrouter.ai/api/v1` | A supported OpenRouter model |
| Ollama | `http://localhost:11434/v1` | A locally available model |
| Anthropic Claude | Compatible API gateway required | A supported Claude model |

**Note:** Not every provider exposes the same models or supports every API feature. Streaming and usage reporting must be supported by the selected endpoint.

## Usage

**Load a local document:**

```bash
python main.py sample.txt
```

**Load a document from a URL:**

```bash
python main.py https://www.gutenberg.org/cache/epub/1342/pg1342.txt
```

**Select a specific model:**

```bash
python main.py sample.txt --model openai/gpt-oss-20b
```

The `--model` argument overrides the model configured in `.env`.

### Example Conversation

```text
$ python main.py policy.txt

Loaded 1,254 characters. Using openai/gpt-oss-20b.
Ask a question, or type 'quit'.

You: What is the return policy?

AI: Items can be returned within 30 days of delivery.
They must be unused and in their original packaging.

[350 in · 45 out · $0.0001 · total $0.0001]
Session cost: $0.0001

You: Do I need a receipt?

AI: Yes. An order confirmation or receipt is required.

[420 in · 18 out · $0.0001 · total $0.0002]
Session cost: $0.0002

You: quit
```

*Example output is illustrative; actual token usage and costs depend on the model, document, and conversation.*

## Cost Calculation

Context Check estimates API costs using the model's input and output token prices.

The calculation is:

```text
Cost = (Input Tokens × Input Price
      + Output Tokens × Output Price) / 1,000,000
```

Prices are expressed in USD per million tokens.

Model prices are configured in the `PRICES` dictionary inside `main.py`.

```python
PRICES = {
    "gemini-4-hydrogen": (1.50, 7.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gpt-5-nano": (0.05, 0.40),
    "claude-haiku-5-5": (0.10, 0.50),
}
```

Each tuple contains:

```python
(input_price, output_price)
```

**Important:**
- These are configurable example prices, not guaranteed current provider prices.
- Update them according to your provider's official pricing.
- Models missing from the dictionary currently default to zero cost.
- Free-tier requests may have no API charge, but are still subject to provider quotas and limits.

### Free vs Paid Models

- Free tiers are useful for experimentation and smaller documents.
- Paid models generally provide higher quotas and more flexibility.
- For large documents, consider a cheaper model to reduce costs.
- Always check the provider's current token and rate limits.

## Limitations

- **Accuracy:** AI-generated answers can be incorrect or misleading.
- **Document context:** The entire document is included in the conversation's initial system prompt.
- **Token limits:** Large documents may exceed the selected model's context window.
- **Repeated input costs:** Conversation history includes the document, so input tokens and costs can increase with every question.
- **Provider limits:** Free and paid API tiers may enforce request, token-per-minute, or output-token limits.
- **File formats:** Currently designed for plain-text documents, not PDF, DOCX, or other complex document formats.
- **Data privacy:** Documents sent to cloud-based AI providers may be subject to their data retention and usage policies. Check your provider's privacy policy before uploading sensitive information.
- **Cost accuracy:** Cost estimates depend on configured pricing and reported token usage. Actual billing may differ.

## Troubleshooting

| Error | Possible Solution |
|---|---|
| `ModuleNotFoundError` | Install dependencies using `pip install openai requests python-dotenv`. |
| API authentication error | Verify `LLM_API_KEY` in `.env`. |
| Connection error | Check your internet connection and `LLM_BASE_URL`. |
| Rate limit error (429) | Wait, reduce output tokens, or check your provider's quota and rate limits. |
| Context length exceeded | Use a smaller document or a model with a larger context window. |
| Model not found | Verify the model identifier supported by your provider. |
| File not found | Check the filename and current working directory. |

## Project Structure

```text
context-check/
│
├── main.py             # Main application
├── policy.txt          # Sample document
├── .env                # Private API configuration
├── .env.example        # Example environment configuration
├── .gitignore          # Files excluded from Git
└── README.md           # Project documentation
```

## Security

- Never commit API keys to Git.
- Keep `.env` in `.gitignore`.
- Use `.env.example` to document required environment variables without exposing credentials.
- Avoid sending confidential documents to third-party AI providers unless their data policies permit it.

## License

Add your preferred open-source license here, such as MIT.