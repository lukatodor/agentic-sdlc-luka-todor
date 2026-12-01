from dataclasses import dataclass


@dataclass(frozen=True)
class GridRules:
    width: int
    height: int
    obstacles: frozenset[tuple[int, int]] = frozenset()

    def can_enter(self, cell: tuple[int, int]) -> bool:
        x, y = cell
        inside_map = 0 <= x < self.width and 0 <= y < self.height
        return inside_map and cell not in self.obstacles
