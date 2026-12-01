"""Cohort rule, fixed before the seal. Development slice: ids that are multiples of 30. Evaluation cohort: 100 ids drawn
with random.Random(2604) from the other 290, sorted."""
import random

DEV = tuple(range(0, 300, 30))
SEED = 2604
SIZE = 100


def evaluation_ids():
    rest = sorted(set(range(300)) - set(DEV))
    return sorted(random.Random(SEED).sample(rest, SIZE))
