import tkinter as tk
import random

class UltimatePasswordGame:
    def __init__(self, root):
        self.root = root
        self.root.title("終極密碼")

        # ===== 統計 =====
        self.player_win = 0
        self.ai_win = 0
        self.player_loss = 0
        self.player_loss_streak = 0

        self.last_result = None  # "win" / "lose"

        self.start_game(first=True)

        # ===== UI =====
        tk.Label(root, text="終極密碼", font=("Arial", 20)).pack(pady=5)

        tk.Label(
            root,
            text="玩法說明：\n"
                 "1. 玩家與 AI 輪流猜 1～200 的數字\n"
                 "2. 猜錯會縮小範圍\n"
                 "3. 猜中答案者獲勝\n\n"
                 "AI 規則：\n"
                 "• 玩家贏 → AI 等級 +1\n"
                 "• 玩家總輸 3 場 → AI -1\n"
                 "• 玩家連輸 3 場 → AI -2\n"
                 "• AI 等級範圍：1～10",
            font=("Arial", 9),
            justify="center"
        ).pack(pady=5)

        self.ai_label = tk.Label(root, font=("Arial", 11))
        self.ai_label.pack()

        self.range_label = tk.Label(root, font=("Arial", 14))
        self.range_label.pack()

        self.message_label = tk.Label(root, font=("Arial", 12))
        self.message_label.pack(pady=5)

        self.entry = tk.Entry(root, font=("Arial", 14))
        self.entry.pack(pady=5)
        self.entry.bind("<Return>", self.player_guess_event)

        self.submit_button = tk.Button(root, text="送出", command=self.player_guess)
        self.submit_button.pack(pady=5)

        self.retry_button = tk.Button(root, command=self.restart)
        self.retry_button.pack(pady=5)
        self.retry_button.pack_forget()

        self.analysis_button = tk.Button(root, text="📊 AI 分析", command=self.show_analysis)
        self.analysis_button.pack(pady=5)

        self.update_ui()

    # ===== 初始化 =====
    def start_game(self, first=False):
        self.answer = random.randint(1, 200)
        self.low, self.high = 1, 200
        self.game_over = False

        if first:
            self.ai_level = 1
            self.player_style = []

    # ===== UI =====
    def update_ui(self):
        self.range_label.config(text=f"目前範圍：{self.low} ～ {self.high}")
        self.ai_label.config(text=f"🤖 AI 等級：Lv.{self.ai_level} / 10")

    # ===== 玩家 =====
    def player_guess_event(self, event):
        self.player_guess()

    def player_guess(self):
        if self.game_over:
            return

        try:
            guess = int(self.entry.get())
        except ValueError:
            self.message_label.config(text="請輸入整數")
            return

        if not (self.low < guess < self.high):
            self.message_label.config(text="數字不在範圍內")
            return

        ratio = (guess - self.low) / (self.high - self.low)
        self.player_style.append(ratio)
        if len(self.player_style) > 15:
            self.player_style.pop(0)

        self.entry.delete(0, tk.END)

        if guess == self.answer:
            self.message_label.config(text="🎉 你贏了！")
            self.player_win += 1
            self.player_loss_streak = 0
            self.last_result = "win"

            self.ai_level = min(self.ai_level + 1, 10)

            self.end_game()
            return

        self.low, self.high = (guess, self.high) if guess < self.answer else (self.low, guess)
        self.update_ui()
        self.root.after(600, self.ai_think)

    # ===== AI 思考（含心理戰）=====
    def ai_think(self):
        if self.game_over:
            return

        size = self.high - self.low - 1
        mid = (self.low + self.high) // 2
        candidates = set()

        candidates.add(mid)

        if self.ai_level >= 2:
            candidates.add(self.low + size // 3)
            candidates.add(self.high - size // 3)

        if self.ai_level >= 3 and self.player_style:
            avg = sum(self.player_style) / len(self.player_style)
            candidates.add(int(self.low + avg * (self.high - self.low)))

        if self.ai_level >= 4:
            for _ in range(2):
                candidates.add(random.randint(self.low + 1, self.high - 1))

        candidates = [c for c in candidates if self.low < c < self.high]

        def score(c):
            left = c - self.low
            right = self.high - c
            balance = min(left, right) / max(left, right)
            center = 1 - abs(c - mid) / size
            return balance * 0.6 + center * 0.4

        scored = sorted([(score(c), c) for c in candidates], reverse=True)

        # 🎭 心理戰：高等級時，故意偏離最佳點
        mislead_chance = min(0.05 * self.ai_level, 0.3)

        if size <= 5:
            guess = mid
        else:
            if random.random() < mislead_chance and len(scored) > 1:
                guess = scored[1][1]
            else:
                pick_rate = min(0.5 + self.ai_level * 0.05, 0.9)
                guess = scored[0][1] if random.random() < pick_rate else random.choice(scored)[1]

        if guess == self.answer:
            self.message_label.config(text=f"❌ 你輸了！正確答案是：{self.answer}")
            self.ai_win += 1
            self.player_loss += 1
            self.player_loss_streak += 1
            self.last_result = "lose"

            if self.player_loss == 3:
                self.ai_level = max(1, self.ai_level - 1)

            if self.player_loss_streak >= 3:
                self.ai_level = max(1, self.ai_level - 2)
                self.player_loss_streak = 0

            self.end_game()
            return

        self.message_label.config(text=f"🤖 AI 猜了：{guess}")
        self.low, self.high = (guess, self.high) if guess < self.answer else (self.low, guess)
        self.update_ui()

    # ===== 分析 =====
    def show_analysis(self):
        win = tk.Toplevel(self.root)
        win.title("AI 分析")
        win.geometry("300x260")

        tk.Label(win, text="📊 勝率 / 等級", font=("Arial", 14)).pack(pady=5)
        tk.Label(win, text=f"玩家勝場：{self.player_win}").pack()
        tk.Label(win, text=f"AI 勝場：{self.ai_win}").pack()
        tk.Label(win, text=f"AI 等級：Lv.{self.ai_level}").pack()
        tk.Label(win, text=f"玩家連敗：{self.player_loss_streak}").pack()

    # ===== 結束 / 下一關 =====
    def end_game(self):
        self.game_over = True
        self.submit_button.config(state=tk.DISABLED)

        if self.last_result == "win":
            self.retry_button.config(text="下一關")
        else:
            self.retry_button.config(text="再試一次")

        self.retry_button.pack()

    def restart(self):
        self.start_game()
        self.submit_button.config(state=tk.NORMAL)
        self.retry_button.pack_forget()
        self.message_label.config(text="")
        self.entry.delete(0, tk.END)
        self.update_ui()

# ===== 主程式 =====
root = tk.Tk()
root.geometry("460x640")
UltimatePasswordGame(root)
root.mainloop()
