"""Errors that every module can use. They know nothing about HTTP: main.py does that."""


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass
