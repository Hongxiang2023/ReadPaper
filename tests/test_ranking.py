import unittest

from paper_radar.models import Paper
from paper_radar.ranking import rank


def paper(title: str, abstract: str = "") -> Paper:
    return Paper("id", "", title, abstract, (), "Journal", "2026-01-01", "")


class RankingTests(unittest.TestCase):
    def test_title_is_weighted_more_than_abstract(self):
        result = rank(paper("A large language model study"), ("large language model",))
        self.assertEqual(result.score, 3)

    def test_abstract_match(self):
        result = rank(paper("A study", "We use machine learning."), ("machine learning",))
        self.assertEqual(result.score, 1)

    def test_multiple_topics_get_bonus(self):
        result = rank(
            paper("Machine learning for proteins", "An artificial intelligence method"),
            ("machine learning", "artificial intelligence"),
        )
        self.assertEqual(result.score, 5)

    def test_exclusion_wins(self):
        result = rank(
            paper("Correction: machine learning"),
            ("machine learning",),
            ("correction",),
        )
        self.assertEqual(result.score, -100)

    def test_phrase_does_not_match_inside_word(self):
        result = rank(paper("Explainable"), ("AI",))
        self.assertEqual(result.score, 0)


if __name__ == "__main__":
    unittest.main()
