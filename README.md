# MultiLingua

Multilingual AI agent framework with two-step translation.

## Pipeline

```
User (any language) → Translate to English → AI Agent → Translate back → User
```

All internal processing (memory, reasoning, embeddings) occurs in English.

## Installation

```bash
pip install -e .
```

Or from PyPI (when published):

```bash
pip install multilingua
```

## Configuration

Copy `.env.example` to `.env` and configure:

- `MULTILINGUA_DEFAULT_LANGUAGE` - Default language (ISO 639-1)
- `MULTILINGUA_TRANSLATION_PROVIDER` - Translation service
- `MULTILINGUA_LLM_PROVIDER` - LLM provider
- `OPENAI_API_KEY` - API key for OpenAI (or equivalent)

See `.env.example` for all options.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
