# isard-mcp

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-compatible-blueviolet)
![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A read-only MCP server for checking your IsardVDI desktops from a local AI client.

## Tools

| Tool | What it does |
|---|---|
| `isard_list` | Lists your desktops with their IDs, names, current states and IP addresses |
| `isard_status` | Looks up one desktop by the exact `desktop_id` returned by `isard_list` |

## Typical workflow

1. Ask which of your desktops are running.
2. Choose a desktop from the list.
3. Ask the client to refresh its status and report its IP address if available.

## Installation

Use Linux or WSL with Python 3.10+, Bash, curl and jq. Run the server as the same user who runs the [IsardVDI CLI](cli/README.md).

```sh
git clone https://github.com/neevets/isard-mcp.git
cd isard-mcp
python3 -m venv .venv
.venv/bin/python -m pip install .
```

If the CLI is already configured, skip setup. Otherwise follow the [CLI installation guide](cli/README.md#install) to install its sign-in helpers, then run `isardvdi init` in a terminal. Check the existing session from this checkout.

```sh
bash cli/bin/isardvdi list --cached-json
```

**Claude Code**

```sh
claude mcp add isard -- /absolute/path/to/isard-mcp/.venv/bin/isard-mcp
```

**Other local MCP clients**

```json
{
  "mcpServers": {
    "isard": {
      "command": "/absolute/path/to/isard-mcp/.venv/bin/isard-mcp"
    }
  }
}
```

Replace the path with the installed executable. Restart the client and try `isard_list`.

## Notes

- The stdio server uses the CLI's existing session or configured API key. Keep credentials out of the MCP configuration.
- If the session expires, refresh it with `isardvdi login` in a terminal. A new SSO login can sign you out of the web portal.
- Neither tool starts or stops desktops. The original CLI and its Go port live in [cli/](cli/).
- Run `.venv/bin/python -m unittest discover -s tests` to test against a simulated portal. Run `bash cli/tests/run.sh` for the CLI suite.

## Disclaimer

Use this integration only with desktops you are authorized to access. It is an independent project with no affiliation to IsardVDI.

Built on [jvidal86/isardvdi-cli](https://github.com/jvidal86/isardvdi-cli) by [J Vidal](https://github.com/jvidal86). Original CLI © 2026 J Vidal, distributed under the [MIT License](LICENSE).
