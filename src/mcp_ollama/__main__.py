"""Command-line entry point for MCP Ollama server."""

import argparse
from .server import run_server

def main():
    parser = argparse.ArgumentParser(
        description="MCP server for Ollama integration"
    )
    parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Ollama server URL (default: $OLLAMA_HOST or http://127.0.0.1:11434)"
    )
    args = parser.parse_args()
    run_server(host=args.host)

if __name__ == "__main__":
    main()
