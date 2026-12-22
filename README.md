# CLRS, implemented: every algorithm, a real-world problem, Java + Python, animated

**Abrar Hayat Nadim** · [Project page](https://abrarhayatnadim.github.io/research/clrs/)

A long-running project to implement every algorithm in *Introduction to Algorithms* (Cormen, Leiserson, Rivest, Stein; **4th edition**, MIT Press, 2022). For each one:

1. **A real-world problem** it solves, with a small realistic dataset.
2. **Python and Java implementations** that follow the book's pseudocode, with tests.
3. **An animated video** showing the algorithm working on that problem.
4. **Explanation slides** on the [project page](https://abrarhayatnadim.github.io/research/clrs/).

## How many algorithms are in CLRS?

By the counting rule below, the 35 print chapters of the 4th edition present **96 algorithms and data structures** across **31 chapters**. Chapters 1, 3, 29 and 34 introduce ideas (asymptotic notation, linear-programming modelling and duality, NP-completeness reductions) rather than new algorithms.

**Counting rule.** One entry per named algorithm or data structure presented in the main text, usually with pseudocode. Helper procedures that serve a single algorithm are listed inside its entry, not counted separately (MERGE belongs to merge sort, MAX-HEAPIFY to heapsort, RELAX to the shortest-path algorithms). Exercises, end-of-chapter problems and the chapters moved online in the 4th edition (Fibonacci heaps, van Emde Boas trees, computational geometry) are not counted. Other counting rules give other totals: counting every named procedure separately gives a much larger number.

The full list, with chapters, CLRS procedure names, tags and real-world problems, is in [`catalog/algorithms.csv`](catalog/algorithms.csv).

## Done so far

<!-- DONE START -->
| Algorithm | Real-world problem | Code | Video |
|---|---|---|---|
| [Merge sort](algorithms/ch02_merge_sort) (§2.3) | Put a day's bank transactions from three branches into time order | [Python](algorithms/ch02_merge_sort/python/merge_sort.py) · [Java](algorithms/ch02_merge_sort/java/MergeSort.java) | [MP4](algorithms/ch02_merge_sort/video/merge_sort_bank_transactions.mp4) |
| [Insertion sort](algorithms/ch02_insertion_sort) (§2.1) | Ranking a trader's watch list | [Python](algorithms/ch02_insertion_sort/python/insertion_sort.py) · [Java](algorithms/ch02_insertion_sort/java/InsertionSort.java) | [MP4](algorithms/ch02_insertion_sort/video/insertion_sort.mp4) |
| [Standard matrix multiplication](algorithms/ch04_matrix_multiply) (§4.1) | Stress-testing fund portfolios | [Python](algorithms/ch04_matrix_multiply/python/matrix_multiply.py) · [Java](algorithms/ch04_matrix_multiply/java/MatrixMultiply.java) | [MP4](algorithms/ch04_matrix_multiply/video/matrix_multiply.mp4) |
| [Recursive matrix multiplication](algorithms/ch04_matrix_multiply_recursive) (§4.1) | Central kitchen ingredient plan | [Python](algorithms/ch04_matrix_multiply_recursive/python/matrix_multiply_recursive.py) · [Java](algorithms/ch04_matrix_multiply_recursive/java/MatrixMultiplyRecursive.java) | [MP4](algorithms/ch04_matrix_multiply_recursive/video/matrix_multiply_recursive.mp4) |
| [Strassen's algorithm](algorithms/ch04_strassen) (§4.2) | Counting two-leg flight itineraries | [Python](algorithms/ch04_strassen/python/strassen.py) · [Java](algorithms/ch04_strassen/java/Strassen.java) | [MP4](algorithms/ch04_strassen/video/strassen.mp4) |
| [The hiring problem](algorithms/ch05_hiring_problem) (§5.1–5.3) | How often will we replace our contractor? | [Python](algorithms/ch05_hiring_problem/python/hiring_problem.py) · [Java](algorithms/ch05_hiring_problem/java/HiringProblem.java) | [MP4](algorithms/ch05_hiring_problem/video/hiring_problem.mp4) |
| [Random permutation (Fisher-Yates)](algorithms/ch05_random_permutation) (§5.3) | Surprise audit visiting order | [Python](algorithms/ch05_random_permutation/python/random_permutation.py) · [Java](algorithms/ch05_random_permutation/java/RandomPermutation.java) | [MP4](algorithms/ch05_random_permutation/video/random_permutation.mp4) |
| [Online hiring (secretary problem)](algorithms/ch05_online_hiring) (§5.4.4) | Accepting a tenant's offer on the spot | [Python](algorithms/ch05_online_hiring/python/online_hiring.py) · [Java](algorithms/ch05_online_hiring/java/OnlineHiring.java) | [MP4](algorithms/ch05_online_hiring/video/online_hiring.mp4) |
| [Heapsort](algorithms/ch06_heapsort) (§6.4) | Sorting a vaccine fridge's temperature log in place | [Python](algorithms/ch06_heapsort/python/heapsort.py) · [Java](algorithms/ch06_heapsort/java/Heapsort.java) | [MP4](algorithms/ch06_heapsort/video/heapsort.mp4) |
| [Priority queue (binary max-heap)](algorithms/ch06_priority_queue) (§6.5) | Emergency department triage queue | [Python](algorithms/ch06_priority_queue/python/priority_queue.py) · [Java](algorithms/ch06_priority_queue/java/PriorityQueueHeap.java) | [MP4](algorithms/ch06_priority_queue/video/priority_queue.mp4) |
| [Quicksort](algorithms/ch07_quicksort) (§7.1) | Sort a shop page by price | [Python](algorithms/ch07_quicksort/python/quicksort.py) · [Java](algorithms/ch07_quicksort/java/Quicksort.java) | [MP4](algorithms/ch07_quicksort/video/quicksort.mp4) |
| [Randomized quicksort](algorithms/ch07_randomized_quicksort) (§7.3) | Sorting a nearly ordered settlement log | [Python](algorithms/ch07_randomized_quicksort/python/randomized_quicksort.py) · [Java](algorithms/ch07_randomized_quicksort/java/RandomizedQuicksort.java) | [MP4](algorithms/ch07_randomized_quicksort/video/randomized_quicksort.mp4) |
| [Counting sort](algorithms/ch08_counting_sort) (§8.2) | Ordering loan applications by risk grade | [Python](algorithms/ch08_counting_sort/python/counting_sort.py) · [Java](algorithms/ch08_counting_sort/java/CountingSort.java) | [MP4](algorithms/ch08_counting_sort/video/counting_sort.mp4) |
| [Radix sort](algorithms/ch08_radix_sort) (§8.3) | Bundling cheques by branch code | [Python](algorithms/ch08_radix_sort/python/radix_sort.py) · [Java](algorithms/ch08_radix_sort/java/RadixSort.java) | [MP4](algorithms/ch08_radix_sort/video/radix_sort.mp4) |
| [Bucket sort](algorithms/ch08_bucket_sort) (§8.4) | Ranking loan applicants by default risk | [Python](algorithms/ch08_bucket_sort/python/bucket_sort.py) · [Java](algorithms/ch08_bucket_sort/java/BucketSort.java) | [MP4](algorithms/ch08_bucket_sort/video/bucket_sort.mp4) |
| [Simultaneous minimum and maximum](algorithms/ch09_min_max) (§9.1) | A stock's intraday low and high | [Python](algorithms/ch09_min_max/python/min_max.py) · [Java](algorithms/ch09_min_max/java/MinMax.java) | [MP4](algorithms/ch09_min_max/video/min_max.mp4) |
| [Randomized select](algorithms/ch09_randomized_select) (§9.2) | Median condo asking price | [Python](algorithms/ch09_randomized_select/python/randomized_select.py) · [Java](algorithms/ch09_randomized_select/java/RandomizedSelect.java) | [MP4](algorithms/ch09_randomized_select/video/randomized_select.mp4) |
| [Deterministic linear-time select](algorithms/ch09_select) (§9.3) | p95 API latency with a guarantee | [Python](algorithms/ch09_select/python/select_linear.py) · [Java](algorithms/ch09_select/java/Select.java) | [MP4](algorithms/ch09_select/video/select_linear.mp4) |
| [Stack](algorithms/ch10_stack) (§10.1) | Checking spreadsheet formula brackets | [Python](algorithms/ch10_stack/python/stack.py) · [Java](algorithms/ch10_stack/java/BracketStack.java) | [MP4](algorithms/ch10_stack/video/stack.mp4) |
| [Queue](algorithms/ch10_queue) (§10.1) | A first-come, first-served support desk | [Python](algorithms/ch10_queue/python/queue_array.py) · [Java](algorithms/ch10_queue/java/TicketQueue.java) | [MP4](algorithms/ch10_queue/video/queue_array.mp4) |
| [Doubly linked list with sentinel](algorithms/ch10_linked_list) (§10.2) | An LRU cache of FX quotes | [Python](algorithms/ch10_linked_list/python/linked_list.py) · [Java](algorithms/ch10_linked_list/java/LruList.java) | [MP4](algorithms/ch10_linked_list/video/linked_list.mp4) |
| [Rooted trees (left-child, right-sibling)](algorithms/ch10_rooted_trees) (§10.3) | An org chart with any number of reports | [Python](algorithms/ch10_rooted_trees/python/rooted_trees.py) · [Java](algorithms/ch10_rooted_trees/java/OrgChart.java) | [MP4](algorithms/ch10_rooted_trees/video/rooted_trees.mp4) |
| [Direct-address table](algorithms/ch11_direct_address) (§11.1) | Bus seat bookings by seat number | [Python](algorithms/ch11_direct_address/python/direct_address.py) · [Java](algorithms/ch11_direct_address/java/DirectAddress.java) | [MP4](algorithms/ch11_direct_address/video/direct_address.mp4) |
| [Hashing with chaining](algorithms/ch11_chaining) (§11.2) | Customer lookup by email | [Python](algorithms/ch11_chaining/python/chaining.py) · [Java](algorithms/ch11_chaining/java/Chaining.java) | [MP4](algorithms/ch11_chaining/video/chaining.mp4) |
| [Hash functions: division, multiplication, universal](algorithms/ch11_hash_functions) (§11.3) | Spreading accounts across database shards | [Python](algorithms/ch11_hash_functions/python/hash_functions.py) · [Java](algorithms/ch11_hash_functions/java/HashFunctions.java) | [MP4](algorithms/ch11_hash_functions/video/hash_functions.mp4) |
| [Open addressing (double hashing)](algorithms/ch11_open_addressing) (§11.4) | A compiler's symbol table | [Python](algorithms/ch11_open_addressing/python/open_addressing.py) · [Java](algorithms/ch11_open_addressing/java/OpenAddressing.java) | [MP4](algorithms/ch11_open_addressing/video/open_addressing.mp4) |
| [Linear probing with deletion](algorithms/ch11_linear_probing) (§11.5.1) | Duplicate-payment cache | [Python](algorithms/ch11_linear_probing/python/linear_probing.py) · [Java](algorithms/ch11_linear_probing/java/LinearProbing.java) | [MP4](algorithms/ch11_linear_probing/video/linear_probing.mp4) |
| [Binary search tree](algorithms/ch12_bst) (§12.2–12.3) | An FX desk's rate board by currency code | [Python](algorithms/ch12_bst/python/bst.py) · [Java](algorithms/ch12_bst/java/BinarySearchTree.java) | [MP4](algorithms/ch12_bst/video/bst.mp4) |
| [Inorder tree walk](algorithms/ch12_inorder_walk) (§12.1) | End-of-day account report in account order | [Python](algorithms/ch12_inorder_walk/python/inorder_walk.py) · [Java](algorithms/ch12_inorder_walk/java/InorderTreeWalk.java) | [MP4](algorithms/ch12_inorder_walk/video/inorder_walk.mp4) |
| [Red-black tree](algorithms/ch13_red_black_tree) (§13.1–13.4) | Order book price levels that stay balanced | [Python](algorithms/ch13_red_black_tree/python/red_black_tree.py) · [Java](algorithms/ch13_red_black_tree/java/RedBlackTree.java) | [MP4](algorithms/ch13_red_black_tree/video/red_black_tree.mp4) |
| [Rod cutting](algorithms/ch14_rod_cutting) (§14.1) | Cutting steel bars for the most revenue | [Python](algorithms/ch14_rod_cutting/python/rod_cutting.py) · [Java](algorithms/ch14_rod_cutting/java/RodCutting.java) | [MP4](algorithms/ch14_rod_cutting/video/rod_cutting.mp4) |
| [Matrix-chain multiplication](algorithms/ch14_matrix_chain) (§14.2) | Ordering the products in a scoring pipeline | [Python](algorithms/ch14_matrix_chain/python/matrix_chain.py) · [Java](algorithms/ch14_matrix_chain/java/MatrixChain.java) | [MP4](algorithms/ch14_matrix_chain/video/matrix_chain.mp4) |
| [Longest common subsequence](algorithms/ch14_lcs) (§14.4) | Diffing two versions of a loan agreement | [Python](algorithms/ch14_lcs/python/lcs.py) · [Java](algorithms/ch14_lcs/java/LCS.java) | [MP4](algorithms/ch14_lcs/video/lcs.mp4) |
| [Optimal binary search tree](algorithms/ch14_optimal_bst) (§14.5) | A spell-checker's lookup tree for banking chat | [Python](algorithms/ch14_optimal_bst/python/optimal_bst.py) · [Java](algorithms/ch14_optimal_bst/java/OptimalBST.java) | [MP4](algorithms/ch14_optimal_bst/video/optimal_bst.mp4) |
| [Activity selection](algorithms/ch15_activity_selection) (§15.1) | Booking a hospital operating theatre | [Python](algorithms/ch15_activity_selection/python/activity_selection.py) · [Java](algorithms/ch15_activity_selection/java/ActivitySelection.java) | [MP4](algorithms/ch15_activity_selection/video/activity_selection.mp4) |
| [Fractional knapsack](algorithms/ch15_fractional_knapsack) (§15.2) | Loading a barge with divisible cargo | [Python](algorithms/ch15_fractional_knapsack/python/fractional_knapsack.py) · [Java](algorithms/ch15_fractional_knapsack/java/FractionalKnapsack.java) | [MP4](algorithms/ch15_fractional_knapsack/video/fractional_knapsack.mp4) |
| [Huffman codes](algorithms/ch15_huffman) (§15.3) | Compressing a payment gateway's status log | [Python](algorithms/ch15_huffman/python/huffman.py) · [Java](algorithms/ch15_huffman/java/Huffman.java) | [MP4](algorithms/ch15_huffman/video/huffman.mp4) |
| [Offline caching (furthest in future)](algorithms/ch15_offline_caching) (§15.4) | Benchmarking a bank API's FX-rate cache | [Python](algorithms/ch15_offline_caching/python/offline_caching.py) · [Java](algorithms/ch15_offline_caching/java/OfflineCaching.java) | [MP4](algorithms/ch15_offline_caching/video/offline_caching.mp4) |
| [Multipop stack (amortized analysis)](algorithms/ch16_multipop_stack) (§16.1–16.3) | Cancel the last k orders | [Python](algorithms/ch16_multipop_stack/python/multipop_stack.py) · [Java](algorithms/ch16_multipop_stack/java/MultipopStack.java) | [MP4](algorithms/ch16_multipop_stack/video/multipop_stack.mp4) |
| [Binary counter (amortized INCREMENT)](algorithms/ch16_binary_counter) (§16.1–16.3) | Wear on an ATM's transaction counter | [Python](algorithms/ch16_binary_counter/python/binary_counter.py) · [Java](algorithms/ch16_binary_counter/java/BinaryCounter.java) | [MP4](algorithms/ch16_binary_counter/video/binary_counter.mp4) |
| [Dynamic tables (doubling and halving)](algorithms/ch16_dynamic_table) (§16.4) | A transfer buffer that grows and shrinks | [Python](algorithms/ch16_dynamic_table/python/dynamic_table.py) · [Java](algorithms/ch16_dynamic_table/java/DynamicTable.java) | [MP4](algorithms/ch16_dynamic_table/video/dynamic_table.mp4) |
| [Order-statistic tree](algorithms/ch17_order_statistic_tree) (§17.1) | A live trading-challenge leaderboard | [Python](algorithms/ch17_order_statistic_tree/python/order_statistic_tree.py) · [Java](algorithms/ch17_order_statistic_tree/java/OrderStatisticTree.java) | [MP4](algorithms/ch17_order_statistic_tree/video/order_statistic_tree.mp4) |
| [Interval tree](algorithms/ch17_interval_tree) (§17.3) | Which meetings clash with a time slot? | [Python](algorithms/ch17_interval_tree/python/interval_tree.py) · [Java](algorithms/ch17_interval_tree/java/IntervalTree.java) | [MP4](algorithms/ch17_interval_tree/video/interval_tree.mp4) |
| [B-tree](algorithms/ch18_b_tree) (§18.1–18.2) | A disk-based account index | [Python](algorithms/ch18_b_tree/python/b_tree.py) · [Java](algorithms/ch18_b_tree/java/BTree.java) | [MP4](algorithms/ch18_b_tree/video/b_tree.mp4) |
| [Disjoint-set forest (union by rank, path compression)](algorithms/ch19_disjoint_set_forest) (§19.3) | Merge duplicate customer records | [Python](algorithms/ch19_disjoint_set_forest/python/disjoint_set_forest.py) · [Java](algorithms/ch19_disjoint_set_forest/java/DisjointSetForest.java) | [MP4](algorithms/ch19_disjoint_set_forest/video/disjoint_set_forest.mp4) |
| [Connected components with disjoint sets](algorithms/ch19_connected_components) (§19.1) | Fraud rings from shared devices | [Python](algorithms/ch19_connected_components/python/connected_components.py) · [Java](algorithms/ch19_connected_components/java/ConnectedComponents.java) | [MP4](algorithms/ch19_connected_components/video/connected_components.mp4) |
| [Breadth-first search](algorithms/ch20_bfs) (§20.2) | Fewest hops across KL rail interchanges | [Python](algorithms/ch20_bfs/python/bfs.py) · [Java](algorithms/ch20_bfs/java/BreadthFirstSearch.java) | [MP4](algorithms/ch20_bfs/video/bfs.mp4) |
| [Depth-first search](algorithms/ch20_dfs) (§20.3) | Finding circular imports between modules | [Python](algorithms/ch20_dfs/python/dfs.py) · [Java](algorithms/ch20_dfs/java/DepthFirstSearch.java) | [MP4](algorithms/ch20_dfs/video/dfs.mp4) |
| [Topological sort](algorithms/ch20_topological_sort) (§20.4) | Ordering a bank's nightly ETL jobs | [Python](algorithms/ch20_topological_sort/python/topological_sort.py) · [Java](algorithms/ch20_topological_sort/java/TopologicalSort.java) | [MP4](algorithms/ch20_topological_sort/video/topological_sort.mp4) |
| [Strongly connected components](algorithms/ch20_scc) (§20.5) | Spotting circular payments between accounts | [Python](algorithms/ch20_scc/python/scc.py) · [Java](algorithms/ch20_scc/java/StronglyConnectedComponents.java) | [MP4](algorithms/ch20_scc/video/scc.mp4) |
| [Kruskal's algorithm](algorithms/ch21_kruskal) (§21.2) | Laying fibre between district towns at least cost | [Python](algorithms/ch21_kruskal/python/kruskal.py) · [Java](algorithms/ch21_kruskal/java/Kruskal.java) | [MP4](algorithms/ch21_kruskal/video/kruskal.mp4) |
| [Prim's algorithm](algorithms/ch21_prim) (§21.2) | Planning power lines from a substation | [Python](algorithms/ch21_prim/python/prim.py) · [Java](algorithms/ch21_prim/java/Prim.java) | [MP4](algorithms/ch21_prim/video/prim.mp4) |
| [Bellman-Ford algorithm](algorithms/ch22_bellman_ford) (§22.1) | Spotting a currency-arbitrage loop | [Python](algorithms/ch22_bellman_ford/python/bellman_ford.py) · [Java](algorithms/ch22_bellman_ford/java/BellmanFord.java) | [MP4](algorithms/ch22_bellman_ford/video/bellman_ford.mp4) |
| [Shortest paths in a DAG](algorithms/ch22_dag_shortest_paths) (§22.2) | Critical path of a product launch | [Python](algorithms/ch22_dag_shortest_paths/python/dag_shortest_paths.py) · [Java](algorithms/ch22_dag_shortest_paths/java/DagShortestPaths.java) | [MP4](algorithms/ch22_dag_shortest_paths/video/dag_shortest_paths.mp4) |
| [Dijkstra's algorithm](algorithms/ch22_dijkstra) (§22.3) | Fastest delivery routes from a parcel hub | [Python](algorithms/ch22_dijkstra/python/dijkstra.py) · [Java](algorithms/ch22_dijkstra/java/Dijkstra.java) | [MP4](algorithms/ch22_dijkstra/video/dijkstra.mp4) |
| [Difference constraints](algorithms/ch22_difference_constraints) (§22.4) | Timing a bank's overnight batch jobs | [Python](algorithms/ch22_difference_constraints/python/difference_constraints.py) · [Java](algorithms/ch22_difference_constraints/java/DifferenceConstraints.java) | [MP4](algorithms/ch22_difference_constraints/video/difference_constraints.mp4) |
| [APSP by repeated squaring](algorithms/ch23_apsp_repeated_squaring) (§23.1) | Travel-time table between Klang Valley towns | [Python](algorithms/ch23_apsp_repeated_squaring/python/apsp_repeated_squaring.py) · [Java](algorithms/ch23_apsp_repeated_squaring/java/ApspRepeatedSquaring.java) | [MP4](algorithms/ch23_apsp_repeated_squaring/video/apsp_repeated_squaring.mp4) |
| [Floyd-Warshall](algorithms/ch23_floyd_warshall) (§23.2) | Truck travel-time matrix between warehouses | [Python](algorithms/ch23_floyd_warshall/python/floyd_warshall.py) · [Java](algorithms/ch23_floyd_warshall/java/FloydWarshall.java) | [MP4](algorithms/ch23_floyd_warshall/video/floyd_warshall.mp4) |
| [Transitive closure](algorithms/ch23_transitive_closure) (§23.2) | Who can approve whom in a finance team | [Python](algorithms/ch23_transitive_closure/python/transitive_closure.py) · [Java](algorithms/ch23_transitive_closure/java/TransitiveClosure.java) | [MP4](algorithms/ch23_transitive_closure/video/transitive_closure.mp4) |
| [Johnson's algorithm](algorithms/ch23_johnson) (§23.3) | Freight costs with backhaul rebates | [Python](algorithms/ch23_johnson/python/johnson.py) · [Java](algorithms/ch23_johnson/java/Johnson.java) | [MP4](algorithms/ch23_johnson/video/johnson.mp4) |
| [Ford-Fulkerson method](algorithms/ch24_ford_fulkerson) (§24.2) | Maximum daily throughput of a supply network | [Python](algorithms/ch24_ford_fulkerson/python/ford_fulkerson.py) · [Java](algorithms/ch24_ford_fulkerson/java/FordFulkerson.java) | [MP4](algorithms/ch24_ford_fulkerson/video/ford_fulkerson.mp4) |
| [Edmonds-Karp algorithm](algorithms/ch24_edmonds_karp) (§24.2) | Maximum replication throughput between data centres | [Python](algorithms/ch24_edmonds_karp/python/edmonds_karp.py) · [Java](algorithms/ch24_edmonds_karp/java/EdmondsKarp.java) | [MP4](algorithms/ch24_edmonds_karp/video/edmonds_karp.mp4) |
| [Maximum bipartite matching via flow](algorithms/ch24_bipartite_matching_flow) (§24.3) | Assigning delivery drivers to orders | [Python](algorithms/ch24_bipartite_matching_flow/python/bipartite_matching_flow.py) · [Java](algorithms/ch24_bipartite_matching_flow/java/BipartiteMatchingFlow.java) | [MP4](algorithms/ch24_bipartite_matching_flow/video/bipartite_matching_flow.mp4) |
| [Hopcroft-Karp algorithm](algorithms/ch25_hopcroft_karp) (§25.1) | Placing students in project slots | [Python](algorithms/ch25_hopcroft_karp/python/hopcroft_karp.py) · [Java](algorithms/ch25_hopcroft_karp/java/HopcroftKarp.java) | [MP4](algorithms/ch25_hopcroft_karp/video/hopcroft_karp.mp4) |
| [Gale-Shapley stable matching](algorithms/ch25_gale_shapley) (§25.2) | Matching new doctors to hospitals | [Python](algorithms/ch25_gale_shapley/python/gale_shapley.py) · [Java](algorithms/ch25_gale_shapley/java/GaleShapley.java) | [MP4](algorithms/ch25_gale_shapley/video/gale_shapley.mp4) |
| [Hungarian algorithm (assignment problem)](algorithms/ch25_hungarian) (§25.3) | Assigning auditors to client sites | [Python](algorithms/ch25_hungarian/python/hungarian.py) · [Java](algorithms/ch25_hungarian/java/Hungarian.java) | [MP4](algorithms/ch25_hungarian/video/hungarian.mp4) |
| [Parallel Fibonacci (fork-join P-FIB)](algorithms/ch26_parallel_fibonacci) (§26.1) | How many cores can a fork-join job use? | [Python](algorithms/ch26_parallel_fibonacci/python/parallel_fibonacci.py) · [Java](algorithms/ch26_parallel_fibonacci/java/ParallelFibonacci.java) | [MP4](algorithms/ch26_parallel_fibonacci/video/parallel_fibonacci.mp4) |
| [Parallel matrix multiplication](algorithms/ch26_parallel_matrix_multiply) (§26.2) | Multi-core portfolio risk: covariance × weights | [Python](algorithms/ch26_parallel_matrix_multiply/python/parallel_matrix_multiply.py) · [Java](algorithms/ch26_parallel_matrix_multiply/java/ParallelMatrixMultiply.java) | [MP4](algorithms/ch26_parallel_matrix_multiply/video/parallel_matrix_multiply.mp4) |
| [Parallel merge sort (P-MERGE-SORT)](algorithms/ch26_parallel_merge_sort) (§26.3) | Time-ordering a payment gateway's logs on many cores | [Python](algorithms/ch26_parallel_merge_sort/python/parallel_merge_sort.py) · [Java](algorithms/ch26_parallel_merge_sort/java/ParallelMergeSort.java) | [MP4](algorithms/ch26_parallel_merge_sort/video/parallel_merge_sort.mp4) |
| [Rent-or-buy (waiting for an elevator)](algorithms/ch27_rent_or_buy) (§27.1) | Rent or buy a GPU server without knowing the future | [Python](algorithms/ch27_rent_or_buy/python/rent_or_buy.py) · [Java](algorithms/ch27_rent_or_buy/java/RentOrBuy.java) | [MP4](algorithms/ch27_rent_or_buy/video/rent_or_buy.mp4) |
| [Move-to-front self-organising list](algorithms/ch27_move_to_front) (§27.2) | Ordering a banking app's saved payees | [Python](algorithms/ch27_move_to_front/python/move_to_front.py) · [Java](algorithms/ch27_move_to_front/java/MoveToFront.java) | [MP4](algorithms/ch27_move_to_front/video/move_to_front.mp4) |
| [Online caching (LRU, randomized marking)](algorithms/ch27_online_caching) (§27.3) | Which pages should a CDN edge cache keep? | [Python](algorithms/ch27_online_caching/python/online_caching.py) · [Java](algorithms/ch27_online_caching/java/OnlineCaching.java) | [MP4](algorithms/ch27_online_caching/video/online_caching.mp4) |
| [Euclid's algorithm](algorithms/ch31_euclid) (§31.2) | When do all payment cycles line up? | [Python](algorithms/ch31_euclid/python/euclid.py) · [Java](algorithms/ch31_euclid/java/Euclid.java) | [MP4](algorithms/ch31_euclid/video/euclid.mp4) |
| [Extended Euclid](algorithms/ch31_extended_euclid) (§31.2) | Private exponent of a toy RSA key | [Python](algorithms/ch31_extended_euclid/python/extended_euclid.py) · [Java](algorithms/ch31_extended_euclid/java/ExtendedEuclid.java) | [MP4](algorithms/ch31_extended_euclid/video/extended_euclid.mp4) |
| [Modular linear equation solver](algorithms/ch31_modular_linear_equations) (§31.4) | Fee reconciliation and calendar questions | [Python](algorithms/ch31_modular_linear_equations/python/modular_linear_equations.py) · [Java](algorithms/ch31_modular_linear_equations/java/ModularLinearEquations.java) | [MP4](algorithms/ch31_modular_linear_equations/video/modular_linear_equations.mp4) |
| [Modular exponentiation](algorithms/ch31_modular_exponentiation) (§31.6) | Decrypting an RSA message | [Python](algorithms/ch31_modular_exponentiation/python/modular_exponentiation.py) · [Java](algorithms/ch31_modular_exponentiation/java/ModularExponentiation.java) | [MP4](algorithms/ch31_modular_exponentiation/video/modular_exponentiation.mp4) |
| [RSA public-key cryptosystem](algorithms/ch31_rsa) (§31.7) | Encrypt a payment instruction, sign an app update | [Python](algorithms/ch31_rsa/python/rsa.py) · [Java](algorithms/ch31_rsa/java/RSA.java) | [MP4](algorithms/ch31_rsa/video/rsa.mp4) |
| [Miller-Rabin primality test](algorithms/ch31_miller_rabin) (§31.8) | Screening candidates for cryptographic keys | [Python](algorithms/ch31_miller_rabin/python/miller_rabin.py) · [Java](algorithms/ch31_miller_rabin/java/MillerRabin.java) | [MP4](algorithms/ch31_miller_rabin/video/miller_rabin.mp4) |
| [Naive string matching](algorithms/ch32_naive_string_matching) (§32.1) | Screening payments for a scam keyword | [Python](algorithms/ch32_naive_string_matching/python/naive_string_matching.py) · [Java](algorithms/ch32_naive_string_matching/java/NaiveStringMatcher.java) | [MP4](algorithms/ch32_naive_string_matching/video/naive_string_matching.mp4) |
| [Rabin-Karp matching](algorithms/ch32_rabin_karp) (§32.2) | Spotting a blacklisted account fragment in transfer references | [Python](algorithms/ch32_rabin_karp/python/rabin_karp.py) · [Java](algorithms/ch32_rabin_karp/java/RabinKarp.java) | [MP4](algorithms/ch32_rabin_karp/video/rabin_karp.mp4) |
| [Finite-automaton string matching](algorithms/ch32_finite_automaton) (§32.3) | Detecting a brute-force login signature | [Python](algorithms/ch32_finite_automaton/python/finite_automaton.py) · [Java](algorithms/ch32_finite_automaton/java/FiniteAutomatonMatcher.java) | [MP4](algorithms/ch32_finite_automaton/video/finite_automaton.mp4) |
| [Knuth-Morris-Pratt matching](algorithms/ch32_kmp) (§32.4) | Detecting a flapping network link | [Python](algorithms/ch32_kmp/python/kmp.py) · [Java](algorithms/ch32_kmp/java/KMP.java) | [MP4](algorithms/ch32_kmp/video/kmp.mp4) |
| [Suffix array and LCP array](algorithms/ch32_suffix_array) (§32.5) | Finding the longest repeated motif in a DNA read | [Python](algorithms/ch32_suffix_array/python/suffix_array.py) · [Java](algorithms/ch32_suffix_array/java/SuffixArray.java) | [MP4](algorithms/ch32_suffix_array/video/suffix_array.mp4) |
<!-- DONE END -->

## Repository layout

```
catalog/                      algorithms.csv and the script that builds the table below
algorithms/chNN_<name>/
    python/                   implementation + unittest tests
    java/                     implementation + dependency-free tests (Java 17+)
    data/                     the real-world sample data
    video/                    animation.html (the source) and the rendered MP4
    docs/                     explanation
```

## The catalogue

✅ done · ⏳ planned

<!-- CATALOG START -->
| # | Ch. | Algorithm | Tags | Real-world problem | Python | Java | Video |
|---|---|---|---|---|---|---|---|
| 1 | 2 | [Insertion sort](algorithms/ch02_insertion_sort) | incremental; sorting | Keep a small, nearly sorted list in order as items arrive, e.g. re-ranking a trader's watch list after each price tick. | ✅ | ✅ | ✅ |
| 2 | 2 | [Merge sort](algorithms/ch02_merge_sort) | divide-and-conquer; sorting; stable | Put a day's bank transactions from several branches into time order for reconciliation, keeping ties in arrival order. | ✅ | ✅ | ✅ |
| 3 | 4 | [Standard matrix multiplication](algorithms/ch04_matrix_multiply) | brute force; matrices | Compute a portfolio's exposures: holdings matrix times risk-factor loadings. | ✅ | ✅ | ✅ |
| 4 | 4 | [Recursive matrix multiplication](algorithms/ch04_matrix_multiply_recursive) | divide-and-conquer; matrices | Multiply large blocked matrices in cache-friendly pieces, e.g. image filters on big satellite tiles. | ✅ | ✅ | ✅ |
| 5 | 4 | [Strassen's algorithm](algorithms/ch04_strassen) | divide-and-conquer; matrices | Speed up very large dense matrix products in scientific computing and graphics pipelines. | ✅ | ✅ | ✅ |
| 6 | 5 | [Hiring problem (randomized)](algorithms/ch05_hiring_problem) | randomized; probabilistic analysis | Estimate how many times a recruiter will replace a contractor when candidates arrive in random order. | ✅ | ✅ | ✅ |
| 7 | 5 | [Random permutation (Fisher-Yates)](algorithms/ch05_random_permutation) | randomized | Shuffle survey questions or A/B test assignments fairly, or shuffle a playlist. | ✅ | ✅ | ✅ |
| 8 | 5 | [Online hiring (secretary problem)](algorithms/ch05_online_hiring) | online; randomized | Decide when to accept a rental-flat offer when offers come one at a time and refusals are final. | ✅ | ✅ | ✅ |
| 9 | 6 | [Heapsort](algorithms/ch06_heapsort) | sorting; heap | Sort sensor readings in place on a memory-limited embedded device with a guaranteed O(n lg n). | ✅ | ✅ | ✅ |
| 10 | 6 | [Priority queue (binary heap)](algorithms/ch06_priority_queue) | data structure; heap | Serve hospital emergency patients by triage priority, or schedule jobs on a server. | ✅ | ✅ | ✅ |
| 11 | 7 | [Quicksort](algorithms/ch07_quicksort) | divide-and-conquer; sorting | Fast in-memory sorting of product prices for an online shop's 'sort by price' button. | ✅ | ✅ | ✅ |
| 12 | 7 | [Randomized quicksort](algorithms/ch07_randomized_quicksort) | divide-and-conquer; randomized; sorting | Sort data that may arrive already ordered (e.g. timestamps) without hitting the worst case. | ✅ | ✅ | ✅ |
| 13 | 8 | [Counting sort](algorithms/ch08_counting_sort) | sorting; linear time; stable | Sort exam scores (0-100) for thousands of students in linear time. | ✅ | ✅ | ✅ |
| 14 | 8 | [Radix sort](algorithms/ch08_radix_sort) | sorting; linear time | Sort millions of fixed-length IDs (phone numbers, account numbers, postcodes). | ✅ | ✅ | ✅ |
| 15 | 8 | [Bucket sort](algorithms/ch08_bucket_sort) | sorting; linear time | Sort uniformly spread values such as normalised risk scores in [0, 1). | ✅ | ✅ | ✅ |
| 16 | 9 | [Simultaneous minimum and maximum](algorithms/ch09_min_max) | order statistics | Find a stock's daily low and high from tick data with about 1.5n comparisons. | ✅ | ✅ | ✅ |
| 17 | 9 | [Randomized select](algorithms/ch09_randomized_select) | divide-and-conquer; randomized; order statistics | Find the median house price in a city without sorting all listings. | ✅ | ✅ | ✅ |
| 18 | 9 | [Deterministic linear-time select](algorithms/ch09_select) | divide-and-conquer; order statistics | Find the 99th-percentile server response time with a worst-case linear guarantee. | ✅ | ✅ | ✅ |
| 19 | 10 | [Stack](algorithms/ch10_stack) | data structure | Undo/redo in an editor; matching brackets in a formula parser. | ✅ | ✅ | ✅ |
| 20 | 10 | [Queue](algorithms/ch10_queue) | data structure | First-come-first-served customer-support tickets or print jobs. | ✅ | ✅ | ✅ |
| 21 | 10 | [Linked list (doubly linked, with sentinel)](algorithms/ch10_linked_list) | data structure | Browser back/forward history; an LRU cache's recency list. | ✅ | ✅ | ✅ |
| 22 | 10 | [Rooted trees (left-child, right-sibling)](algorithms/ch10_rooted_trees) | data structure; trees | Represent an organisation chart or a file system with any number of children per node. | ✅ | ✅ | ✅ |
| 23 | 11 | [Direct-address table](algorithms/ch11_direct_address) | data structure; hashing | Look up seat bookings by seat number in a small theatre. | ✅ | ✅ | ✅ |
| 24 | 11 | [Hashing with chaining](algorithms/ch11_chaining) | data structure; hashing | Look up customer records by email address in constant expected time. | ✅ | ✅ | ✅ |
| 25 | 11 | [Hash functions (division, multiplication, universal)](algorithms/ch11_hash_functions) | hashing; randomized | Spread user IDs evenly across database shards and resist adversarial keys. | ✅ | ✅ | ✅ |
| 26 | 11 | [Open addressing](algorithms/ch11_open_addressing) | data structure; hashing | Memory-compact symbol tables inside compilers. | ✅ | ✅ | ✅ |
| 27 | 11 | [Linear probing](algorithms/ch11_linear_probing) | data structure; hashing | Cache-friendly hash maps in high-throughput systems (e.g. in-memory key-value stores). | ✅ | ✅ | ✅ |
| 28 | 12 | [Binary search tree](algorithms/ch12_bst) | data structure; trees | Keep a dictionary of words in sorted order with search, insert and delete. | ✅ | ✅ | ✅ |
| 29 | 12 | [Inorder tree walk](algorithms/ch12_inorder_walk) | trees; traversal | Print all accounts in sorted order of account number from a BST index. | ✅ | ✅ | ✅ |
| 30 | 13 | [Red-black tree](algorithms/ch13_red_black_tree) | data structure; balanced trees | An order book keeping buy and sell orders sorted by price with O(lg n) updates (as in Java's TreeMap). | ✅ | ✅ | ✅ |
| 31 | 14 | [Rod cutting](algorithms/ch14_rod_cutting) | dynamic programming | Cut steel bars, timber or fabric into lengths that maximise revenue. | ✅ | ✅ | ✅ |
| 32 | 14 | [Matrix-chain multiplication](algorithms/ch14_matrix_chain) | dynamic programming; matrices | Choose the cheapest order to multiply a chain of matrices in a graphics or ML pipeline; query-plan join ordering is a close cousin. | ✅ | ✅ | ✅ |
| 33 | 14 | [Longest common subsequence](algorithms/ch14_lcs) | dynamic programming; strings | Diff two versions of a contract or source file; compare DNA sequences. | ✅ | ✅ | ✅ |
| 34 | 14 | [Optimal binary search tree](algorithms/ch14_optimal_bst) | dynamic programming; trees | Build a lookup tree for a spell-checker where frequent words are found fastest. | ✅ | ✅ | ✅ |
| 35 | 15 | [Activity selection](algorithms/ch15_activity_selection) | greedy; scheduling | Book the most meetings into one conference room. | ✅ | ✅ | ✅ |
| 36 | 15 | [Fractional knapsack](algorithms/ch15_fractional_knapsack) | greedy | Load a cargo plane with divisible goods (grain, fuel) to maximise value. | ✅ | ✅ | ✅ |
| 37 | 15 | [Huffman codes](algorithms/ch15_huffman) | greedy; compression | Compress text or log files (used inside ZIP/DEFLATE and JPEG). | ✅ | ✅ | ✅ |
| 38 | 15 | [Offline caching (furthest-in-future)](algorithms/ch15_offline_caching) | greedy; caching | Compute the best possible cache hit rate from a recorded access trace, as a benchmark for real cache policies. | ✅ | ✅ | ✅ |
| 39 | 16 | [Multipop stack](algorithms/ch16_multipop_stack) | amortized analysis | Cancel the last k orders in a trading session; show the average cost is still O(1). | ✅ | ✅ | ✅ |
| 40 | 16 | [Binary counter](algorithms/ch16_binary_counter) | amortized analysis | Version counters and odometers: why incrementing is O(1) on average. | ✅ | ✅ | ✅ |
| 41 | 16 | [Dynamic tables (doubling and halving)](algorithms/ch16_dynamic_table) | amortized analysis; data structure | Growable arrays such as Python lists and Java ArrayList. | ✅ | ✅ | ✅ |
| 42 | 17 | [Order-statistic tree](algorithms/ch17_order_statistic_tree) | data structure; augmented trees | Live leaderboard: a player's rank, or who is k-th, after every score update. | ✅ | ✅ | ✅ |
| 43 | 17 | [Interval tree](algorithms/ch17_interval_tree) | data structure; augmented trees | Find meetings or hotel bookings that overlap a requested time slot. | ✅ | ✅ | ✅ |
| 44 | 18 | [B-tree](algorithms/ch18_b_tree) | data structure; external memory | Database and file-system indexes on disk (MySQL InnoDB, NTFS, many others use B-tree variants). | ✅ | ✅ | ✅ |
| 45 | 19 | [Disjoint-set forest (union by rank, path compression)](algorithms/ch19_disjoint_set_forest) | data structure; union-find | Merge duplicate customer records that share an email or phone number (entity resolution). | ✅ | ✅ | ✅ |
| 46 | 19 | [Connected components with disjoint sets](algorithms/ch19_connected_components) | graphs; union-find | Group accounts linked by shared devices into fraud rings. | ✅ | ✅ | ✅ |
| 47 | 20 | [Breadth-first search](algorithms/ch20_bfs) | graphs; traversal | Fewest connections between two people in a social network; fewest hops in a network. | ✅ | ✅ | ✅ |
| 48 | 20 | [Depth-first search](algorithms/ch20_dfs) | graphs; traversal | Detect circular references between spreadsheet cells or software modules. | ✅ | ✅ | ✅ |
| 49 | 20 | [Topological sort](algorithms/ch20_topological_sort) | graphs; DAG | Order build steps, course prerequisites or ETL jobs so every dependency runs first. | ✅ | ✅ | ✅ |
| 50 | 20 | [Strongly connected components](algorithms/ch20_scc) | graphs | Find groups of accounts that all send money to each other (circular payments, a money-laundering signal). | ✅ | ✅ | ✅ |
| 51 | 21 | [Kruskal's algorithm](algorithms/ch21_kruskal) | graphs; greedy; MST | Lay fibre-optic cable to connect towns at least total cost. | ✅ | ✅ | ✅ |
| 52 | 21 | [Prim's algorithm](algorithms/ch21_prim) | graphs; greedy; MST | Design a minimum-cost electrical or water network from a central plant. | ✅ | ✅ | ✅ |
| 53 | 22 | [Bellman-Ford](algorithms/ch22_bellman_ford) | graphs; shortest paths; DP | Detect currency-arbitrage loops (negative cycles in log exchange rates). | ✅ | ✅ | ✅ |
| 54 | 22 | [Shortest paths in a DAG](algorithms/ch22_dag_shortest_paths) | graphs; shortest paths; DAG | Critical path of a construction project (PERT): the longest chain of dependent tasks. | ✅ | ✅ | ✅ |
| 55 | 22 | [Dijkstra's algorithm](algorithms/ch22_dijkstra) | graphs; shortest paths; greedy | Fastest route in a navigation app or delivery routing. | ✅ | ✅ | ✅ |
| 56 | 22 | [Difference constraints](algorithms/ch22_difference_constraints) | graphs; shortest paths | Schedule tasks with 'at least / at most k hours apart' rules, e.g. shift or exam timetabling. | ✅ | ✅ | ✅ |
| 57 | 23 | [APSP by repeated squaring](algorithms/ch23_apsp_repeated_squaring) | graphs; DP; matrices | Travel-time table between every pair of cities in a region. | ✅ | ✅ | ✅ |
| 58 | 23 | [Floyd-Warshall](algorithms/ch23_floyd_warshall) | graphs; DP | Distance matrix between all warehouses for logistics planning. | ✅ | ✅ | ✅ |
| 59 | 23 | [Transitive closure](algorithms/ch23_transitive_closure) | graphs; DP | Who can, directly or indirectly, approve whom in an access-control hierarchy. | ✅ | ✅ | ✅ |
| 60 | 23 | [Johnson's algorithm](algorithms/ch23_johnson) | graphs; shortest paths | All-pairs routing costs on large sparse networks with some negative costs (rebates, credits). | ✅ | ✅ | ✅ |
| 61 | 24 | [Ford-Fulkerson method](algorithms/ch24_ford_fulkerson) | graphs; network flow | Maximum throughput of goods through a supply network with capacity limits. | ✅ | ✅ | ✅ |
| 62 | 24 | [Edmonds-Karp](algorithms/ch24_edmonds_karp) | graphs; network flow | Maximum data throughput between two data centres through a network of links. | ✅ | ✅ | ✅ |
| 63 | 24 | [Maximum bipartite matching via flow](algorithms/ch24_bipartite_matching_flow) | graphs; network flow; matching | Match delivery drivers to orders they are qualified for, as many as possible. | ✅ | ✅ | ✅ |
| 64 | 25 | [Hopcroft-Karp](algorithms/ch25_hopcroft_karp) | graphs; matching | Large-scale assignment of students to project slots they applied for. | ✅ | ✅ | ✅ |
| 65 | 25 | [Gale-Shapley stable marriage](algorithms/ch25_gale_shapley) | graphs; matching; stable matching | Match medical residents to hospitals (as in the US National Resident Matching Program). | ✅ | ✅ | ✅ |
| 66 | 25 | [Hungarian algorithm (assignment problem)](algorithms/ch25_hungarian) | graphs; matching; optimisation | Assign auditors to client sites to minimise total travel cost. | ✅ | ✅ | ✅ |
| 67 | 26 | [Parallel Fibonacci (fork-join)](algorithms/ch26_parallel_fibonacci) | parallel | Teaching example of fork-join parallelism; the same pattern parallelises recursive pricing models. | ✅ | ✅ | ✅ |
| 68 | 26 | [Parallel matrix multiplication](algorithms/ch26_parallel_matrix_multiply) | parallel; matrices | Multi-core risk calculations on large covariance matrices. | ✅ | ✅ | ✅ |
| 69 | 26 | [Parallel merge sort](algorithms/ch26_parallel_merge_sort) | parallel; divide-and-conquer; sorting | Sort billions of log records on a multi-core server. | ✅ | ✅ | ✅ |
| 70 | 27 | [Waiting for an elevator (rent-or-buy)](algorithms/ch27_rent_or_buy) | online | Decide whether to keep renting cloud servers or buy them, without knowing future demand. | ✅ | ✅ | ✅ |
| 71 | 27 | [Move-to-front list](algorithms/ch27_move_to_front) | online; self-organising lists | Keep recently used contacts or commands at the top of a list. | ✅ | ✅ | ✅ |
| 72 | 27 | [Online caching (LRU, randomized marking)](algorithms/ch27_online_caching) | online; caching; randomized | Web-browser and CDN cache eviction. | ✅ | ✅ | ✅ |
| 73 | 28 | LU / LUP decomposition and solving | numerical; matrices | Solve circuit or structural-engineering equation systems; repeated solves in finance models. | ⏳ | ⏳ | ⏳ |
| 74 | 28 | Matrix inversion via LUP | numerical; matrices | Invert a covariance matrix for portfolio optimisation. | ⏳ | ⏳ | ⏳ |
| 75 | 28 | Least-squares approximation | numerical; regression | Fit a trend line to monthly sales or a yield curve to bond prices. | ⏳ | ⏳ | ⏳ |
| 76 | 30 | Fast Fourier transform | divide-and-conquer; signal processing | Audio equalisers, image compression and fast multiplication of very large numbers. | ⏳ | ⏳ | ⏳ |
| 77 | 31 | [Euclid's algorithm](algorithms/ch31_euclid) | number theory | Simplify fractions; find a common cycle length for recurring payments. | ✅ | ✅ | ✅ |
| 78 | 31 | [Extended Euclid](algorithms/ch31_extended_euclid) | number theory | Compute modular inverses for RSA keys. | ✅ | ✅ | ✅ |
| 79 | 31 | [Modular linear equation solver](algorithms/ch31_modular_linear_equations) | number theory | Solve check-digit and calendar problems (e.g. which weekday a date falls on). | ✅ | ✅ | ✅ |
| 80 | 31 | [Modular exponentiation](algorithms/ch31_modular_exponentiation) | number theory; repeated squaring | The core operation behind HTTPS encryption and digital signatures. | ✅ | ✅ | ✅ |
| 81 | 31 | [RSA public-key cryptosystem](algorithms/ch31_rsa) | number theory; cryptography | Encrypt and sign messages, e.g. software-update signatures. | ✅ | ✅ | ✅ |
| 82 | 31 | [Miller-Rabin primality test](algorithms/ch31_miller_rabin) | number theory; randomized | Generate large primes for cryptographic keys. | ✅ | ✅ | ✅ |
| 83 | 32 | [Naive string matching](algorithms/ch32_naive_string_matching) | strings | Find a keyword in a short document. | ✅ | ✅ | ✅ |
| 84 | 32 | [Rabin-Karp](algorithms/ch32_rabin_karp) | strings; hashing | Plagiarism detection: search for many phrases at once. | ✅ | ✅ | ✅ |
| 85 | 32 | [Finite-automaton matching](algorithms/ch32_finite_automaton) | strings; automata | Network intrusion detection scanning packet streams for a signature. | ✅ | ✅ | ✅ |
| 86 | 32 | [Knuth-Morris-Pratt](algorithms/ch32_kmp) | strings | Search logs for an error pattern in one pass without backtracking. | ✅ | ✅ | ✅ |
| 87 | 32 | [Suffix array and LCP array](algorithms/ch32_suffix_array) | strings | Full-text search indexes and finding repeated sequences in genomes. | ✅ | ✅ | ✅ |
| 88 | 33 | k-means clustering | machine learning; clustering | Segment bank customers by spending behaviour. | ⏳ | ⏳ | ⏳ |
| 89 | 33 | Weighted majority (multiplicative weights) | machine learning; online | Combine several analysts' or models' daily market predictions, trusting the accurate ones more. | ⏳ | ⏳ | ⏳ |
| 90 | 33 | Gradient descent | machine learning; optimisation | Train a credit-risk logistic regression model. | ⏳ | ⏳ | ⏳ |
| 91 | 35 | Approximate vertex cover | approximation; graphs | Place the fewest security cameras so every corridor is watched (within 2x of optimal). | ⏳ | ⏳ | ⏳ |
| 92 | 35 | Approximate travelling salesperson (metric) | approximation; graphs | Plan a delivery van's round trip within 2x of the shortest tour. | ⏳ | ⏳ | ⏳ |
| 93 | 35 | Greedy set cover | approximation; greedy | Choose the fewest suppliers that together stock every required part. | ⏳ | ⏳ | ⏳ |
| 94 | 35 | Randomized MAX-3-CNF satisfiability | approximation; randomized | Quickly satisfy most scheduling constraints when satisfying all is too hard. | ⏳ | ⏳ | ⏳ |
| 95 | 35 | Weighted vertex cover by LP rounding | approximation; linear programming | Cheapest set of inspection points covering every pipeline segment. | ⏳ | ⏳ | ⏳ |
| 96 | 35 | Subset sum (exact and approximation scheme) | approximation; DP | Match a bank deposit to the combination of invoices that adds up to it (payment reconciliation). | ⏳ | ⏳ | ⏳ |
<!-- CATALOG END -->

## Notes

- Pseudocode is not copied from the book. Each implementation is my own code following the book's procedure names and structure, with the section reference, so readers can follow along with their copy.
- If your edition differs (the 3rd edition has maximum subarray, the simplex method, push-relabel and Pollard's rho, which the 4th edition removed from print), the chapter numbers will too.
