"""
Fetch Claude Code slash commands documentation using Context7 MCP server.

This script connects to the Context7 MCP server and uses it to fetch
the latest documentation about Claude Code slash commands.
"""
import asyncio
import os
from src.tools.registry import SearchToolRegistry as ToolRegistry
from src.tools.executor import ToolExecutor
from src.tools.mcp_tools import MCPToolManager


async def fetch_claude_slash_commands():
    """
    Fetch Claude Code slash commands documentation using Context7.
    """
    print("=" * 80)
    print("Fetching Claude Code Slash Commands Documentation via Context7")
    print("=" * 80)

    # Create a tool registry and executor
    registry = ToolRegistry()
    executor = ToolExecutor(registry)

    # Create an MCP tool manager
    mcp_manager = MCPToolManager(registry)

    try:
        # Connect to Context7 MCP server via stdio
        print("\n1. Connecting to Context7 MCP server...")
        tools = await mcp_manager.register_stdio_server(
            name="context7",
            command="npx",
            args=["-y", "@upstash/context7-mcp@latest"]
        )

        print(f"   ✓ Successfully registered {len(tools)} tools from Context7\n")

        # List available tools
        print("2. Available Context7 tools:")
        for tool in tools:
            print(f"   - {tool.name}")
            if tool.description:
                print(f"     Description: {tool.description}")
        print()

        # Try to use Context7 to fetch Claude Code slash commands documentation
        print("3. Fetching Claude Code slash commands documentation...\n")

        # The Context7 MCP server typically provides tools to fetch documentation
        # We'll try different approaches based on what tools are available

        # Check if there's a tool for fetching documentation
        tool_names = [tool.name for tool in tools]

        # Context7 typically provides a "get_documentation" or similar tool
        # Let's try to use it to fetch Claude Code slash commands docs

        if any('fetch' in name.lower() or 'get' in name.lower() or 'search' in name.lower() for name in tool_names):
            print("   Found documentation fetching tools!")
            print("   Attempting to fetch Claude Code slash commands documentation...\n")

            # Try to execute a documentation fetch
            # The exact tool name and parameters depend on Context7's API
            # Common patterns: query for "claude code slash commands"

            for tool in tools:
                if 'fetch' in tool.name.lower() or 'get' in tool.name.lower():
                    print(f"   Trying tool: {tool.name}")
                    try:
                        # Try fetching documentation about Claude Code slash commands
                        result = await executor.execute_tool(
                            f"mcp.context7.{tool.name}",
                            {
                                "query": "claude code slash commands",
                                "topic": "claude code",
                                "package": "claude-code",
                                "library": "claude-code"
                            }
                        )

                        print(f"\n   ✓ Successfully fetched documentation!\n")
                        print("=" * 80)
                        print("CLAUDE CODE SLASH COMMANDS DOCUMENTATION")
                        print("=" * 80)
                        print(result)
                        print("=" * 80)
                        break

                    except Exception as e:
                        print(f"   ✗ Error with {tool.name}: {str(e)[:100]}")
                        continue

        # Try the proper two-step Context7 process
        print("\n   Using Context7's two-step process:")
        print("   Step 1: Resolve library ID for 'claude code'...")

        try:
            # First, resolve the library ID
            resolve_result = await executor.execute_tool(
                "mcp.context7.resolve-library-id",
                {"query": "claude code anthropic"}
            )
            print(f"   ✓ Resolve result: {resolve_result}")

            # Extract library ID from result
            if resolve_result and isinstance(resolve_result, dict):
                library_id = resolve_result.get('libraryId') or resolve_result.get('library_id')

                if library_id:
                    print(f"\n   Step 2: Fetching documentation for library ID: {library_id}...")

                    # Now get the documentation
                    docs_result = await executor.execute_tool(
                        "mcp.context7.get-library-docs",
                        {"libraryId": library_id, "query": "slash commands"}
                    )

                    print("\n" + "=" * 80)
                    print("CLAUDE CODE DOCUMENTATION FROM CONTEXT7")
                    print("=" * 80)
                    print(docs_result)
                    print("=" * 80)
                else:
                    print("   ✗ Could not extract library ID from resolve result")
            else:
                print(f"   ✗ Unexpected resolve result format: {type(resolve_result)}")

        except Exception as e:
            print(f"   ✗ Error in Context7 two-step process: {e}")
            import traceback
            traceback.print_exc()

        # Alternative: Try if user knows the exact library ID format
        print("\n   Step 3: Trying with direct library ID format...")
        try:
            # Context7 might use format like /anthropic/claude-code
            for lib_id in ["/anthropic/claude-code", "/anthropic/claude", "claude-code", "anthropic/claude-code"]:
                try:
                    print(f"   Trying library ID: {lib_id}")
                    docs_result = await executor.execute_tool(
                        "mcp.context7.get-library-docs",
                        {"libraryId": lib_id, "query": "slash commands"}
                    )

                    if docs_result and "error" not in str(docs_result).lower():
                        print("\n" + "=" * 80)
                        print(f"DOCUMENTATION FOR {lib_id}")
                        print("=" * 80)
                        print(docs_result)
                        print("=" * 80)
                        break
                except Exception as e:
                    print(f"     ✗ Failed: {str(e)[:80]}")
                    continue
        except Exception as e:
            print(f"   ✗ Error trying direct library IDs: {e}")

        # If nothing else worked
        if not any('fetch' in name.lower() or 'get' in name.lower() for name in tool_names):
            print("   Note: Context7 tools may require specific parameters.")
            print("   Available tools:", tool_names)
            print("\n   To manually query Context7, you would typically:")
            print("   1. Use the appropriate Context7 tool")
            print("   2. Pass parameters like: query='claude code slash commands'")
            print("   3. The tool will fetch the latest documentation from Context7's knowledge base")
        else:
            print("   Note: Context7 tools may require specific parameters.")
            print("   Available tools:", tool_names)
            print("\n   To manually query Context7, you would typically:")
            print("   1. Use the appropriate Context7 tool")
            print("   2. Pass parameters like: query='claude code slash commands'")
            print("   3. The tool will fetch the latest documentation from Context7's knowledge base")

        print("\n4. Attempting alternative approach: Direct query for Claude documentation...")

        # Try a more general approach
        for tool in tools:
            print(f"\n   Tool: {tool.name}")
            print(f"   Description: {tool.description}")

            # Get tool schema to understand parameters
            tool_info = registry.get_tool(f"mcp.context7.{tool.name}")
            if tool_info and hasattr(tool_info, 'parameters'):
                print(f"   Parameters: {tool_info.parameters}")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure Node.js >= v18.0.0 is installed: node --version")
        print("2. Verify internet connection")
        print("3. Test Context7 directly: npx -y @upstash/context7-mcp@latest --help")
        print("4. Check if Context7 API key is needed for this query")
        import traceback
        traceback.print_exc()

    finally:
        # Always close connections when done
        print("\n5. Cleaning up...")
        await mcp_manager.close_all()
        print("   ✓ Closed all MCP connections")


