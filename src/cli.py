import asyncio
import json
from pathlib import Path
import argparse
import sys
import tempfile

from src.models import Challenge
from src.run import run_from_json
from src.configs.fast_configs import mini_config
from src.configs.nvidia_config import nvidia_config


async def main():
    parser = argparse.ArgumentParser(description="Solve an ARC puzzle from a JSON string.")
    parser.add_argument("--config", type=str, default="mini", help="The config to use (mini or nvidia).")
    parser.add_argument("--api_key", type=str, default=None, help="The API key to use.")
    parser.add_argument("--base_url", type=str, default=None, help="The base URL to use.")

    args = parser.parse_args()

    if args.config == "mini":
        config = mini_config
    elif args.config == "nvidia":
        config = nvidia_config
    else:
        raise ValueError(f"Invalid config: {args.config}")

    if args.api_key:
        config.api_key = args.api_key
    if args.base_url:
        config.base_url = args.base_url

    challenge_json = sys.stdin.read()
    challenge_data = json.loads(challenge_json)

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_dir = Path(temp_dir)
        challenge_id = list(challenge_data.keys())[0]
        challenge_path = temp_dir / f"{challenge_id}.json"

        with open(challenge_path, "w") as f:
            json.dump(challenge_data, f)

        attempts_path = temp_dir / "attempts.json"

        await run_from_json(
            challenges_path=challenge_path,
            attempts_path=attempts_path,
            temp_attempts_dir=temp_dir,
            config=config,
            truth_solutions_path=None,
            limit=1,
        )

        # Read the result from the attempts file
        with open(attempts_path, "r") as f:
            result = json.load(f)

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
