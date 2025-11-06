"""
Example usage of Context7 MCP server.

Context7 provides up-to-date code documentation and examples for libraries and frameworks.
It dynamically fetches the latest documentation and injects it into the AI context.

Prerequisites:
- Node.js >= v18.0.0
- Internet connection for fetching documentation
- Optional: Context7 API key for higher rate limits (get it at https://context7.com/dashboard)
"""
import asyncio
import os
from src.tools.registry import SearchToolRegistry as ToolRegistry
from src.tools.executor import ToolExecutor
from src.tools.mcp_tools import MCPToolManager

async def example_stdio_connection():
    """
    Example: Connect to Context7 MCP server via stdio (recommended).
    This is the simplest way to use Context7.
    """
    print("=" * 60)
    print("Example 1: Connect to Context7 via stdio")
    print("=" * 60)

    # Create a tool registry and executor
    registry = ToolRegistry()
    executor = ToolExecutor(registry)

    # Create an MCP tool manager
    mcp_manager = MCPToolManager(registry)

    try:
        # Connect to Context7 MCP server via stdio
        print("\nConnecting to Context7 MCP server...")
        tools = await mcp_manager.register_stdio_server(
            name="context7",
            command="npx",
            args=["-y", "@upstash/context7-mcp@latest"]
        )

        print(f"Successfully registered {len(tools)} tools from Context7")
        print("\nAvailable tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")

        # Example: Use Context7 to get documentation
        # Note: The actual tool names and parameters depend on what Context7 provides
        # This is a placeholder example - adjust based on actual tools available
        if tools:
            print("\nYou can now use Context7 tools in your prompts!")
            print("Simply include 'use context7' in your prompt to fetch relevant documentation.")

    except Exception as e:
        print(f"Error connecting to Context7: {e}")
        print("\nMake sure:")
        print("1. Node.js >= v18.0.0 is installed")
        print("2. You have internet connection")
        print("3. Run: npx -y @upstash/context7-mcp@latest --help to verify installation")

    finally:
        # Always close connections when done
        await mcp_manager.close_all()
        print("\nClosed all MCP connections")

async def example_stdio_with_api_key():
    """
    Example: Connect to Context7 MCP server via stdio with API key.
    API key provides higher rate limits and access to private repositories.
    """
    print("\n" + "=" * 60)
    print("Example 2: Connect to Context7 with API key")
    print("=" * 60)

    # Get API key from environment or secrets file
    api_key = os.getenv("CONTEXT7_API_KEY", "your_context7_api_key_here")

    if api_key == "your_context7_api_key_here":
        print("\nWarning: Using placeholder API key.")
        print("Get your API key at: https://context7.com/dashboard")
        print("Set it in mcp_agent.secrets.yaml or as CONTEXT7_API_KEY environment variable")
        return

    # Create a tool registry
    registry = ToolRegistry()
    mcp_manager = MCPToolManager(registry)

    try:
        print("\nConnecting to Context7 with API key...")
        tools = await mcp_manager.register_stdio_server(
            name="context7",
            command="npx",
            args=["-y", "@upstash/context7-mcp@latest", "--api-key", api_key]
        )

        print(f"Successfully registered {len(tools)} tools with API key authentication")
        print("Benefits: Higher rate limits + access to private repositories")

    except Exception as e:
        print(f"Error connecting to Context7: {e}")

    finally:
        await mcp_manager.close_all()

async def example_http_connection():
    """
    Example: Connect to Context7 MCP server via HTTP.
    This can be useful for remote deployments.
    """
    print("\n" + "=" * 60)
    print("Example 3: Connect to Context7 via HTTP")
    print("=" * 60)

    registry = ToolRegistry()
    mcp_manager = MCPToolManager(registry)

    try:
        print("\nConnecting to Context7 HTTP endpoint...")
        tools = await mcp_manager.register_http_server(
            name="context7",
            base_url="https://mcp.context7.com/mcp"
        )

        print(f"Successfully registered {len(tools)} tools via HTTP")

    except Exception as e:
        print(f"Error connecting to Context7 HTTP endpoint: {e}")
        print("Note: HTTP endpoint may require additional configuration")

    finally:
        await mcp_manager.close_all()

async def main():
    """Run all examples."""
    print("Context7 MCP Server Examples")
    print("=" * 60)
    print("\nContext7 provides up-to-date documentation for libraries and frameworks.")
    print("It helps ensure your AI assistant has access to the latest API information.")
    print("\nPrerequisites:")
    print("  - Node.js >= v18.0.0")
    print("  - Internet connection")
    print("  - Optional: API key from https://context7.com/dashboard\n")

    # Run stdio example
    await example_stdio_connection()

    # Uncomment to run other examples:
    # await example_stdio_with_api_key()
    # await example_http_connection()

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
