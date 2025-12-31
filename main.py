import tkinter as tk
import random
from threading import Lock
import pygame
import time
import pywhatkit as kit
COLORS = ['gray', 'lightgreen', 'pink', 'blue', 'orange', 'purple']

pygame.mixer.init()
pygame.mixer.music.load("D:\Sunil\song.mp3")
pygame.mixer.music.set_endevent(pygame.USEREVENT)
class Tetris():
    FIELD_HEIGHT = 20
    FIELD_WIDTH = 10
    SCORE_PER_ELIMINATED_LINES = (0, 40, 100, 300, 1200)
    TETROMINOS = [
        [(0, 0), (0, 1), (1, 0), (1, 1)],  # O
        [(0, 0), (0, 1), (1, 1), (2, 1)],  # L
        [(0, 1), (1, 1), (2, 1), (2, 0)],  # J
        [(0, 1), (1, 0), (1, 1), (2, 0)],  # Z
        [(0, 1), (1, 0), (1, 1), (2, 1)],  # T
        [(0, 0), (1, 0), (1, 1), (2, 1)],  # S
        [(0, 1), (1, 1), (2, 1), (3, 1)],  # I
    ]

    def __init__(self):
        self.field = [[0 for c in range(Tetris.FIELD_WIDTH)] for r in range(Tetris.FIELD_HEIGHT)]
        self.score = 0
        self.level = 0
        self.total_lines_eliminated = 0
        self.is_game_over = False
        self.move_lock = Lock()
        self.reset_tetromino()
        pygame.mixer.music.play()
        self.start_time = time.time()
        self.elapsed_time = 0

    def reset_tetromino(self):
        self.tetromino = random.choice(Tetris.TETROMINOS)[:]
        self.tetromino_color = random.randint(1, len(COLORS) - 1)
        self.tetromino_offset = [-2, Tetris.FIELD_WIDTH // 2]
        self.is_game_over = any(not self.is_cell_free(r, c) for (r, c) in self.get_tetromino_coords())

    def game_over(self):
        pygame.mixer.music.stop()
        self.elapsed_time = int(time.time() - self.start_time)
        self.game_over_time = self.elapsed_time

    def get_tetromino_coords(self):
        return [(r + self.tetromino_offset[0], c + self.tetromino_offset[1]) for (r, c) in self.tetromino]

    def apply_tetromino(self):
        for (r, c) in self.get_tetromino_coords():
            self.field[r][c] = self.tetromino_color

        new_field = [row for row in self.field if any(tile == 0 for tile in row)]
        lines_eliminated = len(self.field) - len(new_field)
        self.total_lines_eliminated += lines_eliminated
        self.field = [[0] * Tetris.FIELD_WIDTH for x in range(lines_eliminated)] + new_field
        self.score += Tetris.SCORE_PER_ELIMINATED_LINES[lines_eliminated] * (self.level + 1)
        self.level = self.total_lines_eliminated // 10
        self.reset_tetromino()

    def get_color(self, r, c):
        return self.tetromino_color if (r, c) in self.get_tetromino_coords() else self.field[r][c]

    def is_cell_free(self, r, c):
        return r < Tetris.FIELD_HEIGHT and 0 <= c < Tetris.FIELD_WIDTH and (r < 0 or self.field[r][c] == 0)

    def move(self, dr, dc):
        with self.move_lock:
            if self.is_game_over:
                return

            if all(self.is_cell_free(r + dr, c + dc) for (r, c) in self.get_tetromino_coords()):
                self.tetromino_offset = [self.tetromino_offset[0] + dr, self.tetromino_offset[1] + dc]
            elif dr == 1 and dc == 0:
                self.is_game_over = any(r < 0 for (r, c) in self.get_tetromino_coords())
                if not self.is_game_over:
                    self.apply_tetromino()

    def rotate(self):
        with self.move_lock:
            if self.is_game_over:
                self.__init__()
                return

            ys = [r for (r, c) in self.tetromino]
            xs = [c for (r, c) in self.tetromino]
            size = max(max(ys) - min(ys), max(xs) - min(xs))
            rotated_tetromino = [(c, size - r) for (r, c) in self.tetromino]
            wallkick_offset = self.tetromino_offset[:]
            tetromino_coord = [(r + wallkick_offset[0], c + wallkick_offset[1]) for (r, c) in rotated_tetromino]
            min_x = min(c for r, c in tetromino_coord)
            max_x = max(c for r, c in tetromino_coord)
            max_y = max(r for r, c in tetromino_coord)
            wallkick_offset[1] -= min(0, min_x)
            wallkick_offset[1] += min(0, Tetris.FIELD_WIDTH - (1 + max_x))
            wallkick_offset[0] += min(0, Tetris.FIELD_HEIGHT - (1 + max_y))

            tetromino_coord = [(r + wallkick_offset[0], c + wallkick_offset[1]) for (r, c) in rotated_tetromino]
            if all(self.is_cell_free(r, c) for (r, c) in tetromino_coord):
                self.tetromino, self.tetromino_offset = rotated_tetromino, wallkick_offset


class Application(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.tetris = Tetris()
        self.pack()
        self.create_widgets()
        self.update_clock()
        self.master.bind(pygame.USEREVENT, self.music_end_handler)
        self.update_timer()
        self.share_button = None

    def update_clock(self):
        self.tetris.move(1, 0)
        self.update()
        self.master.after(int(1000 * (0.66 ** self.tetris.level)), self.update_clock)

    def music_end_handler(self, event):
        pygame.mixer.music.play()

    def update_timer(self):
        if not self.tetris.is_game_over:
            # Update the elapsed time label


            # Check if the music has ended and restart it
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play()

            # Schedule the function to be called again after 1000 milliseconds (1 second)
            self.after(1000, self.update_timer)
        else:
            # Use the game over time when the game is over
            ""



    def create_widgets(self):
        PIECE_SIZE = 30
        self.canvas = tk.Canvas(self, height=PIECE_SIZE * self.tetris.FIELD_HEIGHT,
                                width=PIECE_SIZE * self.tetris.FIELD_WIDTH, bg="black", bd=0)
        self.canvas.bind('<Left>', lambda _: (self.tetris.move(0, -1), self.update()))
        self.canvas.bind('<Right>', lambda _: (self.tetris.move(0, 1), self.update()))
        self.canvas.bind('<Down>', lambda _: (self.tetris.move(1, 0), self.update()))
        self.canvas.bind('<Up>', lambda _: (self.tetris.rotate(), self.update()))
        self.canvas.focus_set()
        self.rectangles = [
            self.canvas.create_rectangle(c * PIECE_SIZE, r * PIECE_SIZE, (c + 1) * PIECE_SIZE, (r + 1) * PIECE_SIZE)
            for r in range(self.tetris.FIELD_HEIGHT) for c in range(self.tetris.FIELD_WIDTH)
        ]
        self.canvas.pack(side="left")
        self.status_msg = tk.Label(self, anchor='w', width=11, font=("Courier", 24))
        self.status_msg.pack(side="top")
        self.game_over_msg = tk.Label(self, anchor='w', width=11, font=("Courier", 24), fg='red')
        self.game_over_msg.pack(side="top")

        # Add a button for the score card and share


        # Add a label for displaying the total time taken
        self.elapsed_time_label = tk.Label(self, anchor='e', width=11, font=("Courier", 24))
        self.elapsed_time_label.pack(side="right")

        self.score_button = tk.Button(self, text="Score Card", command=self.show_score_card)
        self.score_button.pack(side="right", padx=10, pady=10)

    def show_score_card(self):
        # Create a new top-level window for the score card
        score_card_window = tk.Toplevel(self)
        score_card_window.title("Score Card")

        # Display the score, level, and elapsed time
        score_label = tk.Label(score_card_window, text="Score: {}".format(self.tetris.score), font=("Courier", 18))
        score_label.pack(pady=10)

        level_label = tk.Label(score_card_window, text="Level: {}".format(self.tetris.level), font=("Courier", 18))
        level_label.pack(pady=10)

        # Add a label for displaying the total time taken
        total_time_label_text = "Total Time: {}s".format(
            self.tetris.elapsed_time if not self.tetris.is_game_over else self.tetris.game_over_time
        )
        total_time_label = tk.Label(score_card_window, text=total_time_label_text, font=("Courier", 18))
        total_time_label.pack(pady=10)

        # Add a button to share on WhatsApp
        self.share_button = tk.Button(score_card_window, text="Share on WhatsApp", command=self.share_on_whatsapp)
        self.share_button.pack(pady=10)

        # Calculate the center position
        screen_width = score_card_window.winfo_screenwidth()
        screen_height = score_card_window.winfo_screenheight()
        window_width = score_card_window.winfo_reqwidth()
        window_height = score_card_window.winfo_reqheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        # Set the window position
        score_card_window.geometry("+{}+{}".format(x, y))

    def share_on_whatsapp(self):
        # Replace 'your_friend's_phone_number' with the actual phone number
        friend_phone_number = "+91"

        # Replace 'Your custom message here.' with the actual message you want to share
        message_to_share = (
            f"Hey, I scored {self.tetris.score} points and reached level {self.tetris.level} in Tetris! 🎮⏰ "
            f"Total time taken: {self.tetris.elapsed_time} seconds."
        )

        # Send the message using pywhatkit
        kit.sendwhatmsg(friend_phone_number, message_to_share, time.localtime().tm_hour, time.localtime().tm_min + 1)
    def update(self):
        for i, _id in enumerate(self.rectangles):
            color_num = self.tetris.get_color(i // self.tetris.FIELD_WIDTH, i % self.tetris.FIELD_WIDTH)
            self.canvas.itemconfig(_id, fill=COLORS[color_num])

        self.status_msg['text'] = "Score: {}\nLevel: {}".format(self.tetris.score, self.tetris.level)
        self.score_button.pack_forget()

        if self.tetris.is_game_over:
            # Call the game_over method to stop the music and calculate total time
            self.tetris.game_over()
            # Display the total time in the score card

            # Toggle visibility of the score card button
            self.score_button.place(x=400,y=150)



root = tk.Tk()
app = Application(master=root)
app.mainloop()
