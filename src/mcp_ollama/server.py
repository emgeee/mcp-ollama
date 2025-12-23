#!/usr/bin/env python

"""MCP server implementation for Ollama integration."""

from mcp.server.fastmcp import FastMCP
from ollama import Client
import os

# Global variable to hold the Ollama client
ollama = None

def initialize_client(host: str = None):
    """Initialize the Ollama client with the specified host.

    Args:
        host: Ollama server URL. If None, uses OLLAMA_HOST env var or default.
    """
    global ollama
    if host is None:
        host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    ollama = Client(host=host)

# Initialize FastMCP server
mcp = FastMCP(
    "ollama",
    dependencies=["ollama"]
)

@mcp.tool()
async def list_models() -> str:
    """List all downloaded Ollama models"""
    try:
        models = ollama.list()
        if not models.get('models'):
            return "No models found"

        formatted_models = []
        for model in models['models']:
            formatted_models.append(
                f"Name: {model.get('model', 'Unknown')}\n"
                f"Size: {model.get('size', 'Unknown')}\n"
                f"Modified: {model.get('modified_at', 'Unknown')}\n"
                "---"
            )
        return "\n".join(formatted_models)
    except Exception as e:
        return f"Error listing models: {str(e)}"

@mcp.tool()
async def show_model(name: str) -> str:
    """Get detailed information about a specific model

    Args:
        name: Name of the model to show information about
    """
    try:
        model_info = ollama.show(name)
        if not model_info:
            return f"No information found for model {name}"

        # Format the model information
        details = [
            f"Model: {name}",
            f"License: {model_info.get('license', 'Unknown')}",
            f"Format: {model_info.get('format', 'Unknown')}",
            f"Parameter Size: {model_info.get('parameter_size', 'Unknown')}",
            f"Quantization Level: {model_info.get('quantization_level', 'Unknown')}"
        ]

        # Add system prompt if available
        if model_info.get('system'):
            details.append(f"\nSystem Prompt:\n{model_info['system']}")

        # Add template if available
        if model_info.get('template'):
            details.append(f"\nTemplate:\n{model_info['template']}")

        return "\n".join(details)
    except Exception as e:
        return f"Error getting model information: {str(e)}"

@mcp.tool()
async def ask_model(model: str, question: str) -> str:
    """Ask a question to a specific Ollama model

    Args:
        model: Name of the model to use (e.g., 'llama2')
        question: The question to ask the model
    """
    try:
        response = ollama.chat(
            model=model,
            messages=[{
                'role': 'user',
                'content': question
            }]
        )
        return response['message']['content']
    except Exception as e:
        return f"Error querying model: {str(e)}"

@mcp.tool()
async def pull_model(name: str) -> str:
    """Download a model from the Ollama registry

    Args:
        name: Name of the model to pull (e.g., 'llama2', 'mistral')
    """
    try:
        # The pull operation can take a while, so we'll stream the progress
        result = ollama.pull(name)
        return f"Successfully pulled model: {name}"
    except Exception as e:
        return f"Error pulling model: {str(e)}"

@mcp.tool()
async def delete_model(name: str) -> str:
    """Delete a model to free up storage space

    Args:
        name: Name of the model to delete (e.g., 'llama2')
    """
    try:
        ollama.delete(name)
        return f"Successfully deleted model: {name}"
    except Exception as e:
        return f"Error deleting model: {str(e)}"

@mcp.tool()
async def generate_embeddings(model: str, text: str) -> str:
    """Generate vector embeddings for the given text using a specified model

    Args:
        model: Name of the embedding model to use (e.g., 'nomic-embed-text', 'mxbai-embed-large')
        text: The text to generate embeddings for
    """
    try:
        response = ollama.embed(model=model, input=text)
        embeddings = response.get('embeddings', [[]])[0]

        # Format the response with embedding info
        result = [
            f"Model: {model}",
            f"Text: {text[:100]}{'...' if len(text) > 100 else ''}",
            f"Embedding dimensions: {len(embeddings)}",
            f"Embedding vector (first 10 values): {embeddings[:10]}"
        ]
        return "\n".join(result)
    except Exception as e:
        return f"Error generating embeddings: {str(e)}"

def run_server(host: str = None) -> None:
    """Run the MCP server using stdio transport.

    Args:
        host: Ollama server URL. If None, uses OLLAMA_HOST env var or default.
    """
    initialize_client(host)
    mcp.run(transport='stdio')

if __name__ == "__main__":
    run_server()
