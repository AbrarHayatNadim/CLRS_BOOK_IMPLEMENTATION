<!-- generated -->
# k-means clustering: Segmenting credit-card customers by spending (CLRS 4th ed., §33.1)

**Paradigm:** machine learning; clustering · ▶ **Video:** [k_means.mp4](video/k_means.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page](https://abrarhayatnadim.github.io/research/clrs/k-means/)

## The real-world problem

A bank's card team wants **3 customer segments** to target offers. Each of 12 customers is described by monthly spend on **groceries & bills** and on **travel & dining** (RM thousand). k-means groups customers so that each is close to its segment's average profile.

![Input](docs/img/still_1.png)

## How it works

1. **Initialise:** Choose k starting centers (here: the first k customers).
2. **Assign:** Give each customer to the nearest center (squared Euclidean distance).
3. **Update:** Move each center to the mean of its customers.
4. **Stop:** When no customer changes cluster; the objective has only gone down.

## Cost

| Measure | Value |
|---|---|
| One round (n points, k centers, d dimensions) | Θ(nkd) |
| Number of rounds | finite; small in practice |
| Optimality | local optimum only (finding the best clustering is NP-hard) |

Each step cannot increase f = Σ‖x − μ‖², and there are finitely many partitions, so the procedure terminates. Results depend on the starting centers; k-means++ seeding is a common improvement.

**Result on the data:** Converged in **3 rounds**: Low activity μ1 = (0.850, 0.725), Travellers μ2 = (1.850, 4.125), Everyday spenders μ3 = (4.150, 1.150), 4 customers each; objective 46.33 → 18.36 → **4.86**.

## Run it

```bash
cd python && python k_means.py && python -m unittest -v test_k_means
cd java && javac KMeans.java && java KMeans ../data/customers.csv
```

## Interview questions

- **Why does Lloyd's procedure terminate?** Neither step increases f, f strictly drops whenever an assignment changes (with consistent tie-breaking), and there are finitely many partitions of n points into k groups.
- **Is the result optimal?** Only locally: it reaches a fixed point where each point is nearest its center and each center is its cluster's mean. Minimising f exactly is NP-hard even for k = 2.
- **Why is the mean the right update?** For a fixed cluster, the point minimising the sum of squared distances to its members is their centroid.
- **How would you choose k?** Compare the objective for several k (elbow method), use silhouette scores, or let business constraints fix it.
- **What is the cost of one round?** Θ(nkd): every one of n points computes the distance to k centers in d dimensions; the update is Θ(nd).

## Where it is used

- Customer and market segmentation in banking, retail and telecoms
- Colour quantisation and image compression (each pixel replaced by its cluster's colour)
- Vector quantisation and building codebooks, e.g. visual words in computer vision
