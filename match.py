
from dataclasses import dataclass
from collections import defaultdict


class State:
    def __init__(self):
        self.transitions: dict[object, set[State]] = defaultdict(set)


class NFA:
    def __init__(self, start: State, accept: State):
        self.start = start
        self.accept = accept


@dataclass(frozen=True)
class Empty: pass

@dataclass(frozen=True)
class Any: pass

@dataclass(frozen=True)
class Concat:
    left: object
    right: object

@dataclass(frozen=True)
class Alt:
    left: object
    right: object

@dataclass(frozen=True)
class Star:
    pattern: object

@dataclass(frozen=True)
class Plus:
    pattern: object

@dataclass(frozen=True)
class Optional:
    pattern: object


EMPTY, ANY = Empty(), Any()
EPSILON = object()


def compile(pattern):
    match pattern:
        case Empty():
            start, accept = State(), State()
            start.transitions[EPSILON].add(accept)
            return NFA(start, accept)

        case Any():
            start, accept = State(), State()
            start.transitions[ANY].add(accept)
            return NFA(start, accept)

        case Concat(left, right):
            a, b = compile(left), compile(right)
            a.accept.transitions[EPSILON].add(b.start)
            return NFA(a.start, b.accept)

        case Alt(left, right):
            a, b = compile(left), compile(right)
            start, accept = State(), State()
            start.transitions[EPSILON].update((a.start, b.start))
            a.accept.transitions[EPSILON].add(accept)
            b.accept.transitions[EPSILON].add(accept)
            return NFA(start, accept)

        case Star(pattern):
            child = compile(pattern)
            start, accept = State(), State()
            start.transitions[EPSILON].update((child.start, accept))
            child.accept.transitions[EPSILON].update((child.start, accept))
            return NFA(start, accept)

        case Plus(pattern):
            child = compile(pattern)
            start, accept = State(), State()
            start.transitions[EPSILON].add(child.start)
            child.accept.transitions[EPSILON].update((child.start, accept))
            return NFA(start, accept)

        case Optional(pattern):
            child = compile(pattern)
            start, accept = State(), State()
            start.transitions[EPSILON].update((child.start, accept))
            child.accept.transitions[EPSILON].add(accept)
            return NFA(start, accept)

        case _:
            try:
                hash(pattern)
            except TypeError:
                raise TypeError(f"Invalid pattern: {pattern!r}") from None
            start, accept = State(), State()
            start.transitions[pattern].add(accept)
            return NFA(start, accept)


def epsilon_closure(states):
    result = set(states)
    stack = list(states)
    while stack:
        state = stack.pop()
        new = state.transitions.get(EPSILON, set()) - result
        result.update(new)
        stack.extend(new)
    return result

def match(nfa, inputs):
    active = epsilon_closure({nfa.start})
    for value in inputs:
        following = set()
        for state in active:
            edges = state.transitions
            following.update(edges.get(ANY, ()))
            following.update(edges.get(value, ()))
        active = epsilon_closure(following)
        if not active:
            return False
    return nfa.accept in active
