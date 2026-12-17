from dataclasses import dataclass


@dataclass(frozen=True)
class Spec:
    name: str
    kind: str
    size: tuple[float, float, float]
    symmetric: bool = False
    grade: str = "std"
