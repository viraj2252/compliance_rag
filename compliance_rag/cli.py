import argparse, asyncio
from .rag import answer
from .ingest_yaml import ingest_yaml

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")

    ask = sub.add_parser("ask")
    ask.add_argument("question")
    ask.add_argument("--framework", action="append", default=[])

    ing = sub.add_parser("ingest")
    ing.add_argument("path", help="Path to controls.yaml")

    args = ap.parse_args()

    async def run():
        if args.cmd == "ask":
            fw = args.framework or None
            print(await answer(args.question, framework_filter=fw))
        elif args.cmd == "ingest":
            await ingest_yaml(args.path)
            print("Ingested.")
        else:
            ap.print_help()

    asyncio.run(run())

if __name__ == "__main__":
    main()
