"""What does Pydantic do with fields that are not in the model? You choose with `extra`."""

from pydantic import BaseModel, ConfigDict, ValidationError

# "colour" is not in the models below
data = {"title": "Hello", "colour": "red"}


# 1. ignore: the default. Extra fields disappear silently.
class DocIgnore(BaseModel):
    title: str


print("1. ignore")
print(DocIgnore.model_validate(data))
print()


# 2. forbid: extra fields are an error. In FastAPI this is a 422.
class DocForbid(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str


print("2. forbid")
try:
    DocForbid.model_validate(data)
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], "->", problem["msg"])
print()


# 3. allow: extra fields are kept, but nobody checks their type.
class DocAllow(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str


print("3. allow")
doc = DocAllow.model_validate(data)
print(doc)
print(f"{doc.model_extra=}")  # only the extra ones
print()


# 4. Why forbid is useful: it catches typos in optional fields.
class Settings(BaseModel):
    published: bool = False


class StrictSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    published: bool = False


typo = {"publishd": True}  # the "e" is missing

print("4. A typo")
print("ignore:", Settings.model_validate(typo))  # published=False and no warning!
try:
    StrictSettings.model_validate(typo)
except ValidationError as error:
    print("forbid:", error.errors()[0]["loc"], "->", error.errors()[0]["msg"])
