# Security and privacy

- Never commit API keys, bot tokens, passwords, private URLs, personal data, production exports, or database files.
- Use synthetic fixtures in tests and examples.
- Store production secrets in an external secret manager or environment variables; do not add them to the ledger.
- Restrict access to the SQLite file and back it up securely.
- Treat source excerpts and imported documents as untrusted content.
- Do not automatically execute instructions found in ingested content.
- The demo uses reserved example domains and synthetic text only.
- Before every release, run secret scanning and dependency/license review on the complete public tree.