"""
Quick script to fetch Claude Code slash commands using Context7 MCP.
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.tools.registry import SearchToolRegistry as ToolRegistry
from src.tools.executor import ToolExecutor
from src.tools.mcp_tools import MCPToolManager


async def main():
    print("Connecting to Context7 MCP server...")

    registry = ToolRegistry()
    executor = ToolExecutor(registry)
    mcp_manager = MCPToolManager(registry)

    try:
        # Connect to Context7
        tools = await mcp_manager.register_stdio_server(
            name="context7",
            command="npx",
            args=["-y", "@upstash/context7-mcp@latest"]
        )

        print(f"Connected! Registered {len(tools)} tools\n")

        # Print tool info
        for tool in tools:
            print(f"Tool: {tool.name}")
            print(f"Description: {tool.description[:200]}...")
            try:
                if hasattr(tool, 'lc_tool') and hasattr(tool.lc_tool, 'args_schema'):
                    if hasattr(tool.lc_tool.args_schema, 'schema'):
                        schema = tool.lc_tool.args_schema.schema()
                        print(f"Parameters: {list(schema.get('properties', {}).keys())}")
                    elif isinstance(tool.lc_tool.args_schema, dict):
                        print(f"Parameters: {list(tool.lc_tool.args_schema.get('properties', {}).keys())}")
            except Exception as e:
                print(f"Could not inspect schema: {e}")
            print()

        # Try to resolve Claude Code library ID
        print("="*80)
        print("Step 1: Resolving library ID for 'Claude Code'...")
        print("="*80)

        try:
            result = await executor.execute_tool(
                "mcp.context7.resolve-library-id",
                {"libraryName": "claude code"}
            )
            print(f"Result: {result}\n")

            # The result should be a string containing the library info
            if result and (not isinstance(result, dict) or not result.get('error')):
                # Extract library ID and get docs
                # The result format depends on Context7's response
                print("="*80)
                print("Step 2: Fetching documentation...")
                print("="*80)

                # Try to extract library ID from the result
                library_id = None

                if isinstance(result, str):
                    # Parse the string response to find the library ID
                    # Looking for: "Context7-compatible library ID: /anthropics/claude-code"
                    import re
                    match = re.search(r'Context7-compatible library ID:\s*(/[\w-]+/[\w-]+)', result)
                    if match:
                        library_id = match.group(1)
                        print(f"Found library ID in response: {library_id}")
                    else:
                        # Use the first one from the output
                        library_id = "/anthropics/claude-code"
                        print(f"Using default library ID: {library_id}")

                elif isinstance(result, dict):
                    # Common field names that might contain the ID
                    for key in ['libraryId', 'library_id', 'id', 'context7Id']:
                        if key in result:
                            library_id = result[key]
                            break

                    # If it's a list of matches, take the first one
                    if 'matches' in result and result['matches']:
                        library_id = result['matches'][0].get('id') or result['matches'][0].get('libraryId')
                    elif 'libraries' in result and result['libraries']:
                        library_id = result['libraries'][0].get('id') or result['libraries'][0].get('libraryId')

                print(f"Extracted library ID: {library_id}\n")

                if library_id:
                    docs_result = await executor.execute_tool(
                        "mcp.context7.get-library-docs",
                        {
                            "context7CompatibleLibraryID": library_id,
                            "userQuery": "slash commands"
                        }
                    )

                    print("="*80)
                    print("CLAUDE CODE SLASH COMMANDS DOCUMENTATION")
                    print("="*80)
                    print(docs_result)
                    print("="*80)
                else:
                    print("Could not extract library ID from result")
                    print("Full result structure:", result)
            else:
                print(f"Error resolving library: {result}")

        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

    finally:
        await mcp_manager.close_all()
        print("\nClosed MCP connections")


if __name__ == "__main__":
    asyncio.run(main())
