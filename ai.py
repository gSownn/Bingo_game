# ai.py

import random
from board import LINES


class AIPlayer:
    def __init__(self, level: str = "easy"):
        self.level = level

    def choose_number(
        self,
        board,
        called_numbers: set[int],
        opponent_visible_marked=None,
        opponent_completed_lines=0,
    ):
        """
        board: bảng của AI
        called_numbers: tập số đã được gọi
        opponent_visible_marked:
            ma trận 5x5 bool thể hiện các ô đã lộ/đã đánh dấu của đối thủ
            None nếu không dùng
        opponent_completed_lines:
            số line đối thủ đã hoàn thành
        """
        available = self._get_available_numbers(board, called_numbers)
        if not available:
            return None

        if self.level == "easy":
            return self._choose_easy(board, available)

        if self.level == "medium":
            return self._choose_medium(board, available)

        if self.level == "hard":
            return self._choose_hard(
                board,
                available,
                opponent_visible_marked,
                opponent_completed_lines,
            )

        return random.choice(available)

    # =========================================================
    # EASY
    # Random + ưu tiên hoàn thành line
    # =========================================================
    def _choose_easy(self, board, available):
        finisher_moves = []

        for number in available:
            score_data = self._analyze_own_move(board, number)
            if score_data["completed_lines_after"] > score_data["completed_lines_before"]:
                finisher_moves.append(number)

        # 70% chọn nước hoàn thành line nếu có
        if finisher_moves and random.random() < 0.7:
            return random.choice(finisher_moves)

        # còn lại random có lệch nhẹ theo điểm
        scored = []
        for number in available:
            s = self._basic_own_score(board, number)
            s += random.randint(-10, 10)
            scored.append((s, number))

        scored.sort(reverse=True, key=lambda x: x[0])

        # đôi khi lấy best, đôi khi random trong top vài nước
        if random.random() < 0.5:
            return scored[0][1]

        top_k = min(5, len(scored))
        return random.choice([num for _, num in scored[:top_k]])

    # =========================================================
    # MEDIUM
    # Heuristic theo bảng của AI
    # =========================================================
    def _choose_medium(self, board, available):
        best_num = None
        best_score = -10**9

        for number in available:
            score = self._medium_score(board, number)
            if score > best_score:
                best_score = score
                best_num = number

        return best_num

    # =========================================================
    # HARD
    # Heuristic nâng cao:
    # - tối ưu bảng mình
    # - đọc thế trận từ bảng đối thủ đã lộ
    # - phản ứng theo số line đối thủ
    # =========================================================
    def _choose_hard(self, board, available, opponent_visible_marked, opponent_completed_lines):
        best_num = None
        best_score = -10**9

        for number in available:
            own_score = self._hard_own_score(board, number)

            risk_penalty = 0
            pressure_bonus = 0

            # Nếu có thông tin ô đã lộ của đối thủ thì đọc hình thế
            if opponent_visible_marked is not None:
                risk_penalty = self._opponent_risk_penalty(opponent_visible_marked)

            # Nếu đối thủ đã gần thắng -> tăng ưu tiên nước mạnh cho mình
            if opponent_completed_lines >= 4:
                pressure_bonus += 220
            elif opponent_completed_lines == 3:
                pressure_bonus += 100
            elif opponent_completed_lines == 2:
                pressure_bonus += 40

            # Ở hard, "phòng thủ" không phải chặn đúng số,
            # mà là tăng tốc khi đối thủ đang nguy hiểm
            total_score = own_score + pressure_bonus - risk_penalty

            if total_score > best_score:
                best_score = total_score
                best_num = number

        return best_num

    # =========================================================
    # SHARED HELPERS
    # =========================================================
    def _get_available_numbers(self, board, called_numbers: set[int]):
        available = []
        for row in board.numbers:
            for number in row:
                if number not in called_numbers:
                    available.append(number)
        return available

    def _simulate_mark(self, board, number):
        return board.clone_marked_with_extra_number(number)

    def _count_completed_lines(self, marked):
        total = 0
        for line in LINES:
            if all(marked[r][c] for r, c in line):
                total += 1
        return total

    def _count_lines_with_exact_count(self, marked, target_count):
        total = 0
        for line in LINES:
            cnt = sum(marked[r][c] for r, c in line)
            if cnt == target_count:
                total += 1
        return total

    def _count_intersections(self, row, col):
        intersections = 0
        for line in LINES:
            if (row, col) in line:
                intersections += 1
        return intersections

    def _analyze_own_move(self, board, number):
        before_completed = self._count_completed_lines(board.marked)
        temp_marked = self._simulate_mark(board, number)
        after_completed = self._count_completed_lines(temp_marked)

        exact_4 = self._count_lines_with_exact_count(temp_marked, 4)
        exact_3 = self._count_lines_with_exact_count(temp_marked, 3)
        exact_2 = self._count_lines_with_exact_count(temp_marked, 2)

        pos = board.get_position(number)
        intersections = 0
        center_bonus = 0

        if pos is not None:
            r, c = pos
            intersections = self._count_intersections(r, c)
            if (r, c) == (2, 2):
                center_bonus = 1

        return {
            "completed_lines_before": before_completed,
            "completed_lines_after": after_completed,
            "new_completed_lines": after_completed - before_completed,
            "exact_4": exact_4,
            "exact_3": exact_3,
            "exact_2": exact_2,
            "intersections": intersections,
            "center_bonus": center_bonus,
        }

    # =========================================================
    # EASY SCORE
    # =========================================================
    def _basic_own_score(self, board, number):
        info = self._analyze_own_move(board, number)

        score = 0
        score += info["new_completed_lines"] * 120
        score += info["exact_4"] * 18
        score += info["exact_3"] * 7
        score += info["intersections"] * 3
        score += info["center_bonus"] * 8
        return score

    # =========================================================
    # MEDIUM SCORE
    # =========================================================
    def _medium_score(self, board, number):
        info = self._analyze_own_move(board, number)

        score = 0
        score += info["new_completed_lines"] * 350
        score += info["exact_4"] * 45
        score += info["exact_3"] * 15
        score += info["exact_2"] * 4

        # thưởng ô giao nhiều line
        score += info["intersections"] * 6

        # thưởng trung tâm
        score += info["center_bonus"] * 18

        # thưởng nếu cùng lúc mở nhiều hướng
        if info["exact_4"] >= 2:
            score += 40
        if info["exact_3"] >= 3:
            score += 20

        return score

    # =========================================================
    # HARD SCORE - ATTACK
    # =========================================================
    def _hard_own_score(self, board, number):
        info = self._analyze_own_move(board, number)

        score = 0

        # ưu tiên thắng ngay
        score += info["new_completed_lines"] * 800

        # tạo 4/5 là cực mạnh
        score += info["exact_4"] * 110

        # tạo 3/5 có giá trị
        score += info["exact_3"] * 32

        # tạo 2/5 nhẹ
        score += info["exact_2"] * 6

        # ô giao nhiều line
        score += info["intersections"] * 10

        # ô trung tâm
        score += info["center_bonus"] * 30

        # combo: 1 nước mở nhiều hướng thắng
        if info["exact_4"] >= 2:
            score += 80
        if info["exact_4"] >= 3:
            score += 120

        if info["exact_3"] >= 3:
            score += 35

        return score

    # =========================================================
    # HARD SCORE - DEFENSE FROM REVEALED OPPONENT BOARD
    # =========================================================
    def _opponent_risk_penalty(self, opponent_visible_marked):
        """
        Không biết số nào sẽ giúp đối thủ,
        nhưng có thể đọc mức nguy hiểm từ các ô đã lộ.
        """
        penalty = 0

        line4 = 0
        line3 = 0
        line2 = 0

        for line in LINES:
            cnt = sum(opponent_visible_marked[r][c] for r, c in line)

            if cnt == 4:
                line4 += 1
            elif cnt == 3:
                line3 += 1
            elif cnt == 2:
                line2 += 1

        penalty += line4 * 120
        penalty += line3 * 30
        penalty += line2 * 8

        # Nếu đối thủ lộ ra nhiều hướng mạnh cùng lúc -> nguy hiểm hơn
        if line4 >= 2:
            penalty += 80
        if line3 >= 3:
            penalty += 35

        return penalty