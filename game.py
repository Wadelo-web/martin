from collections import deque
from enum import Enum
import random
import tkinter as tk
from typing import List, Optional, Tuple

Position = Tuple[int, int]

# --- Game Configuration ---
GRID_COLS = 24
GRID_ROWS = 20
CELL_SIZE = 24
INITIAL_LENGTH = 2
BASE_SPEED = 2        # moves per second at Level 1
MAX_SPEED = 18
INPUT_BUFFER_SIZE = 2

# --- Theme Colors ---
BG_DARK = "#0D1117"
PANEL_BG = "#141B24"
GRID_LINE = "#1A2330"
BORDER_COLOR = "#35D07F"
SNAKE_HEAD = "#54FF9F"
SNAKE_BODY = "#2849B4"
APPLE_GREEN = "#39FF14"
APPLE_POISON = "#B026FF"
TEXT_WHITE = "#F0F6FC"
TEXT_MUTED = "#8B949E"
GOLD_TEXT = "#F1C40F"
DANGER_RED = "#FF4D4D"


class Direction(Enum):
    """The four directions the snake can move in, as (dx, dy) steps."""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def dx(self) -> int:
        return self.value[0]

    @property
    def dy(self) -> int:
        return self.value[1]

    def is_opposite(self, other: "Direction") -> bool:
        return self.dx == -other.dx and self.dy == -other.dy


class Snake:
    """Snake made of grid cells. body[0] is always the head."""

    def __init__(self, head: Position, length: int, direction: Direction) -> None:
        if length < 1:
            raise ValueError("The snake needs at least one segment.")
        self.direction = direction
        # Body trails behind the head, opposite to the moving direction
        head_x, head_y = head
        self.body: List[Position] = [
            (head_x - direction.dx * i, head_y - direction.dy * i)
            for i in range(length)
        ]
        self._pending_growth = 0
        self._direction_queue: deque[Direction] = deque()

    @property
    def head(self) -> Position:
        return self.body[0]

    def __len__(self) -> int:
        return len(self.body)

    def change_direction(self, new_direction: Direction) -> bool:
        """Queue a turn if it doesn't reverse into the snake itself."""
        if len(self._direction_queue) >= INPUT_BUFFER_SIZE:
            return False
        reference = (
            self._direction_queue[-1]
            if self._direction_queue
            else self.direction
        )
        if new_direction == reference or new_direction.is_opposite(reference):
            return False
        self._direction_queue.append(new_direction)
        return True

    def next_head(self) -> Position:
        """Where the head will be after the next move."""
        direction = (
            self._direction_queue[0]
            if self._direction_queue
            else self.direction
        )
        head_x, head_y = self.head
        return (head_x + direction.dx, head_y + direction.dy)

    def move(self) -> None:
        """Insert a new head at index 0 and pop the tail unless growing."""
        new_head = self.next_head()
        if self._direction_queue:
            self.direction = self._direction_queue.popleft()

        self.body.insert(0, new_head)

        if self._pending_growth > 0:
            self._pending_growth -= 1  # Keep the tail so the snake grows
        else:
            self.body.pop()

    def grow(self, segments: int = 1) -> None:
        self._pending_growth += segments

    def hits_self(self) -> bool:
        return self.head in self.body[1:]


class SnakeGameApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake Game - Poison Apple Edition")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        self.canvas_w = GRID_COLS * CELL_SIZE
        self.canvas_h = GRID_ROWS * CELL_SIZE

        self.high_score = 0
        self.score = 0
        self.level = 1
        self.speed = BASE_SPEED
        self.state = "MENU"  # MENU, PLAYING, PAUSED, GAME_OVER
        self.game_over_reason = ""
        self.after_id: Optional[str] = None

        self.snake: Optional[Snake] = None
        self.green_apple: Position = (0, 0)
        self.poison_apple: Position = (0, 0)

        self._build_ui()
        self._bind_keys()
        self.show_menu()

    def _build_ui(self) -> None:
        # Top HUD Bar
        self.hud = tk.Frame(self.root, bg=PANEL_BG, padx=16, pady=10)
        self.hud.pack(fill="x", padx=14, pady=(14, 8))

        self.score_label = tk.Label(
            self.hud,
            text="SCORE\n0",
            font=("Consolas", 13, "bold"),
            fg=SNAKE_HEAD,
            bg=PANEL_BG,
            justify="left",
        )
        self.score_label.pack(side="left")

        self.level_label = tk.Label(
            self.hud,
            text="LEVEL 1\nSPEED 7 / SEC",
            font=("Consolas", 12, "bold"),
            fg=GOLD_TEXT,
            bg=PANEL_BG,
            justify="center",
        )
        self.level_label.pack(side="left", expand=True)

        self.high_label = tk.Label(
            self.hud,
            text="HIGH SCORE\n0",
            font=("Consolas", 13, "bold"),
            fg=GOLD_TEXT,
            bg=PANEL_BG,
            justify="right",
        )
        self.high_label.pack(side="right")

        # Main Game Canvas
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_w,
            height=self.canvas_h,
            bg=BG_DARK,
            highlightthickness=2,
            highlightbackground=BORDER_COLOR,
        )
        self.canvas.pack(padx=14, pady=(0, 14))

    def _bind_keys(self) -> None:
        key_map = {
            "<Up>": Direction.UP,
            "<w>": Direction.UP,
            "<W>": Direction.UP,
            "<Down>": Direction.DOWN,
            "<s>": Direction.DOWN,
            "<S>": Direction.DOWN,
            "<Left>": Direction.LEFT,
            "<a>": Direction.LEFT,
            "<A>": Direction.LEFT,
            "<Right>": Direction.RIGHT,
            "<d>": Direction.RIGHT,
            "<D>": Direction.RIGHT,
        }
        for key, direction in key_map.items():
            self.root.bind(key, lambda e, d=direction: self._on_direction(d))

        self.root.bind("<space>", self._on_space)
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<r>", lambda e: self.start_game() if self.state == "GAME_OVER" else None)
        self.root.bind("<R>", lambda e: self.start_game() if self.state == "GAME_OVER" else None)
        self.root.bind("<m>", lambda e: self.show_menu() if self.state == "GAME_OVER" else None)
        self.root.bind("<M>", lambda e: self.show_menu() if self.state == "GAME_OVER" else None)
        self.root.bind("<q>", lambda e: self.root.destroy())
        self.root.bind("<Q>", lambda e: self.root.destroy())

    def _cancel_loop(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _draw_grid(self) -> None:
        self.canvas.delete("all")
        for col in range(0, self.canvas_w, CELL_SIZE):
            self.canvas.create_line(col, 0, col, self.canvas_h, fill=GRID_LINE)
        for row in range(0, self.canvas_h, CELL_SIZE):
            self.canvas.create_line(0, row, self.canvas_w, row, fill=GRID_LINE)

    def _update_hud(self) -> None:
        self.score_label.config(text=f"SCORE\n{self.score}")
        self.level_label.config(text=f"LEVEL {self.level}\nSPEED {self.speed} / SEC")
        self.high_label.config(text=f"HIGH SCORE\n{self.high_score}")

    def show_menu(self) -> None:
        self._cancel_loop()
        self.state = "MENU"
        self._draw_grid()
        cx = self.canvas_w // 2

        self.canvas.create_text(
            cx, 75, text="SNAKE GAME", font=("Consolas", 30, "bold"), fill=SNAKE_HEAD
        )
        self.canvas.create_text(
            cx, 112, text="POISON APPLE EDITION", font=("Consolas", 13, "bold"), fill=APPLE_POISON
        )
        self.canvas.create_text(
            cx,
            155,
            text="● +10 POINTS & GROW      ● POISON = GAME OVER",
            font=("Consolas", 11, "bold"),
            fill=TEXT_WHITE,
        )

        start_btn = tk.Button(
            self.root,
            text="START GAME",
            font=("Consolas", 13, "bold"),
            bg=SNAKE_BODY,
            fg=BG_DARK,
            activebackground=SNAKE_HEAD,
            width=18,
            bd=0,
            pady=8,
            command=self.start_game,
        )
        quit_btn = tk.Button(
            self.root,
            text="QUIT",
            font=("Consolas", 12, "bold"),
            bg=PANEL_BG,
            fg=TEXT_WHITE,
            activebackground="#232D3B",
            width=18,
            bd=0,
            pady=7,
            command=self.root.destroy,
        )

        self.canvas.create_window(cx, 225, window=start_btn)
        self.canvas.create_window(cx, 280, window=quit_btn)

        self.canvas.create_text(
            cx, 355, text=f"HIGH SCORE: {self.high_score}", font=("Consolas", 13, "bold"), fill=GOLD_TEXT
        )
        self.canvas.create_text(
            cx,
            415,
            text="ARROWS / WASD: move    SPACE: pause    ESC: menu",
            font=("Consolas", 10),
            fill=TEXT_MUTED,
        )

    def start_game(self) -> None:
        self._cancel_loop()
        self.score = 0
        self.level = 1
        self.speed = BASE_SPEED
        self.state = "PLAYING"

        start_pos = (GRID_COLS // 2, GRID_ROWS // 2)
        self.snake = Snake(start_pos, INITIAL_LENGTH, Direction.RIGHT)
        self.green_apple = self._random_free_cell()
        self.poison_apple = self._random_free_cell(exclude={self.green_apple})

        self._update_hud()
        self._render_game()
        self._schedule_tick()

    def _random_free_cell(self, exclude: Optional[set[Position]] = None) -> Position:
        occupied = set(self.snake.body) if self.snake else set()
        if exclude:
            occupied |= exclude
        free_cells = [
            (x, y)
            for x in range(GRID_COLS)
            for y in range(GRID_ROWS)
            if (x, y) not in occupied
        ]
        return random.choice(free_cells) if free_cells else (0, 0)

    def _on_direction(self, direction: Direction) -> None:
        if self.state == "PLAYING" and self.snake:
            self.snake.change_direction(direction)

    def _on_space(self, _event: tk.Event) -> None:
        if self.state == "PLAYING":
            self.state = "PAUSED"
            self._cancel_loop()
            self.canvas.create_text(
                self.canvas_w // 2,
                self.canvas_h // 2,
                text="PAUSED",
                font=("Consolas", 28, "bold"),
                fill=GOLD_TEXT,
            )
        elif self.state == "PAUSED":
            self.state = "PLAYING"
            self._render_game()
            self._schedule_tick()

    def _on_escape(self, _event: tk.Event) -> None:
        if self.state in ("PLAYING", "PAUSED", "GAME_OVER"):
            self.show_menu()

    def _schedule_tick(self) -> None:
        delay_ms = int(1000 / self.speed)
        self.after_id = self.root.after(delay_ms, self._game_tick)

    def _game_tick(self) -> None:
        if self.state != "PLAYING" or not self.snake:
            return

        self.snake.move()
        hx, hy = self.snake.head

        # 1. Wall or self collision
        if not (0 <= hx < GRID_COLS and 0 <= hy < GRID_ROWS) or self.snake.hits_self():
            self._trigger_game_over("You crashed!")
            return

        # 2. Poison apple collision -> instant Game Over
        if self.snake.head == self.poison_apple:
            self._trigger_game_over("You ate the poison apple")
            return

        # 3. Normal green apple -> +10 score, grow, relocate both apples
        if self.snake.head == self.green_apple:
            self.score += 10
            if self.score > self.high_score:
                self.high_score = self.score
            self.snake.grow(1)

            # Increase level & speed every 30 points
            self.level = 1 + (self.score // 30)
            self.speed = min(MAX_SPEED, BASE_SPEED + (self.level - 1))

            self.green_apple = self._random_free_cell()
            self.poison_apple = self._random_free_cell(exclude={self.green_apple})
            self._update_hud()

        self._render_game()
        self._schedule_tick()

    def _draw_cell_circle(self, pos: Position, color: str, glow: str) -> None:
        x, y = pos
        px, py = x * CELL_SIZE, y * CELL_SIZE
        self.canvas.create_oval(
            px + 2, py + 2, px + CELL_SIZE - 2, py + CELL_SIZE - 2,
            fill=glow, outline=""
        )
        self.canvas.create_oval(
            px + 5, py + 5, px + CELL_SIZE - 5, py + CELL_SIZE - 5,
            fill=color, outline=""
        )

    def _render_game(self) -> None:
        self._draw_grid()
        if not self.snake:
            return

        # Draw apples
        self._draw_cell_circle(self.green_apple, APPLE_GREEN, "#1B4D1E")
        self._draw_cell_circle(self.poison_apple, APPLE_POISON, "#3D1559")

        # Draw snake body from tail to head
        for idx in range(len(self.snake.body) - 1, -1, -1):
            x, y = self.snake.body[idx]
            px, py = x * CELL_SIZE, y * CELL_SIZE
            fill_color = SNAKE_HEAD if idx == 0 else SNAKE_BODY
            pad = 2 if idx == 0 else 3
            self.canvas.create_rectangle(
                px + pad,
                py + pad,
                px + CELL_SIZE - pad,
                py + CELL_SIZE - pad,
                fill=fill_color,
                outline="",
            )

    def _trigger_game_over(self, reason: str) -> None:
        self._cancel_loop()
        self.state = "GAME_OVER"
        self.game_over_reason = reason
        cx = self.canvas_w // 2

        self.canvas.create_rectangle(
            cx - 170, 75, cx + 170, 405, fill=PANEL_BG, outline=DANGER_RED, width=2
        )
        self.canvas.create_text(
            cx, 115, text="GAME OVER", font=("Consolas", 26, "bold"), fill=DANGER_RED
        )
        self.canvas.create_text(
            cx, 150, text=reason, font=("Consolas", 11), fill=TEXT_MUTED
        )
        self.canvas.create_text(
            cx - 75, 195, text=f"FINAL SCORE\n{self.score}", font=("Consolas", 12, "bold"), fill=SNAKE_HEAD
        )
        self.canvas.create_text(
            cx + 75, 195, text=f"HIGH SCORE\n{self.high_score}", font=("Consolas", 12, "bold"), fill=GOLD_TEXT
        )

        restart_btn = tk.Button(
            self.root,
            text="RESTART",
            font=("Consolas", 11, "bold"),
            bg=SNAKE_BODY,
            fg=BG_DARK,
            width=16,
            bd=0,
            pady=6,
            command=self.start_game,
        )
        menu_btn = tk.Button(
            self.root,
            text="MAIN MENU",
            font=("Consolas", 11, "bold"),
            bg="#232D3B",
            fg=TEXT_WHITE,
            width=16,
            bd=0,
            pady=6,
            command=self.show_menu,
        )
        quit_btn = tk.Button(
            self.root,
            text="QUIT",
            font=("Consolas", 11, "bold"),
            bg="#232D3B",
            fg=TEXT_WHITE,
            width=16,
            bd=0,
            pady=6,
            command=self.root.destroy,
        )

        self.canvas.create_window(cx, 255, window=restart_btn)
        self.canvas.create_window(cx, 300, window=menu_btn)
        self.canvas.create_window(cx, 345, window=quit_btn)
        self.canvas.create_text(
            cx, 385, text="R: restart   M: menu   Q: quit", font=("Consolas", 9), fill=TEXT_MUTED
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SnakeGameApp(root)
    root.mainloop()