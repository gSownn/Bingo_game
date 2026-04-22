import pygame
from board import Board
from ai import AIPlayer
from settings import ROWS, COLS, WIN_LINES_REQUIRED
from audio_manager import AudioManager


class GameManager:
    def __init__(self):
        self.audio = AudioManager()
        self.player_board = None
        self.ai_board = None
        self.ai_player = None

        self.called_numbers = set()
        self.history = []

        self.current_turn = None
        self.selected_cell = None

        self.difficulty = "easy"
        self.winner_text = ""
        self.winning_board_snapshot = None
        self.winning_line_cells = set()

        self.ai_wait_until = 0
        self.player_mark_times = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.ai_mark_times = [[0 for _ in range(COLS)] for _ in range(ROWS)]

    def start_new_game(self, difficulty="easy"):
        self.player_board = Board.random_board()
        self.ai_board = Board.random_board()
        self.ai_player = AIPlayer(difficulty)

        self.called_numbers = set()
        self.history = []

        self.current_turn = None
        self.selected_cell = None

        self.difficulty = difficulty
        self.winner_text = ""
        self.winning_board_snapshot = None
        self.winning_line_cells = set()

        self.ai_wait_until = 0
        self.player_mark_times = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.ai_mark_times = [[0 for _ in range(COLS)] for _ in range(ROWS)]

    def set_selected_cell(self, row, col):
        if self.player_board is None:
            return
        number = self.player_board.numbers[row][col]
        if number not in self.called_numbers:
            self.selected_cell = (row, col)

    def confirm_player_move(self):
        if self.selected_cell is None:
            return None

        row, col = self.selected_cell
        chosen_number = self.player_board.numbers[row][col]
        self.selected_cell = None

        finished = self.apply_called_number(chosen_number)
        if finished:
            return "win"

        self.current_turn = "ai"
        return "continue"

    def do_ai_move(self):
        """
        Cho AI đi 1 lượt.
        Trả về:
        - "continue" nếu game tiếp tục
        - "win" nếu AI thắng
        - None nếu không còn nước đi
        """
        if self.ai_player is None or self.ai_board is None:
            return None

        ai_choice = self.ai_player.choose_number(
            self.ai_board,
            self.called_numbers,
            opponent_visible_marked=self.player_board.marked,
            opponent_completed_lines=self.get_player_completed_lines(),
        )

        if ai_choice is None:
            self.current_turn = "player"
            return None

        finished = self.apply_called_number(ai_choice)
        if finished:
            return "win"

        self.current_turn = "player"
        return "continue"

    def apply_called_number(self, number):
        self.audio.play_sfx("mark")
        self.called_numbers.add(number)
        self.history.append(number)
        now = pygame.time.get_ticks()

        player_pos = self.player_board.mark_number(number)
        ai_pos = self.ai_board.mark_number(number)

        if player_pos is not None:
            pr, pc = player_pos
            self.player_mark_times[pr][pc] = now
        if ai_pos is not None:
            ar, ac = ai_pos
            self.ai_mark_times[ar][ac] = now

        player_lines, player_line_indexes = self.player_board.count_completed_lines()
        ai_lines, ai_line_indexes = self.ai_board.count_completed_lines()

        if player_lines >= WIN_LINES_REQUIRED:
            self.winner_text = "Người chơi 1 thắng"
            self.winning_board_snapshot = self.player_board
            self.winning_line_cells = self.player_board.get_cells_from_line_indexes(
                player_line_indexes[:WIN_LINES_REQUIRED]
            )
            return True

        if ai_lines >= WIN_LINES_REQUIRED:
            self.winner_text = "Người chơi 2 thắng"
            self.winning_board_snapshot = self.ai_board
            self.winning_line_cells = self.ai_board.get_cells_from_line_indexes(
                ai_line_indexes[:WIN_LINES_REQUIRED]
            )
            return True

        return False

    def get_player_completed_lines(self):
        if self.player_board is None:
            return 0
        total, _ = self.player_board.count_completed_lines()
        return total

    def get_ai_completed_lines(self):
        if self.ai_board is None:
            return 0
        total, _ = self.ai_board.count_completed_lines()
        return total

    def get_recent_history(self, limit=5):
        return self.history[-limit:]
