from __future__ import annotations

import argparse
import json
from pathlib import Path

from key_manager import load_providers, validate_and_filter_providers
from memory_store import KnowledgeStore


def cmd_validate_keys(args: argparse.Namespace) -> None:
    providers = load_providers(Path(args.providers_file))
    active, failed = validate_and_filter_providers(providers, timeout=args.timeout)

    out_path = Path(args.output_file)
    out_path.write_text(
        json.dumps([p.model_dump() for p in active], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Active providers written to: {out_path}")
    print(f"Active: {len(active)} | Failed: {len(failed)}")
    for reason in failed:
        print(f"- {reason}")


def cmd_ingest_url(args: argparse.Namespace) -> None:
    store = KnowledgeStore(args.db)
    inserted = store.ingest_url(args.url)
    print(f"Inserted {inserted} chunks from {args.url}")


def cmd_search(args: argparse.Namespace) -> None:
    store = KnowledgeStore(args.db)
    results = store.search(args.query, limit=args.limit)
    print(json.dumps(results, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "AI hub utilities: validate provider keys, ingest public knowledge, and query saved facts."
        )
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate-keys", help="Validate keys and keep working providers only")
    p_validate.add_argument("--providers-file", default="providers.json")
    p_validate.add_argument("--output-file", default="providers.active.json")
    p_validate.add_argument("--timeout", type=int, default=8)
    p_validate.set_defaults(func=cmd_validate_keys)

    p_ingest = sub.add_parser("ingest-url", help="Fetch URL content and save searchable chunks")
    p_ingest.add_argument("url")
    p_ingest.add_argument("--db", default="knowledge.db")
    p_ingest.set_defaults(func=cmd_ingest_url)

    p_search = sub.add_parser("search", help="Search saved knowledge")
    p_search.add_argument("query")
    p_search.add_argument("--db", default="knowledge.db")
    p_search.add_argument("--limit", type=int, default=5)
    p_search.set_defaults(func=cmd_search)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
