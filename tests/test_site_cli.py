from __future__ import annotations

import unittest
from unittest import mock

import statusui

from delay_site import render
from delay_site.__main__ import main


class TestBudget(unittest.TestCase):
    def exit_code(self, initial, *argv):
        with mock.patch.object(render, "build", return_value=(initial, "")), mock.patch("builtins.print"):
            return main(argv)

    def test_only_a_pr_check_fails_over_the_budget(self):
        over = statusui.INITIAL_BUDGET + 1
        self.assertEqual(self.exit_code(over), 0)
        self.assertEqual(self.exit_code(over, "--fail-over-budget"), 1)
        self.assertEqual(self.exit_code(statusui.INITIAL_BUDGET, "--fail-over-budget"), 0)


if __name__ == "__main__":
    unittest.main()
