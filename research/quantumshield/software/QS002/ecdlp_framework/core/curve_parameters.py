
from dataclasses import dataclass
import json
from pathlib import Path

@dataclass
class CurveConfig:
    name: str
    p: int
    a: int
    b: int
    gx: int
    gy: int
    order: int
    reference_private_key: int

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))

        def number(v):
            return int(v, 0) if isinstance(v, str) else int(v)

        return cls(
            data["name"],
            number(data["p"]),
            number(data["a"]),
            number(data["b"]),
            number(data["gx"]),
            number(data["gy"]),
            number(data["order"]),
            number(data["reference_private_key"])
        )

    @property
    def generator(self):
        return (self.gx, self.gy)
