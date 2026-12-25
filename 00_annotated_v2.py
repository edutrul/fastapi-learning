from typing import Annotated, get_type_hints


def check(function, value):
    hints = get_type_hints(function, include_extras=True)
    maximum = hints["age"].__metadata__[0]  # read the note
    if value > maximum:
        return f"Error: {value} is more than {maximum}"
    return function(value)


def birthday(age: Annotated[int, 120]):  # the note is now a maximum
    return age + 1


print(check(birthday, 30))   # 31
print(check(birthday, 500))  # Error: 500 is more than 120
print(birthday(500))         # 501: nobody read the note!