#!/usr/bin/env python3
"""
NotEz Audio Engine - Entry point

Run this to start the audio engine WebSocket server.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server import run_server


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="NotEz Audio Engine - Real-time guitar pitch detection server"
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind to (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port to bind to (default: 8765)"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode with mock audio"
    )

    args = parser.parse_args()

    print(f"""
    ╔══════════════════════════════════════════╗
    ║       NotEz Audio Engine v0.1.0          ║
    ║   Real-time Guitar Pitch Detection       ║
    ╠══════════════════════════════════════════╣
    ║   Host: {args.host:<30} ║
    ║   Port: {args.port:<30} ║
    ║   Mode: {'Debug (Mock Audio)' if args.debug else 'Production':<30} ║
    ╚══════════════════════════════════════════╝
    """)

    run_server(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
