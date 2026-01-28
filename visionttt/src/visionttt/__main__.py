import argparse
import sys
from visionttt.api.server import run_server


def main():
    parser = argparse.ArgumentParser(prog="visionttt", description="VisionTTT CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Command: server
    server_parser = subparsers.add_parser("server", help="Start the API server")
    server_parser.add_argument(
        "--port", type=int, default=5000, help="Port (default: 5000)"
    )
    server_parser.add_argument(
        "--host", type=str, default="127.0.0.1", help="Host (default: 127.0.0.1)"
    )
    server_parser.add_argument("--debug", action="store_true", help="Run in debug mode")

    args = parser.parse_args()

    if args.command == "server":
        print("--- Starting VisionTTT Server ---")
        run_server(host=args.host, port=args.port, debug=args.debug)
    else:
        parser.print_help()
        sys.exit()


if __name__ == "__main__":
    main()
