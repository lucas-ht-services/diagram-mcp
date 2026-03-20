# diagram-mcp

An MCP server that generates diagrams from structured specifications. Give it nodes, edges, and icons — it gives you back a rendered diagram.

Built on [D2](https://d2lang.com) for rendering and the [Model Context Protocol](https://modelcontextprotocol.io) for tool integration, so any MCP-compatible client (Claude, Cursor, etc.) can generate diagrams in conversation.

<!-- TODO: Add screenshot -->

## Features

- **Structured diagram generation** — define nodes, edges, and groups as JSON; get back SVG, PNG, or GIF
- **7 icon packs** — AWS, Azure, GCP, Kubernetes, CNCF, Lucide, and Simple Icons with fuzzy search
- **21 node shapes** — rectangle, cylinder, cloud, diamond, person, hexagon, and more
- **Styled edges** — solid, dashed, dotted, and animated connections
- **Grouping** — nest nodes inside labeled containers
- **Themes** — 300+ D2 themes including a hand-drawn sketch mode

## How it works

```
MCP Client ──► diagram-mcp server ──► D2 engine ──► rendered image
                     │
                     ├── search_icons("load balancer")
                     ├── list_icon_packs()
                     └── generate_diagram(spec)
```

The server exposes four MCP tools:

| Tool | Description |
| --- | --- |
| `generate_diagram` | Renders a diagram from a structured spec (nodes, edges, groups, styles) |
| `search_icons` | Fuzzy-searches icons by name, alias, or category across all packs |
| `list_icons` | Lists icons in a specific pack, optionally filtered by kind |
| `list_icon_packs` | Lists available icon packs and their icon counts |

An LLM calls `search_icons` to find relevant icons (e.g. `"aws/ec2"`, `"k8s/pod"`), builds a `DiagramSpec`, and passes it to `generate_diagram`. The server compiles it to D2 source, renders it, and returns the image.

## Quick start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/)
- [Task](https://taskfile.dev) (optional, for convenience commands)

### Run

```bash
git clone https://github.com/lucas-ht-services/diagram-mcp.git
cd diagram-mcp
cp .env.example .env  # see Environment variables
task dev
```

On first run, the `sync-icons` service downloads and indexes all icon packs before the app starts. Subsequent runs skip this step unless the volume is cleared.
See [`services/sync-icons/sync_icons/README.md`](services/sync-icons/sync_icons/README.md) for details on the icon sync pipeline.

After the `sync-icons` service completes, the MCP server will be available at `http://localhost:8000/mcp`.

> [!TIP]
> A `compose.override.yaml` is included for local development — it exposes port 8000 on the host.
> This file is automatically merged by Docker Compose.

### Connect an MCP client

Add the server to your MCP client configuration:

```json
{
  "mcpServers": {
    "diagram-mcp": {
      "type": "streamable-http",
      "url": "http://localhost:8000/mcp",
      "headers": {
        "Authorization": "Bearer <your-token>"
      }
    }
  }
}
```

> [!IMPORTANT]
> The `Authorization` header is only required if `AUTH_TOKEN` is set on the server.
> Without it, the MCP endpoint is open.

### Environment variables

| Variable | Description | Default |
| --- | --- | --- |
| `AUTH_TOKEN` | Bearer token for MCP endpoint auth. If unset, the endpoint is open. | _(optional)_ |
| `OPENAI_API_KEY` | Enables LLM-generated icon aliases and kind classification | _(optional)_ |

See [`.env.example`](.env.example) for the full list.

### Using pre-built images

Docker images are published to GitHub Container Registry on every release:

```
ghcr.io/lucas-ht-services/diagram-mcp:<version>
ghcr.io/lucas-ht-services/diagram-mcp-sync-icons:<version>
```

Running `docker compose up` (without `--build`) will pull the latest published images automatically.

## Project structure

```
diagram-mcp/
├── compose.yaml               # Orchestrates both services
├── compose.override.yaml      # Local dev overrides (port binding)
├── icon-kinds.toml            # Icon category definitions
├── icon-sources.toml          # Icon pack source URLs and configs
├── Taskfile.yaml              # Global task runner
├── services/
│   ├── app/                   # MCP server (FastAPI + FastMCP + D2)
│   │   ├── app/
│   │   │   ├── tools/         # MCP tool implementations
│   │   │   └── core/          # Diagram compiler, icon registry, config
│   │   ├── Dockerfile
│   └── sync-icons/            # Icon sync service
│       ├── sync_icons/        # Downloads, normalizes, and indexes icons
│       └── Dockerfile
└── .github/
    └── workflows/             # CI: lint, test, image build & push
```

## Icon packs

Icon assets are not included in this repository. They are downloaded at run time by the sync-icons service. See [ACKNOWLEDGMENTS](.github/ACKNOWLEDGMENTS.md) for full attribution.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](.github/CONTRIBUTING.md) before getting started.
