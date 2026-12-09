import unittest
from todo import add, done


class TodoTest(unittest.TestCase):
    def test_add(self):
        items = []
        add(items, "buy milk")
        self.assertEqual(items, [{"text": "buy milk", "done": False}])

    def test_done_is_one_based(self):
        items = []
        add(items, "a")
        add(items, "b")
        done(items, 1)
        self.assertTrue(items[0]["done"])


if __name__ == "__main__":
    unittest.main()
