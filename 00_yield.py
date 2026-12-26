"""What does `yield` do? It PAUSES a function. Later, the function continues from there."""

from contextlib import contextmanager


# 0. count() does not give you a number: it gives you a generator,
# like a ticket machine. next() takes one ticket.
def count():
    yield 1
    yield 2
    yield 3


# Each count() creates a NEW machine, so we always get the first ticket
print(next(count()))  # 1
print(next(count()))  # 1
print(next(count()))  # 1

# The solution: save one machine and keep using it
print()
machine = count()  # one machine

print(next(machine))  # 1
print(next(machine))  # 2
print(next(machine))  # 3
# print(next(machine))  # StopIteration error: no tickets left

# A for loop calls next() for you, until there are no more
print("New iteration now with for loop. Behind scenes runs next()")
for number in count():
    print(number)  # 1, 2, 3
print()


# 1. yield is a pause
def make_coffee():
    print("  before: boil the water")
    yield "coffee"  # gives you the coffee and stops here
    print("  after: wash the cup")


print("1. A pause")
maker = make_coffee()  # nothing runs yet!
print("you get:", next(maker))  # runs until yield
print("you drink it...")  # make_coffee is paused while we are here
next(maker, None)  # continues after yield
print()


# 2. @contextmanager does the two next() for you, using `with`
# enter the block = run until yield, exit the block = run the rest
@contextmanager
def coffee_shop():
    print("  before: open the shop")
    yield "coffee"
    print("  after: close the shop")


print("2. With `with`")
with coffee_shop() as drink:  # runs the before. drink is the value that yield gave
    print("you drink the", drink)
# when the `with` block ends, it runs the after
print()


# 3. try/finally: the after runs even if there is an error
@contextmanager
def safe_shop():
    print("  before: open the shop")
    try:
        yield "coffee"
    finally:
        print("  after: close the shop, always")


print("3. With an error")
try:
    with safe_shop() as drink:
        raise ValueError(f"I spilled the {drink}!")
except ValueError as error:
    print("error:", error)
print()


# 4. This is what FastAPI does with your lifespan (it uses the async version)
@contextmanager
def lifespan():
    print("  before: START, load the model")
    yield
    print("  after: STOP, clean up")


print("4. A tiny server")
with lifespan():
    for number in range(1, 4):
        print("answering request", number)
