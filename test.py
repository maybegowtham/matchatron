
from match import *


def test(pattern, accepted=(), rejected=()):
    nfa = compile(pattern)
    for inputs in accepted:
        assert match(nfa, inputs), f"Expected match: {inputs!r}"
    for inputs in rejected:
        assert not match(nfa, inputs), f"Unexpected match: {inputs!r}"


# Empty pattern: matches only empty input
test(
    EMPTY,
    accepted=[[], ()],
    rejected=[[1], [1, 2]],
)


# Literal symbols
test(
    1,
    accepted=[[1]],
    rejected=[[], [2], [1, 1]],
)


# Any symbol
test(
    ANY,
    accepted=[[1], [None], [(1, 2)], ["hello"]],
    rejected=[[], [1, 2]],
)


# Concatenation: 1 followed by 2
test(
    Concat(1, 2),
    accepted=[[1, 2]],
    rejected=[[], [1], [2, 1], [1, 2, 3]],
)


# Alternation: either 1 or 2
test(
    Alt(1, 2),
    accepted=[[1], [2]],
    rejected=[[], [1, 2], [3]],
)


# Zero or more occurrences of 1
test(
    Star(1),
    accepted=[[], [1], [1, 1], [1, 1, 1]],
    rejected=[[2], [1, 2], [2, 1]],
)


# One or more occurrences of 1
test(
    Plus(1),
    accepted=[[1], [1, 1], [1, 1, 1]],
    rejected=[[], [2], [1, 2]],
)


# Zero or one occurrence of 1
test(
    Optional(1),
    accepted=[[], [1]],
    rejected=[[1, 1], [2]],
)


# A followed by zero or more B or C: 1(2|3)*
test(
    Concat(1, Star(Alt(2, 3))),
    accepted=[
        [1],
        [1, 2],
        [1, 3],
        [1, 2, 3, 2, 2, 3],
    ],
    rejected=[
        [],
        [2],
        [1, 4],
        [2, 1],
    ],
)


# One or more repetitions of (1, 2)
test(
    Plus(Concat(1, 2)),
    accepted=[
        [1, 2],
        [1, 2, 1, 2],
        [1, 2, 1, 2, 1, 2],
    ],
    rejected=[
        [],
        [1],
        [1, 2, 1],
        [1, 1, 2],
    ],
)


# Optional 1 followed by zero or more 2s: 1?2*
test(
    Concat(Optional(1), Star(2)),
    accepted=[
        [],
        [1],
        [2],
        [2, 2],
        [1, 2],
        [1, 2, 2, 2],
    ],
    rejected=[
        [2, 1],
        [1, 1],
        [1, 2, 1],
    ],
)


# Nested repetition: (1(2|3)*)*
test(
    Star(
        Concat(
            1,
            Star(Alt(2, 3)),
        )
    ),
    accepted=[
        [],
        [1],
        [1, 2],
        [1, 2, 3, 1, 3, 2],
        [1, 2, 3, 2],
    ],
    rejected=[
        [2],
        [1, 2, 4],
    ],
)


# Wildcard between fixed symbols: 1 ANY 3
test(
    Concat(1, Concat(ANY, 3)),
    accepted=[
        [1, 2, 3],
        [1, None, 3],
        [1, (4, 5), 3],
    ],
    rejected=[
        [1, 3],
        [1, 2, 4],
        [2, 2, 3],
    ],
)


# Arbitrary hashable values can be literal symbols
test(
    Concat((1, 2), frozenset({3, 4})),
    accepted=[
        [(1, 2), frozenset({3, 4})],
    ],
    rejected=[
        [(1, 2)],
        [frozenset({3, 4}), (1, 2)],
    ],
)


# Empty expressions inside repetitions
test(Star(EMPTY), accepted=[[]])
test(Plus(EMPTY), accepted=[[]])
test(Optional(EMPTY), accepted=[[]])


# Iterators are supported
assert match(
    compile(Concat(1, Star(2))),
    iter([1, 2, 2, 2]),
)

assert not match(
    compile(Concat(1, Star(2))),
    iter([1, 2, 3]),
)


# Full matching: no implicit substring matching
test(
    Concat(1, 2),
    rejected=[
        [0, 1, 2],
        [1, 2, 3],
    ],
)


print("All tests passed!")
