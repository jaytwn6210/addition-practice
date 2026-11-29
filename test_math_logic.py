"""Behavior checks for question generation and a complete practice session."""

import unittest
from random import Random

from math_logic import MAX_SUM, QUESTION_COUNT, PracticeSession, make_questions


class MathLogicTests(unittest.TestCase):
    def test_generated_questions_have_valid_distinct_choices(self) -> None:
        for seed in range(100):
            questions = make_questions(Random(seed))
            self.assertEqual(len(questions), QUESTION_COUNT)
            self.assertEqual(
                len({tuple(sorted((q.left, q.right))) for q in questions}),
                QUESTION_COUNT,
            )
            for question in questions:
                self.assertGreaterEqual(question.left, 1)
                self.assertGreaterEqual(question.right, 1)
                self.assertLessEqual(question.answer, MAX_SUM)
                self.assertEqual(len(set(question.choices)), 3)
                self.assertIn(question.answer, question.choices)
                self.assertTrue(all(1 <= choice <= MAX_SUM for choice in question.choices))

    def test_session_scores_once_and_stops_after_ten_questions(self) -> None:
        session = PracticeSession(Random(12))
        with self.assertRaises(ValueError):
            session.next_question()
        for number in range(QUESTION_COUNT):
            self.assertTrue(session.answer(session.current.answer))
            with self.assertRaises(ValueError):
                session.answer(session.current.answer)
            self.assertEqual(session.next_question(), number < QUESTION_COUNT - 1)
        self.assertEqual(session.correct_count, QUESTION_COUNT)
        self.assertTrue(session.is_last)

    def test_wrong_answer_does_not_score(self) -> None:
        session = PracticeSession(Random(3))
        wrong = next(choice for choice in session.current.choices if choice != session.current.answer)
        self.assertFalse(session.answer(wrong))
        self.assertEqual(session.correct_count, 0)


if __name__ == "__main__":
    unittest.main()