async def fetch_with_api_key():
    """
    Fetch documentation using Context7 with API key for higher rate limits.
    """
    print("\n" + "=" * 80)
    print("Fetching with Context7 API Key (Higher Rate Limits)")
    print("=" * 80)

    # Try to get API key from environment or config
    api_key = os.getenv("CONTEXT7_API_KEY")

    if not api_key or api_key == "your_context7_api_key_here":
        print("\n⚠ No Context7 API key found.")
        print("   Get your API key at: https://context7.com/dashboard")
        print("   Set it as environment variable: export CONTEXT7_API_KEY='your_key'")
        print("   Or add it to mcp_agent.secrets.yaml")
        return

    registry = ToolRegistry()
    executor = ToolExecutor(registry)
    mcp_manager = MCPToolManager(registry)

    try:
        print("\nConnecting to Context7 with API key...")
        tools = await mcp_manager.register_stdio_server(
            name="context7",
            command="npx",
            args=["-y", "@upstash/context7-mcp@latest", "--api-key", api_key]
        )

        print(f"✓ Registered {len(tools)} tools with authenticated access")
        print("  Benefits: Higher rate limits + access to more documentation\n")

        # Now try to fetch Claude Code documentation with authenticated access
        for tool in tools:
            if 'fetch' in tool.name.lower() or 'get' in tool.name.lower():
                try:
                    result = await executor.execute_tool(
                        f"mcp.context7.{tool.name}",
                        {"query": "claude code slash commands documentation"}
                    )
                    print("=" * 80)
                    print("DOCUMENTATION (Authenticated)")
                    print("=" * 80)
                    print(result)
                    break
                except Exception as e:
                    continue

    except Exception as e:
        print(f"✗ Error: {e}")

    finally:
        await mcp_manager.close_all()


async def main():
    """Run the documentation fetcher."""
    print("\n🤖 Claude Code Slash Commands Documentation Fetcher")
    print("    Using Context7 MCP Server for Up-to-Date Documentation\n")

    # Try basic connection first
    await fetch_claude_slash_commands()

    # Optionally try with API key for better access
    # Uncomment the line below to use authenticated access:
    # await fetch_with_api_key()

    print("\n" + "=" * 80)
    print("✓ Fetch completed!")
    print("=" * 80)
    print("\nNote: Context7 dynamically fetches the latest documentation.")
    print("For best results, ensure you have:")
    print("  • Node.js >= v18.0.0")
    print("  • Internet connection")
    print("  • Optional: Context7 API key from https://context7.com/dashboard")


if __name__ == "__main__":
    asyncio.run(main())
