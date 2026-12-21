<!-- generated -->
# Stack: Checking spreadsheet formula brackets (CLRS 4th ed., §10.1)

**Paradigm:** data structure · ▶ **Video:** [stack.mp4](video/stack.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/stack/)

## The real-world problem

Before a finance workbook is saved, every cell formula must have **balanced, properly nested brackets**, and any error should point to the exact column. A stack checks a formula in one left-to-right pass.

![Input](docs/img/still_1.png)

## How it works

1. **PUSH:** S[top] = x; top = top + 1 (overflow if the array is full).
2. **POP:** top = top − 1; return S[top] (underflow if empty).
3. **STACK-EMPTY:** top == 0.
4. **Brackets:** Push openers; each closer must pop its partner; end empty.

## Cost

| Measure | Value |
|---|---|
| PUSH / POP / STACK-EMPTY | O(1) |
| Bracket check | Θ(n) for n characters |
| Space | Θ(capacity) |

A dynamic array that doubles when full keeps PUSH O(1) amortized without a fixed capacity.

**Result on the data:** **3 of 6 formulas balanced**; errors at column 16 (wrong partner), column 21 (extra ')', stack underflow) and column 9 (unclosed '(').

## Run it

```bash
cd python && python stack.py && python -m unittest -v test_stack
cd java && javac BracketStack.java && java BracketStack ../data/formulas.txt
```

## Interview questions

- **Why do PUSH and POP take O(1) time?** They only read or write S[top] and change top by one; nothing else moves.
- **What are underflow and overflow?** Underflow is POP on an empty stack; overflow is PUSH when the array is full. Both must be handled explicitly.
- **How do you avoid a fixed capacity?** Use a dynamic array that doubles when full; PUSH stays O(1) amortized (Section 16.4), or use a linked list.
- **Why does one counter not suffice for several bracket types?** A counter checks only how many are open, not which kind; '([)]' has correct counts but crossed nesting. The stack remembers the order.
- **How would you implement a queue with two stacks?** Push onto an in-stack; to dequeue, if the out-stack is empty pour the in-stack into it, then pop. Each item moves at most twice, so O(1) amortized.

## Where it is used

- Function call stack in every programming language runtime
- Undo history in editors and spreadsheets
- Expression parsing and bracket matching in compilers and formula engines
