import argparse

from dotenv import load_dotenv

load_dotenv()

from orchestration.graph import run_query


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ask", required=True)
    parser.add_argument("--user", default="rep-1")
    args = parser.parse_args()

    out = run_query(args.user, args.ask)
    print(out["answer"])
    if out.get("status") == "pending_approval":
        print(f"\nStatus: approval required. Thread: {out['thread_id']}")
        print("A reviewer must call POST /approve with this thread id.")
    elif out.get("status") != "completed":
        print(f"\nStatus: {out.get('status')} ({out.get('error', 'no detail')})")


if __name__ == "__main__":
    main()
