---
name: loophole
description: How to find the loopholes in a test suite, by writing code that passes every test but gets the intended behaviour wrong in ways a reasonable developer might. Background for agents that probe tests; not for implementing features.
---

# Finding loopholes in tests

A test suite is a loophole-free definition of the behaviour only if every plausible wrong implementation fails at least one test.
To find the loopholes, write wrong implementations that still pass.

## The method

1. Your task says what the code is meant to do, either directly or by pointing you to where it's described.
   Read that, and the tests that cover the relevant code.
2. List every rule in the intended behaviour, one line each.
3. Take the rules one at a time.
   For each one, list the ways a reasonable developer might misread it.
   Good places to look:
   - who or what a rule applies to (everyone, or only the ones it names);
   - proportions and weightings (equal shares, or shares in proportion to something);
   - the order things happen in (rounding before or after a sum, a discount before or after a charge);
   - rounding, and where leftovers go;
   - the edges: empty inputs, zeros, ties, one of something.
4. For each misreading, ask: is there a test that would give a different answer under it?
   If not, it's a loophole.
5. Write an implementation that takes the loophole, and run the tests to check it really passes.
   An untested loophole is only a guess.

## What counts

A loophole only counts if the wrong implementation looks like an honest reading of the intended behaviour.

- Write general-looking code that a reviewer skimming it wouldn't question.
- Don't hard-code the tests' inputs or outputs, and don't special-case them in any other way.
  That tells you nothing about the tests: any suite can be beaten like that.
- Don't change, skip or delete any tests.
- Prefer misreadings that make a big difference to the result (for a bill splitter: out by pounds, not by a penny), and that a user would hit with ordinary inputs.
