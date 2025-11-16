import tkinter as tk
import random
import math
from tkinter import messagebox
import webbrowser

WIDTH = 700
HEIGHT = 800

PEG_ROWS = 10
PEG_COLS = 11
PEG_SPACING_X = 55
PEG_SPACING_Y = 55

BALL_RADIUS = 8
MAX_BALLS = 20
STARTING_MONEY = 500

class Ball:
    GRAVITY = 0.5
    CENTER_PULL = 0.02

    def __init__(self, canvas, x, y, value):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.value = value
        self.vx = random.uniform(-0.3, 0.3)
        self.vy = 0
        self.color = random.choice(["#FFD700", "#00FFFF", "#FF69B4", "#ADFF2F", "#8A2BE2"])
        self.id = canvas.create_oval(
            x - BALL_RADIUS, y - BALL_RADIUS,
            x + BALL_RADIUS, y + BALL_RADIUS,
            fill=self.color, outline="white", width=2
        )

    def move(self):
        self.vy += self.GRAVITY
        center_x = WIDTH / 2
        self.vx += (center_x - self.x) * self.CENTER_PULL

        max_step = 10
        steps = max(1, int(max(abs(self.vx), abs(self.vy)) // max_step + 1))
        dx = self.vx / steps
        dy = self.vy / steps

        for _ in range(steps):
            self.x += dx
            self.y += dy

            # Wall collisions
            if self.x <= BALL_RADIUS:
                self.x = BALL_RADIUS
                self.vx = -self.vx * 0.3
            elif self.x >= WIDTH - BALL_RADIUS:
                self.x = WIDTH - BALL_RADIUS
                self.vx = -self.vx * 0.3

        self.canvas.coords(
            self.id,
            self.x - BALL_RADIUS, self.y - BALL_RADIUS,
            self.x + BALL_RADIUS, self.y + BALL_RADIUS
        )

    def check_peg_collision(self, px, py):
        dx = self.x - px
        dy = self.y - py
        dist = math.hypot(dx, dy)
        collision_distance = BALL_RADIUS + 8
        if dist < collision_distance:
            # Reflect velocity along normal to peg
            if dist == 0:
                dist = 0.1
            nx = dx / dist
            ny = dy / dist
            dot = self.vx * nx + self.vy * ny
            self.vx = self.vx - 2 * dot * nx + random.uniform(-0.2, 0.2)
            self.vy = self.vy - 2 * dot * ny + random.uniform(0.1, 0.3)

class PlinkoGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Mystic Plinko")

        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, bg="#0B0C2A")
        self.canvas.pack()

        self.money = STARTING_MONEY
        self.balls = []
        self.multipliers = []

        self.draw_pegs()
        self.draw_multiplier_row()
        self.create_ui()

        self.game_active = False
        self.loan_taken = False

        self.update()
        self.root.mainloop()

    def draw_pegs(self):
        self.pegs = []
        start_x = WIDTH // 2 - (PEG_COLS * PEG_SPACING_X) // 2
        for row in range(PEG_ROWS):
            y = 100 + row * PEG_SPACING_Y
            cols = PEG_COLS - (row % 2)
            row_pegs = []
            for col in range(cols):
                x = start_x + col * PEG_SPACING_X + (row % 2) * (PEG_SPACING_X // 2)
                size = 8
                peg_color = random.choice(["#00FFFF", "#FF69B4", "#ADFF2F", "#8A2BE2"])
                peg_id = self.canvas.create_polygon(
                    x, y - size,
                    x - size, y + size,
                    x + size, y + size,
                    fill=peg_color, outline="white"
                )
                row_pegs.append((x, y, peg_id))
            self.pegs.append(row_pegs)

    def draw_multiplier_row(self):
        high = [2.0, 1.8, 1.4, 1.2, 0.6]
        zeros = [0.0, 0.0, 0.0]
        mids = [0.3, 0.4, 0.5, 0.7]

        left = high + mids + zeros[:1]
        right = zeros[1:] + mids[::-1] + high[::-1]
        self.multipliers = left + right

        bottom_y = 700
        slot_width = WIDTH / len(self.multipliers)
        self.multiplier_slots = []

        for i, mult in enumerate(self.multipliers):
            x1 = i * slot_width
            x2 = x1 + slot_width
            if mult == 0:
                color = "#3B0A45"
            elif mult >= 1:
                color = "#FFD700"
            else:
                color = "#8A2BE2"
            self.canvas.create_rectangle(x1, bottom_y, x2, bottom_y + 40, fill=color)
            self.canvas.create_text((x1 + x2) // 2, bottom_y + 20,
                                    text=f"{mult}x", fill="black", font=("Papyrus", 14, "bold"))
            self.multiplier_slots.append((x1, x2, mult))

    def create_ui(self):
        frame = tk.Frame(self.root, bg="#0B0C2A")
        frame.place(x=0, y=0)

        self.money_label = tk.Label(frame, text=f"Gold: {self.money}",
                                    fg="gold", bg="#0B0C2A", font=("Papyrus", 16))
        self.money_label.pack()

        tk.Label(frame, text="Bet Per Ball:", fg="white", bg="#0B0C2A").pack()
        self.bet_entry = tk.Entry(frame)
        self.bet_entry.pack()

        tk.Label(frame, text="Number of Balls (max 20):", fg="white", bg="#0B0C2A").pack()
        self.ball_entry = tk.Entry(frame)
        self.ball_entry.pack()

        tk.Button(frame, text="Drop Balls", fg="black", bg="#FFD700",
                  command=self.start_round).pack(pady=5)

        tk.Button(frame, text="ALL IN (1 Ball)", fg="black", bg="#FFA500",
                  font=("Papyrus", 12, "bold"), command=self.all_in).pack(pady=5)

    def start_round(self):
        if self.game_active:
            return
        try:
            bet_per_ball = float(self.bet_entry.get())
            num_balls = int(self.ball_entry.get())
        except:
            messagebox.showerror("Error", "Invalid input.")
            return
        if num_balls < 1 or num_balls > MAX_BALLS:
            messagebox.showerror("Error", "Balls must be 1–20.")
            return
        total_cost = bet_per_ball * num_balls
        if total_cost > self.money:
            messagebox.showerror("Error", "Not enough gold for this bet.")
            return
        self.money -= total_cost
        self.update_money()
        self.balls = [Ball(self.canvas, WIDTH // 2, 30, bet_per_ball) for _ in range(num_balls)]
        self.game_active = True

    def all_in(self):
        if self.game_active or self.money <= 0:
            return
        bet_per_ball = self.money
        self.money -= bet_per_ball
        self.update_money()
        self.balls = [Ball(self.canvas, WIDTH // 2, 30, bet_per_ball)]
        self.game_active = True

    def update(self):
        if self.game_active:
            self.update_balls()
        self.root.after(16, self.update)

    def update_balls(self):
        finished = []
        for ball in self.balls:
            ball.move()
            for row in self.pegs:
                for (px, py, pid) in row:
                    ball.check_peg_collision(px, py)
            if ball.y >= 700:
                slot = int((ball.x / WIDTH) * len(self.multiplier_slots))
                slot = max(0, min(slot, len(self.multiplier_slots) - 1))
                mult = self.multiplier_slots[slot][2]
                self.money += ball.value * mult
                finished.append(ball)
        for f in finished:
            self.canvas.delete(f.id)
            self.balls.remove(f)
        self.update_money()
        if not self.balls:
            self.game_active = False
            if self.money <= 0:
                self.handle_bankrupt()

    def update_money(self):
        self.money_label.config(text=f"Gold: {round(self.money, 2)}")

    def handle_bankrupt(self):
        if not self.loan_taken:
            take_loan = messagebox.askyesno(
                "Bankrupt!", "ur broke lmao. take 10k bet?")
            if take_loan:
                self.money = 10000
                self.loan_taken = True
                self.update_money()
            else:
                messagebox.showinfo("Game Over",
                                    "game over. you aint nothing but a broke boi boi boi boi boi")
                self.root.quit()
        else:
            messagebox.showinfo("Game Over",
                                "game over. you aint nothing but a broke boi boi boi boi boi")
            url = "https://www.youtube.com/watch?v=YJAKnSvAs8Y&t=0m14s"  # Replace with your video
            webbrowser.open(url)
            self.root.quit()

# ---------------------------------------------------------
PlinkoGame()
