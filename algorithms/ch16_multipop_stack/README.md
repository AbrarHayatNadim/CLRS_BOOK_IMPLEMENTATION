<!-- generated -->
# Multipop stack (amortized analysis): Cancel the last k orders (CLRS 4th ed., §16.1–16.3)

**Paradigm:** amortized analysis · ▶ **Video:** [multipop_stack.mp4](video/multipop_stack.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/multipop-stack/)

## The real-world problem

A broker's order-entry desk keeps a session's open orders on a stack. Clients add orders, **undo** the latest one, or **cancel the last k** in one go. A single cancel-all may touch every order, so how much does a whole session cost?

![Input](docs/img/still_1.png)

## How it works

1. **Aggregate:** Each order is popped at most once, so pops ≤ pushes ≤ n and the total is ≤ 2n.
2. **Accounting:** Charge PUSH 2: 1 for the push and 1 credit stored on the order. POP and MULTIPOP are charged 0.
3. **Potential:** Φ = number of orders on the stack, never negative. Amortized cost = actual + ΔΦ = 2, 0, 0.
4. **Credit invariant:** Credits banked always equal the stack size, so they never run out.

## Cost

| Measure | Value |
|---|---|
| MULTIPOP worst case | Θ(min(s, k)) |
| n operations, total | O(n) |
| Amortized per operation | O(1) |
| Extra space | Θ(1) beyond the stack |

Amortized bounds hold for every sequence, with no probability involved.

**Result on the data:** 12 requests (9 pushes, 1 undo, 2 multipops) cost **17 units in total**, under the amortized 18 and the bound 2n = 24, although one cancel-all alone cost 4. Order O9 is still open.

## Run it

```bash
cd python && python multipop_stack.py && python -m unittest -v test_multipop_stack
cd java && javac MultipopStack.java && java MultipopStack ../data/session_orders.csv
```

## Interview questions

- **Why is n operations O(n) when MULTIPOP alone can be O(n)?** Every pop, inside MULTIPOP or not, removes an item that was pushed earlier; there are at most n pushes, so at most n pops in total.
- **What potential function works and why is it valid?** Φ = number of items on the stack. It starts at 0 and never goes negative, so the total amortized cost bounds the total actual cost.
- **How do the accounting and potential methods differ?** Accounting stores credit on specific objects; the potential method keeps it as one number for the whole structure. Here the stored credits equal Φ.
- **Is amortized cost the same as average-case cost?** No. Average case assumes a distribution over inputs; amortized bounds hold for the worst sequence, with no probability.
- **Would the bound survive a MULTIPUSH(k) operation?** No: MULTIPUSH costs k and can be repeated, so n operations could cost Θ(nk); the O(1) amortized bound depends on pushes being unit cost.

## Where it is used

- Undo stacks that can roll back many steps at once (editors, order-entry screens)
- Monotonic-stack algorithms such as 'next greater element' and largest rectangle in a histogram, which are linear for the same reason
- Graham's scan for convex hulls (CLRS 33.3), where each point is popped at most once
