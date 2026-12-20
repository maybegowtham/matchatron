# Thompson NFA

A little experiment in building a pattern matcher from the ground up. This Implements Thompson's construction to turn simple, composable pattern expressions into NFAs, then simulates them to match input sequences. The goal is to keep the implementation small, readable, and easy to experiment with.

Based on https://swtch.com/~rsc/regexp/regexp1.html