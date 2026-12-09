# imzala-musavir MCP server: installation guide for AI agents

`imzala: Mali Müşavir & Vergi` is a hosted remote MCP server for Turkish CPAs (SMMM/YMM), tax rulings (18,437 GİB özelgeleri), tax legislation, invoice/VAT reconciliation, and financial-anomaly checks. Nothing needs to be built locally.

- Endpoint: `https://mcp.imzala.net/musavir/mcp`
- Transport: Streamable HTTP
- Authorization: OAuth 2.1 with dynamic client registration (sign-in via 6-digit e-mail code), or Bearer API key from `https://mcp.imzala.net/anahtar`.

```json
"imzala-musavir": {
  "type": "streamableHttp",
  "url": "https://mcp.imzala.net/musavir/mcp",
  "disabled": false,
  "autoApprove": []
}
```
