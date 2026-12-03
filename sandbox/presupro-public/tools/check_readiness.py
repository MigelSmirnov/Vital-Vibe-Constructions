"""Readiness checks separate from synthetic tooling acceptance."""
import json
import sys
from build_index import ROOT

def check_coverage(manifest, migration, mapping, test_ids):
    errors = []
    owners = {rule for module in manifest["modules"].values() for rule in module["owns_rules"]}
    if mapping.get("schema_version") != 1 or set(mapping["rules"]) != owners:
        errors.append("Rule mapping does not match manifest")
    for rule, tests in mapping["rules"].items():
        if not tests or not set(tests) <= test_ids:
            errors.append(f"Missing or unknown test evidence: {rule}")
    if migration.get("schema_version") != 1 or not migration.get("callable_inventory_complete"):
        errors.append("Private callable inventory incomplete")
    groups = migration["groups"]
    if {g["id"] for g in groups} != {f"G{i:02}" for i in range(1, 27)} or len(groups) != 26:
        errors.append("Migration group coverage mismatch")
    for group in groups:
        disposition = group.get("approved_disposition")
        if not group.get("verified") or disposition not in {"REUSE", "ADAPT", "EXCLUDE", "NEW"}:
            errors.append(f"Unverified migration disposition: {group['id']}")
        elif disposition == "EXCLUDE":
            if not group.get("exclusion_reason"):
                errors.append(f"Missing exclusion reason: {group['id']}")
        elif not group["target_modules"] or not set(group["target_modules"]) <= set(manifest["modules"]) or not group["tests"] or not set(group["tests"]) <= test_ids:
            errors.append(f"Missing target or test evidence: {group['id']}")
    return errors

def main():
    def load(name):
        return json.loads((ROOT / "architecture" / name).read_text(encoding="utf-8"))
    # No application test inventory exists yet. Never treat synthetic tooling
    # tests as product evidence. A runtime test inventory adapter is pending.
    errors = check_coverage(load("architecture.json"), load("migration_map.json"), load("rule_tests.json"), set())
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
