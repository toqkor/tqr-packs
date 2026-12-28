from typing import Literal


def foo(role: str) -> str:
    return role


def bar(new_role: Literal["admin", "member", "guest"]) -> str:
    return str(new_role)


def grant(role: Literal["admin", "member", "guest"]) -> Literal["admin", "member", "guest"]:
    return role


print(grant("guest"))
