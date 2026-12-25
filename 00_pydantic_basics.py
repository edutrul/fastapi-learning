from pydantic import BaseModel, Field, ValidationError


class Doc(BaseModel):
    title: str = Field(min_length=3)
    published: bool = False


# 1. dict -> object (validates and converts)
data = {"title": "Hello", "published": "yes"}
doc = Doc.model_validate(data)

print("type(Doc.__pydantic_validator__) ...: ", type(Doc.__pydantic_validator__))
# from pprint import pprint
# pprint(Doc.__pydantic_core_schema__)
#
# print(type(Doc.__pydantic_serializer__))
#
# print(Doc.__pydantic_validator__)
# print(Doc.__pydantic_serializer__)
#
# validator = Doc.__pydantic_validator__
# serializer = Doc.__pydantic_serializer__
#
# doc = validator.validate_python({
#     "title": "Hello",
#     "published": "yes"
# })
#
# print(doc)
# print(serializer.to_python(doc))
# print(serializer.to_json(doc))
#
#
# print("dict", data)
# print("doc", doc)
# print("doc.title", doc.title)
# print()
print("1. dict -> object")
print(f"{type(data)=}")
print(f"{type(doc)=}")
print(f"{doc.title=}")
print(f"{doc.published=}")  # "yes" became True
print()

# pprint(Doc.model_json_schema())
# pprint(Doc.__pydantic_core_schema__)

# 2. JSON text -> object (similar to what happens with a request body)
doc_from_json = Doc.model_validate_json('{"title": "From JSON"}')

print("2. JSON text -> object")
print(f"{doc_from_json=}")  # published got its default
print(type(doc_from_json))
print()

# 3. object -> dict and JSON text (serialize)
print("3. object -> dict / JSON text")
print(f"{doc.model_dump()=}")
print(f"{doc.model_dump_json()=}")
print()

# 4. Bad data: FastAPI turns this error into a 422
print("4. Bad data")
try:
    doc_from_dict = Doc.model_validate({"title": "Hi", "published": "This_should_be_just_true_or_false"})
    print("  it was validated all fine yay")
    print(" ", type(doc_from_dict))
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], "->", problem["msg"])
