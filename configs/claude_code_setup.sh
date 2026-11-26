#!/usr/bin/env bash
set -euo pipefail

echo "Checking prerequisites..."

if ! command -v uvx >/dev/null 2>&1; then
  echo "Error: 'uvx' not found. Install uv first:"
  echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
  exit 1
fi

if ! command -v claude >/dev/null 2>&1; then
  echo "Error: 'claude' CLI (Claude Code) not found on PATH."
  echo "Install Claude Code or use configs/claude_desktop_config.json for Claude Desktop."
  exit 1
fi

echo "Registering 'blender' MCP server with Claude Code..."
claude mcp add blender -- uvx mcp-for-blender

echo ""
echo "Current MCP servers registered in Claude Code:"
claude mcp list

echo ""
echo "Done! Next steps:"
echo "  1. Open Blender and enable the mcp-for-blender addon (addon.py)."
echo "  2. In Blender's 3D Viewport, press 'N' -> MCP tab -> Start MCP Server."
echo "  3. Start Claude Code ('claude') and ask it to build a 3D character!"
