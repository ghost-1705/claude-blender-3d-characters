#!/usr/bin/env python3
"""Verify that the Blender MCP addon socket server is reachable.

Usage:
    python3 scripts/verify_connection.py
    python3 scripts/verify_connection.py --host 127.0.0.1 --port 9876
"""

import argparse
import json
import socket
import sys


def check_blender_mcp(host: str, port: int, timeout: float) -> int:
    """Connect to the Blender MCP socket and query basic scene info."""
    print(f"Checking Blender MCP server at {host}:{port}...")
    payload = json.dumps({"type": "get_scene_info", "params": {}}).encode("utf-8")

    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(payload)

            chunks: list[bytes] = []
            while True:
                try:
                    data = sock.recv(4096)
                except socket.timeout:
                    break
                if not data:
                    break
                chunks.append(data)
                try:
                    json.loads(b"".join(chunks).decode("utf-8"))
                    break
                except json.JSONDecodeError:
                    continue

            raw = b"".join(chunks).decode("utf-8", errors="replace").strip()
            if not raw:
                print("Connected to port, but received an empty response.")
                print("Confirm the mcp-for-blender addon is active in Blender.")
                return 1

            response = json.loads(raw)
            print("Connection successful! Blender responded:")
            print(json.dumps(response, indent=2))
            return 0

    except ConnectionRefusedError:
        print(f"Connection refused at {host}:{port}.")
        print("Checklist:")
        print("  1. Is Blender currently open?")
        print("  2. Is the mcp-for-blender addon enabled in Edit -> Preferences -> Add-ons?")
        print("  3. In Blender's 3D Viewport, press 'N' -> MCP tab -> Start/Connect MCP Server.")
        return 1
    except OSError as exc:
        print(f"Socket error while connecting to {host}:{port}: {exc}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"Connected, but failed to parse JSON response: {exc}")
        return 1


def main() -> int:
    """Parse CLI arguments and run the connection check."""
    parser = argparse.ArgumentParser(
        description="Verify Blender MCP addon connectivity on localhost."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Blender MCP host")
    parser.add_argument("--port", type=int, default=9876, help="Blender MCP port")
    parser.add_argument(
        "--timeout", type=float, default=5.0, help="Socket timeout in seconds"
    )
    args = parser.parse_args()
    return check_blender_mcp(args.host, args.port, args.timeout)


if __name__ == "__main__":
    sys.exit(main())
