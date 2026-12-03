"""Compare explicitly discovered runtime MCP names with the approved inventory."""
import argparse
import json
from pathlib import Path
from build_index import ROOT

def compare(expected, observed):
    if not isinstance(observed, list) or any(not isinstance(x, str) for x in observed):
        return ["Invalid runtime operation inventory"]
    errors = []
    if len(observed) != len(set(observed)):
        errors.append("Duplicate runtime operation")
    errors.extend("Missing MCP operation: " + x for x in sorted(set(expected)-set(observed)))
    errors.extend("Unexpected MCP operation: " + x for x in sorted(set(observed)-set(expected)))
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path, help="JSON array from runtime discovery")
    args = parser.parse_args()
    expected = json.loads((ROOT / "architecture/architecture.json").read_text())["public_mcp_tools"]
    errors = compare(expected, json.loads(args.inventory.read_text()))
    for error in errors:
        print(error)
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
