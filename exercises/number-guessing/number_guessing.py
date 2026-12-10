#!/usr/bin/env python3
"""Number guessing game (1-100) with optional fixed target for testing."""

import argparse
import random


def feedback(target: int, guess: int) -> str:
    """Return 'Too low', 'Too high', or 'Correct' for a guess."""
    if guess < target:
        return "Too low"
    if guess > target:
        return "Too high"
    return "Correct"


def main() -> None:
    parser = argparse.ArgumentParser(description="Guess the number game (1-100).")
    parser.add_argument(
        "--target",
        type=int,
        default=None,
        help="Fixed target number (for deterministic testing).",
    )
    args = parser.parse_args()
    target = args.target if args.target is not None else random.randint(1, 100)

    print("I'm thinking of a number between 1 and 100.")
    print("Enter your guess, or 'q' to quit.")
    attempts = 0

    while True:
        try:
            raw = input("Your guess: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\nGoodbye! The number was {target}.")
            break
        if raw.lower() == "q":
            print(f"Goodbye! The number was {target}.")
            break
        try:
            guess = int(raw)
        except ValueError:
            print("Please enter a whole number (or 'q' to quit).")
            continue
        if not 1 <= guess <= 100:
            print("Out of range: enter a number between 1 and 100.")
            continue
        attempts += 1
        result = feedback(target, guess)
        if result == "Correct":
            print(f"Congratulations! You guessed it in {attempts} attempt(s).")
            break
        print(result)


if __name__ == "__main__":
    main()
