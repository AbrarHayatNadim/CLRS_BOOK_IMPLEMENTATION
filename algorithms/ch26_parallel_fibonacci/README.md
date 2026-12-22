<!-- generated -->
# Parallel Fibonacci (fork-join P-FIB): How many cores can a fork-join job use? (CLRS 4th ed., §26.1)

**Paradigm:** parallel (fork-join) · ▶ **Video:** [parallel_fibonacci.mp4](video/parallel_fibonacci.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/parallel-fibonacci/)

## The real-world problem

A risk team will port a recursive pricing routine to a fork-join framework and must decide how many cores to rent. Using CLRS's benchmark job **P-FIB**, measure its **work** (total effort) and **span** (longest chain of dependent steps), then simulate a greedy scheduler on 1 to 1024 cores to see where extra cores stop paying off.

![Input](docs/img/still_1.png)

## How it works

1. **Spawn:** x = spawn P-FIB(n−1): the child may run in parallel with what follows.
2. **Call:** y = P-FIB(n−2) runs in the parent at the same time.
3. **Sync:** Wait for the spawned child, then return x + y.
4. **Measure:** Work = number of strands; span = longest path through the DAG; parallelism = work / span.

## Cost

| Measure | Value |
|---|---|
| Work T1 | Θ(φⁿ) |
| Span Tinf | Θ(n) |
| Parallelism | Θ(φⁿ / n) |
| Greedy time | T_P ≤ T1/P + Tinf |

With one unit per strand: T1 = 4F(n+1) − 3 and Tinf = 2n for n ≥ 2. P-FIB is a teaching example; a real program would compute Fibonacci numbers in Θ(n) serial time.

**Result on the data:** P-FIB(4): work **17**, span **8**, parallelism 2.125; greedy on 2 cores takes **11** steps (bound 16). P-FIB(20): work 43,781, span 40, parallelism ≈ 1094; 16 cores give speedup **15.91**, 1024 cores only 608.

## Run it

```bash
cd python && python parallel_fibonacci.py && python -m unittest -v test_parallel_fibonacci
cd java && javac ParallelFibonacci.java && java ParallelFibonacci ../data/job.json
```

## Interview questions

- **What are work and span?** Work T1 is the total time on one processor (the number of unit strands); span Tinf is the length of the longest path in the computation DAG, the time on unlimited processors.
- **Why is the span of P-FIB only Θ(n)?** The two recursive calls run in parallel, so Tinf(n) = max(Tinf(n−1), Tinf(n−2)) + Θ(1) = Θ(n), while the work grows like φⁿ.
- **State the greedy scheduling bound.** Any greedy scheduler achieves T_P ≤ T1/P + Tinf: each complete step does P units of work and each incomplete step shortens the remaining span by one (CLRS Theorem 26.1).
- **Why did 1024 cores give only about 608× speedup?** P is close to the parallelism (≈ 1094), so the span term Tinf = 40 is no longer small next to T1/P ≈ 43; there is not enough slack.
- **Is the speedup real on hardware?** Real runtimes add scheduling and memory overhead, so frameworks stop spawning below a cutoff size (coarsening); the DAG model ignores those constants.
- **What does sync guarantee?** That all children spawned by this procedure instance have finished, so x is safe to read.

## Where it is used

- Java's ForkJoinPool and parallel streams, which use the same spawn/sync model with work stealing
- Cilk, OpenCilk and Intel oneTBB task parallelism for recursive scientific and financial codes
- Capacity planning: estimating how many cores a recursive job can keep busy from its work and span
