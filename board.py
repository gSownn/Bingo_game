import random
from dataclasses import dataclass
from settings import ROWS, COLS, TOTAL_NUMBERS


def build_all_lines():
    lines = []
    for r in range(ROWS):
        lines.append([(r, c) for c in range(COLS)])
    for c in range(COLS):
        lines.append([(r, c) for r in range(ROWS)])
    lines.append([(i, i) for i in range(ROWS)])
    lines.append([(i, COLS - 1 - i) for i in range(ROWS)])
    return lines


LINES = build_all_lines()


@dataclass
class Board:
    numbers: list
    marked: list

    @staticmethod
    def random_board():
        nums = list(range(1, TOTAL_NUMBERS + 1))
        random.shuffle(nums)
        grid = []
        index = 0
        for _ in range(ROWS):
            row = []
            for _ in range(COLS):
                row.append(nums[index])
                index += 1
            grid.append(row)

        marked = [[False for _ in range(COLS)] for _ in range(ROWS)]
        return Board(grid, marked)

    def mark_number(self, number: int):
        """Đánh dấu số trên bảng. Trả về (r, c) nếu tìm thấy, ngược lại None."""
        for r in range(ROWS):
            for c in range(COLS):
                if self.numbers[r][c] == number:
                    self.marked[r][c] = True
                    return (r, c)
        return None

    def get_position(self, number: int):
        for r in range(ROWS):
            for c in range(COLS):
                if self.numbers[r][c] == number:
                    return r, c
        return None

    def is_marked(self, r: int, c: int) -> bool:
        return self.marked[r][c]

    def count_completed_lines(self):
        total = 0
        completed_line_indexes = []
        for idx, line in enumerate(LINES):
            if all(self.marked[r][c] for r, c in line):
                total += 1
                completed_line_indexes.append(idx)
        return total, completed_line_indexes

    def get_cells_from_line_indexes(self, line_indexes):
        cells = set()
        for idx in line_indexes:
            for cell in LINES[idx]:
                cells.add(cell)
        return cells

    def get_unmarked_numbers(self):
        result = []
        for r in range(ROWS):
            for c in range(COLS):
                if not self.marked[r][c]:
                    result.append(self.numbers[r][c])
        return result

    def clone_marked_with_extra_number(self, number: int):
        temp_marked = [row[:] for row in self.marked]
        pos = self.get_position(number)
        if pos is not None:
            r, c = pos
            temp_marked[r][c] = True
        return temp_marked
