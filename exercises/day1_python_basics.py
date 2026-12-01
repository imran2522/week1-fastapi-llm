"""Day 1: Python for TypeScript developers. Complete each TODO, then run this file."""

# 1. List comprehension (like .map/.filter)
nums = [1, 2, 3, 4, 5, 6]
# TODO: squares of the even numbers only
squares_of_evens = [n**2 for n in nums if n % 2 == 0]

# 2. Dict comprehension (like Object.fromEntries)
words = ["token", "context", "embedding"]
# TODO: {word: len(word)}
lengths = {word: len(word) for word in words}

# 3. f-strings and unpacking
name, role = "Imran", "Principal Engineer"
# TODO: "Imran is a Principal Engineer" using an f-string
sentence = ""f"{name} is a {role}"


# 4. Class with __init__ and a method
class Counter:
    # TODO: store a count, add increment() and value()
    def __init__(self):
        self._count = 0

    def increment(self):
        self._count += 1

    def value(self):
        return self._count


if __name__ == "__main__":
    assert squares_of_evens == [4, 16, 36], squares_of_evens
    assert lengths == {"token": 5, "context": 7, "embedding": 9}, lengths
    assert sentence == "Imran is a Principal Engineer", sentence
    c = Counter()
    c.increment()
    c.increment()
    assert c.value() == 2
    print("Day 1 done")
