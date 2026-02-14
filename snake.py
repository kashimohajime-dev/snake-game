import random
import tkinter as tk
from pathlib import Path


CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20

DIFFICULTIES = {
    "1": ("Easy", 150),
    "2": ("Normal", 100),
    "3": ("Hard", 70),
}


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=GRID_WIDTH * CELL_SIZE,
            height=GRID_HEIGHT * CELL_SIZE,
            bg="#111111",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.score_label = tk.Label(root, font=("Consolas", 12), pady=8)
        self.score_label.pack()

        self.root.bind("<KeyPress>", self.on_key_press)

        self.highscore_path = Path(__file__).with_name("highscore.txt")
        self.highscore = self.load_highscore()

        self.after_id = None
        self.selected_difficulty = "2"
        self.difficulty_name, self.update_delay_ms = DIFFICULTIES[self.selected_difficulty]

        self.mode = "menu"
        self.snake = []
        self.food = (0, 0)
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.score = 0

        self.update_score_label()
        self.draw_menu()

    def load_highscore(self) -> int:
        try:
            return int(self.highscore_path.read_text(encoding="utf-8").strip())
        except (FileNotFoundError, ValueError):
            return 0

    def save_highscore(self) -> None:
        self.highscore_path.write_text(str(self.highscore), encoding="utf-8")

    def update_score_label(self) -> None:
        self.score_label.config(
            text=(
                f"Score: {self.score}    High Score: {self.highscore}    "
                f"Difficulty: {self.difficulty_name}"
            )
        )

    def start_game(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        center_x = GRID_WIDTH // 2
        center_y = GRID_HEIGHT // 2

        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y),
        ]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.score = 0
        self.mode = "running"

        self.food = self.spawn_food()
        self.update_score_label()
        self.draw()
        self.schedule_next_tick()

    def spawn_food(self) -> tuple[int, int]:
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        return random.choice(empty_cells)

    def on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()

        if key in DIFFICULTIES:
            self.selected_difficulty = key
            self.difficulty_name, self.update_delay_ms = DIFFICULTIES[key]
            self.update_score_label()
            if self.mode == "menu":
                self.draw_menu()
            return

        if self.mode == "menu":
            if key in ("return", "space"):
                self.start_game()
            return

        if key == "p" and self.mode in ("running", "paused"):
            self.toggle_pause()
            return

        if self.mode == "game_over":
            if key == "space":
                self.start_game()
            return

        if self.mode != "running":
            return

        direction_map = {
            "up": (0, -1),
            "down": (0, 1),
            "left": (-1, 0),
            "right": (1, 0),
            "w": (0, -1),
            "s": (0, 1),
            "a": (-1, 0),
            "d": (1, 0),
        }

        if key not in direction_map:
            return

        new_dir = direction_map[key]
        if new_dir[0] == -self.direction[0] and new_dir[1] == -self.direction[1]:
            return

        self.pending_direction = new_dir

    def toggle_pause(self) -> None:
        if self.mode == "running":
            self.mode = "paused"
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.draw(paused=True)
            return

        if self.mode == "paused":
            self.mode = "running"
            self.draw()
            self.schedule_next_tick()

    def schedule_next_tick(self) -> None:
        self.after_id = self.root.after(self.update_delay_ms, self.game_tick)

    def game_tick(self) -> None:
        if self.mode != "running":
            return

        self.direction = self.pending_direction

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if self.is_collision(new_head):
            self.mode = "game_over"
            if self.score > self.highscore:
                self.highscore = self.score
                self.save_highscore()
            self.update_score_label()
            self.draw(game_over=True)
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.update_score_label()
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        self.schedule_next_tick()

    def is_collision(self, position: tuple[int, int]) -> bool:
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True

        return position in self.snake

    def draw_menu(self) -> None:
        self.canvas.delete("all")
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 - 60,
            text="SNAKE",
            fill="white",
            font=("Consolas", 34, "bold"),
        )
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 - 10,
            text="Select difficulty: 1-Easy, 2-Normal, 3-Hard",
            fill="white",
            font=("Consolas", 12),
        )
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 + 20,
            text=f"Current: {self.difficulty_name}",
            fill="#2ecc71",
            font=("Consolas", 13, "bold"),
        )
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 + 55,
            text="Press ENTER or SPACE to start",
            fill="white",
            font=("Consolas", 12),
        )

    def draw(self, game_over: bool = False, paused: bool = False) -> None:
        self.canvas.delete("all")

        fx, fy = self.food
        self.draw_cell(fx, fy, "#e74c3c")

        for i, (x, y) in enumerate(self.snake):
            color = "#2ecc71" if i == 0 else "#27ae60"
            self.draw_cell(x, y, color)

        if paused:
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2,
                text="PAUSED",
                fill="white",
                font=("Consolas", 24, "bold"),
            )
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 + 30,
                text="Press P to continue",
                fill="white",
                font=("Consolas", 12),
            )

        if game_over:
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 - 15,
                text="GAME OVER",
                fill="white",
                font=("Consolas", 24, "bold"),
            )
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 + 20,
                text="Press SPACE to restart",
                fill="white",
                font=("Consolas", 12),
            )

    def draw_cell(self, x: int, y: int, color: str) -> None:
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#1b1b1b")


if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()
