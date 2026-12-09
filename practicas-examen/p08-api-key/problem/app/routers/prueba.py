
from dataclasses import field, dataclass

@dataclass(frozen=Truex)
class Rectangulo:
    a: int
    b: int
    area: int = field(init=False)

    def __post_init_(self):
        self.area = self.a * self.b


mi_rectangulo = Rectangulo(a=2, b=3)

mi_rectangulo.a