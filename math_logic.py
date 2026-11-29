"""Question generation and scoring for the addition practice app."""

from dataclasses import dataclass
from random import Random


QUESTION_COUNT = 10
MAX_SUM = 10


@dataclass(frozen=True)
class Question:
    left: int
    right: int
    choices: tuple[int, int, int]

    @property
    def answer(self) -> int:
        return self.left + self.right


def make_questions(rng: Random | None = None) -> list[Question]:
    """Return ten distinct, positive-addend questions with sums at most ten."""
    rng = rng or Random()
    pairs = [
        (left, right)
        for left in range(1, MAX_SUM)
        for right in range(left, MAX_SUM)
        if left + right <= MAX_SUM
    ]
    selected = rng.sample(pairs, QUESTION_COUNT)
    questions = []
    for left, right in selected:
        if rng.choice((True, False)):
            left, right = right, left
        answer = left + right
        nearby = sorted(
            (number for number in range(1, MAX_SUM + 1) if number != answer),
            key=lambda number: (abs(number - answer), rng.random()),
        )
        choices = [answer, *rng.sample(nearby[:4], 2)]
        rng.shuffle(choices)
        questions.append(Question(left, right, tuple(choices)))
    return questions


class PracticeSession:
    def __init__(self, rng: Random | None = None) -> None:
        self.questions = make_questions(rng)
        self.index = 0
        self.correct_count = 0
        self.answered = False

    @property
    def current(self) -> Question:
        return self.questions[self.index]

    @property
    def is_last(self) -> bool:
        return self.index == len(self.questions) - 1

    def answer(self, choice: int) -> bool:
        if self.answered:
            raise ValueError("This question was already answered")
        if choice not in self.current.choices:
            raise ValueError("Choice is not available for this question")
        self.answered = True
        correct = choice == self.current.answer
        if correct:
            self.correct_count += 1
        return correct

    def next_question(self) -> bool:
        """Advance after an answer. Return False after the final question."""
        if not self.answered:
            raise ValueError("Answer the current question first")
        if self.is_last:
            return False
        self.index += 1
        self.answered = False
        return True
