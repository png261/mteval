def classify(x):
    if x > 0:
        s = "pos"
    else:
        s = "nonpos"
    total = 0
    for i in range(abs(x)):
        total += i
    return s, total


def helper(y):
    return y * 2


def never_called():
    return 42
