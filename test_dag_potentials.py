import itertools
import random
import unittest

from dag_potentials import solve, verify


class Tests(unittest.TestCase):
    def test_full_enumeration(self):
        rng = random.Random(218)
        for n in range(1, 10):
            for _ in range(30):
                edges = [(i, j, rng.randint(-20, 20))
                         for i, j in itertools.combinations(range(n), 2)
                         if rng.random() < 0.52]
                costs = {(i, j): w for i, j, w in edges}
                # Every nonempty increasing subset is one possible route.
                options = []
                for m in range(1, 1 << n):
                    p = tuple(i for i in range(n) if m >> i & 1)
                    route = list(zip(p, p[1:]))
                    if all(e in costs for e in route):
                        options.append((-sum(costs[e] for e in route), p))
                cert = solve(n, reversed(edges))
                self.assertEqual((-max(cert[1]), cert[0]), min(options))
                self.assertTrue(verify(n, edges, cert))

    def test_negative_link(self):
        edges = [(0, 1, 4), (1, 2, -2), (2, 3, 7)]
        self.assertEqual(solve(4, edges), ((0, 1, 2, 3), (9, 5, 7, 0)))

    def test_parallel_and_ties(self):
        edges = [(0, 2, 3), (0, 1, 1), (0, 1, 3), (1, 2, 0)]
        self.assertEqual(solve(3, edges), ((0, 1), (3, 0, 0)))
        self.assertTrue(verify(3, edges, ((0, 2), (3, 0, 0))))

    def test_empty_edges(self):
        self.assertEqual(solve(3, []), ((0,), (0, 0, 0)))
        self.assertTrue(verify(3, [], ((2,), (0, 0, 0))))

    def test_reject_corruption(self):
        edges = [(0, 1, 3), (1, 2, 4)]
        for cert in [None, (), ((), (0, 0, 0)), ((0, 2), (7, 4, 0)),
                     ((0, 1), (7, 4, 0)), ((0, 1, 2), (7, 3, 0)),
                     ((0, 1, 2), (7, 4, -1)), ((False, 1, 2), (7, 4, 0)),
                     ((0, 1, 2), (7.0, 4, 0)), ((0, -1), (7, 4, 0))]:
            self.assertFalse(verify(3, edges, cert))

    def test_bad_networks(self):
        for args in [(0, []), (True, []), (2, [(1, 0, 1)]), (2, [(0, 1)]),
                     (1, [(0, 0, 0)]), (3, [(1, 3, -1)]), (3, [(1, 2, 2.0)])]:
            self.assertRaises(ValueError, solve, *args)
            self.assertRaises(ValueError, verify, *args, None)
