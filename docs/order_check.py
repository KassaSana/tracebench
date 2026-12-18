"""TraceBench sample regression for HumanEval/26. Run with Python 3.10+."""


def check_order(candidate):
    """Add this check alongside the three original assertions."""
    for values in ([2, 0], [2, 1, 0, 1]):
        result = candidate(values.copy())
        if result != [2, 0]:
            raise AssertionError(f"{values} expected [2, 0], got {result!r}")


def main():
    from collections import Counter

    def by_count(xs):
        return [x for x in xs if xs.count(x) == 1]

    def by_frequency(xs):
        counts = Counter(xs)
        return [x for x in xs if counts[x] == 1]

    def sorts_survivors(xs):
        return sorted(by_frequency(xs))

    for control in (by_count, by_frequency):
        check_order(control)
        print("Accepted", control.__name__)
    try:
        check_order(sorts_survivors)
    except AssertionError as error:
        print("Rejected sorts_survivors as expected.", error)
    else:
        raise AssertionError("Missed the ordering error")


if __name__ == "__main__":
    main()
