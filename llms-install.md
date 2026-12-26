# imzala-musavir MCP server: installation guide for AI agents

`imzala: Mali Müşavir & Vergi` is a hosted remote MCP server and a suite of 7 skills for Turkish accountants and tax professionals (SMMM, YMM, auditors): more than 18,000 GİB tax rulings, tax legislation, invoice and VAT reconciliation, deadlines, payroll, and portal walkthroughs. Nothing needs to be built locally.

- **Endpoint:** `https://mcp.imzala.net/musavir/mcp` (27 tools)
- **Transport:** Streamable HTTP
- **Authorization:** OAuth 2.1 with dynamic client registration (browser sign-in with a 6-digit e-mail code), or a personal API key (`Authorization: Bearer imz_...`) from `https://mcp.imzala.net/anahtar`. Never invent a key, and never write a key into a file that goes into version control.
- **Server name:** use `imzala-musavir`. The law edition uses `imzala`; both can be installed side by side. The Antigravity manifest (`mcp_config.json`) uses the shorter `musavir`, because Antigravity prefixes tool names with the plugin and server name.

## Cursor

- **Plugin:** install from the Cursor Marketplace, or clone this repository into `~/.cursor/plugins/local/imzala-musavir`. It loads `.cursor-plugin/plugin.json`, `.mcp.json`, `rules/imzala-musavir.mdc`, 7 `skills/`, and 2 `agents/`.
- **Manual (`~/.cursor/mcp.json` or `.cursor/mcp.json`):**
  ```json
  {
    "mcpServers": {
      "imzala-musavir": {
        "url": "https://mcp.imzala.net/musavir/mcp"
      }
    }
  }
  ```
  Copy `rules/imzala-musavir.mdc` into `.cursor/rules/` and `skills/*` into `.cursor/skills/`.

## VS Code / GitHub Copilot (`.vscode/mcp.json`)

```json
{
  "servers": {
    "imzala-musavir": {
      "type": "http",
      "url": "https://mcp.imzala.net/musavir/mcp"
    }
  }
}
```
Optionally copy `rules/AGENTS.md` to `.github/copilot-instructions.md` and `skills/*` to `.github/skills/`.

## Windsurf (`~/.codeium/windsurf/mcp_config.json`)

Add under `mcpServers`:

```json
{
  "mcpServers": {
    "imzala-musavir": {
      "serverUrl": "https://mcp.imzala.net/musavir/mcp"
    }
  }
}
```
Optionally copy `rules/AGENTS.md` into `.windsurfrules`.

## Cline / Roo Code

1. Open Cline's own MCP settings file through **MCP Servers → Configure → Configure MCP Servers**. Do not create a new `cline_mcp_settings.json` in the project folder.
2. Add this entry under `mcpServers` and keep the existing entries:
   ```json
   {
     "mcpServers": {
       "imzala-musavir": {
         "type": "streamableHttp",
         "url": "https://mcp.imzala.net/musavir/mcp",
         "disabled": false,
         "autoApprove": []
       }
     }
   }
   ```
3. Sign in with the **Authenticate** button. If the client has no sign-in screen, ask the user for a personal API key and add `"headers": { "Authorization": "Bearer <key>" }`.

## DeepSeek Harness

Run `powershell -ExecutionPolicy Bypass -File deepseek-harness\kur.ps1` on Windows or `bash deepseek-harness/kur.sh` on macOS and Linux, then quit and reopen the app. This client needs a personal API key in the `IMZALA_ANAHTAR` environment variable.

## Verify the connection

Call `kunye_dogrula` with `esas: "2023/1532"` and `karar: "2024/250"`. The server should confirm **Yargıtay 3. Hukuk Dairesi, 18.01.2024**. For a calculation check, call `hukuk_hesapla` with `hesap_turu: "tevkifat"`, `tutar: 100000`, `kdv_orani: 20`, and `kdv_tevkifat_orani: "9/10"`. The withheld VAT should be 18,000.00.

## 7 bundled skills (`skills/`)

`get-started`, `fis-fatura-mutabakat-anomali`, `vergi-takvimi-nakit-akisi`, `ozelge-denetim-izaha-davet` (includes the offline `scripts/md2udf.py` converter), `portal-ve-e-donusum-akislari`, `vergi-mevzuati-ve-resmi-gazete-takibi`, and `bordro-sgk-tesvik`.
