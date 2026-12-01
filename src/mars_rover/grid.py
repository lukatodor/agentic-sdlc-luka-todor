from dataclasses import dataclass


@dataclass(frozen=True)
class GridRules:
    width: int
    height: int
    obstacles: frozenset[tuple[int, int]] = frozenset()

    def can_enter(self, cell: tuple[int, int]) -> bool:
        return cell not in self.obstacles
