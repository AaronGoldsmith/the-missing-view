"""Try a single four-turn query with exact arithmetic and no dependencies."""
from argparse import ArgumentParser, ArgumentTypeError
from fractions import Fraction as Q
from itertools import product


def parse_word(value):
    word = value.strip().upper()
    if len(word) != 4 or set(word) - set("LR"):
        raise ArgumentTypeError("Choose four turns using only L and R, for example LRLL.")
    return word


def shift(word):
    """The first pair has weight 0.32. Every level scales it by 0.72."""
    return sum((Q(32, 100) * Q(72, 100)**i
                for i, (a, b) in enumerate(zip(word, word[1:])) if a == b), Q(0))


CEILING = max(shift(w) for w in product("LR", repeat=3))


def predictions(word):
    continuous = shift(word)
    return continuous, min(continuous, CEILING)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("word", type=parse_word, help="a four-turn history")
    word = parser.parse_args().word
    a, b = predictions(word)
    print(f"{word} | Predicted downward displacement in drawing units")
    print(f"Continuing   {float(a):.6f}")
    print(f"Capped       {float(b):.6f}")
    if a == b:
        print("Same prediction. This observation cannot distinguish the two rules.")
    else:
        print(f"The rules disagree by {float(a-b):.6f}.")
        print("The original simulation follows the continuing rule.")


if __name__ == "__main__":
    main()
