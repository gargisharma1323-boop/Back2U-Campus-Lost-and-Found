import unittest
from back2u import description_similarity, calculate_match_score

class Back2UTests(unittest.TestCase):
    def setUp(self):
        self.lost = {
            "item_name": "Calculus book",
            "category": "Stationery",
            "location": "Central Library",
            "description": "yellow cover calculus textbook",
        }
        self.found = {
            "item_name": "Calculus book",
            "category": "Stationery",
            "location": "Central Library",
            "description": "yellow cover calculus book",
        }

    def test_similarity_identical(self):
        self.assertEqual(description_similarity("blue bottle", "blue bottle"), 1.0)

    def test_similarity_empty(self):
        self.assertEqual(description_similarity("", "blue bottle"), 0)

    def test_match_score_exact_fields(self):
        self.assertGreaterEqual(calculate_match_score(self.lost, self.found), 85)

    def test_match_score_range(self):
        self.assertLessEqual(calculate_match_score(self.lost, self.found), 100)

if __name__ == "__main__":
    unittest.main()
