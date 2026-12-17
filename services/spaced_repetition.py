"""Алгоритми такрори фосилавӣ (SM-2, шакли соддакардашуда)."""


def review(ease: float, interval: int, reps: int, quality: int):
    """quality: 1 = намедонистам, 3 = душвор буд, 5 = донистам.
    Бармегардонад: (ease нав, interval нав бо рӯз, reps нав)."""
    if quality < 3:
        reps = 0
        interval = 1
    else:
        if reps == 0:
            interval = 1
        elif reps == 1:
            interval = 3
        else:
            interval = max(1, round(interval * ease))
        reps += 1
    d = 5 - quality
    ease = max(1.3, ease + (0.1 - d * (0.08 + d * 0.02)))
    return ease, interval, reps
