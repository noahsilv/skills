import unittest
from run import run


class Closing(unittest.TestCase):
    def test_exceptions(self):
        self.assertEqual(run()["review_items"], ["term/leverage", "certificate", "evidence/opinion"])

    def test_ignore_looser_draft(self):
        self.assertIn("ratio", run(debt="325")["review_items"])

    def test_matched(self):
        self.assertEqual(run("3", "2030-06-01", "300", "3")["review_items"], [])
