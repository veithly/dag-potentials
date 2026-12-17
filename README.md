# DAG potentials

Compute a maximum-cost route in a directed acyclic graph, then check its
optimality independently. Useful for small scheduling and dependency tools
where a result should travel with an easy-to-audit certificate.

```python
>>> from dag_potentials import solve, verify
>>> edges = [(0, 1, 4), (1, 2, -2), (2, 3, 7), (0, 3, 5)]
>>> proof = solve(4, edges)
>>> proof
((0, 1, 2, 3), (9, 5, 7, 0))
>>> verify(4, edges, proof)
True
>>> verify(4, edges, ((0, 3), proof[1]))
False

```

Use a positive vertex count and an iterable of integer triples (u, v, cost)
with 0 <= u < v < count. Triples are lists or tuples. Parallel links use
the greatest cost. A path may start or end anywhere, including at a single
vertex with score zero. The solver breaks ties lexicographically. Both calls
consume their input iterable, so pass a list if reusing it.

The certificate contains a route and one nonnegative upper bound per vertex.
Each edge must satisfy bound[u] >= cost + bound[v]. Summing along a path
cancels the interior terms, so no route can beat the largest bound. A valid
route attaining that bound proves optimality. This checker does not trust
the solver's tie-breaking or repeat its dynamic programming.

Python 3.9+, standard library only. Both routines take O(V + E) expected time
and space for valid inputs, counting integer operations as constant cost.
Run python -m unittest -q and python -m doctest README.md. MIT licensed.
