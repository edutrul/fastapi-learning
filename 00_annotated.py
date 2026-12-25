from typing import Annotated, get_type_hints


def birthday(age: Annotated[int, "in years"]):
    return age + 1


# 1. Python ignores the note: age is just an int
print(birthday(30))  # 31

# 2. But anyone can read the note
hints = get_type_hints(birthday, include_extras=True)
print(hints["age"].__metadata__)  # ('in years',)