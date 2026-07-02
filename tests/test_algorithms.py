# -*- coding: utf-8 -*-

import unittest
from fractions import Fraction

from algorithms.common import parse_number
from algorithms.gauss import solve_gauss
from algorithms.gauss_jordan import solve_gauss_jordan


class LinearSolverTestCase(unittest.TestCase):
    SOLVERS = (solve_gauss, solve_gauss_jordan)

    def test_unique_solution(self):
        A = [[1, 1, 1], [1, 2, -1], [2, 1, 2]]
        b = [6, 2, 10]
        for solver in self.SOLVERS:
            with self.subTest(solver=solver.__name__):
                result = solver(A, b)
                self.assertEqual(result.status, "unique")
                self.assertEqual(result.solution, [Fraction(1), Fraction(2), Fraction(3)])
                self.assertTrue(all(item["valid"] for item in result.verification))

    def test_zero_initial_pivot(self):
        A = [[0, 2], [1, 1]]
        b = [4, 3]
        for solver in self.SOLVERS:
            result = solver(A, b)
            self.assertEqual(result.status, "unique")
            self.assertEqual(result.solution, [Fraction(1), Fraction(2)])

    def test_no_solution(self):
        A = [[1, 1], [2, 2]]
        b = [2, 5]
        for solver in self.SOLVERS:
            result = solver(A, b)
            self.assertEqual(result.status, "none")
            self.assertLess(result.rank_a, result.rank_augmented)

    def test_infinite_solutions(self):
        A = [[1, 1], [2, 2]]
        b = [2, 4]
        for solver in self.SOLVERS:
            result = solver(A, b)
            self.assertEqual(result.status, "infinite")
            self.assertEqual(result.free_columns, [1])
            self.assertIn(0, result.parametric_solution)
            self.assertIn(1, result.parametric_solution)

    def test_fraction_input_is_exact(self):
        self.assertEqual(parse_number("0.1"), Fraction(1, 10))
        self.assertEqual(parse_number("1,5"), Fraction(3, 2))
        self.assertEqual(parse_number("3/4"), Fraction(3, 4))

    def test_small_nonzero_value_is_not_treated_as_zero(self):
        A = [[Fraction(1, 10**12), 0], [0, 1]]
        b = [Fraction(1, 10**12), 2]
        for solver in self.SOLVERS:
            result = solver(A, b)
            self.assertEqual(result.status, "unique")
            self.assertEqual(result.solution, [Fraction(1), Fraction(2)])


if __name__ == "__main__":
    unittest.main()
