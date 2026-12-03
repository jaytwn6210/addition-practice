"""A cheerful, keyboard-accessible addition practice app for young children."""

import tkinter as tk

import velopack

from math_logic import MAX_SUM, QUESTION_COUNT, PracticeSession
from updater import StartupUpdater
from version_info import current_version


COLORS = {
    "background": "#F5F8FF",
    "surface": "#FFFFFF",
    "ink": "#182944",
    "muted": "#52627A",
    "primary": "#2457C5",
    "primary_hover": "#1748AF",
    "border": "#CAD7EE",
    "soft_blue": "#E9F0FF",
    "success": "#176B49",
    "success_bg": "#E4F6EC",
    "error": "#9B3D20",
    "error_bg": "#FFF0E8",
    "fruit": "#F05C54",
    "fruit_dark": "#C94642",
    "leaf": "#348557",
}


class AdditionApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("加法小勇士")
        self.configure(bg=COLORS["background"])
        self.geometry("900x720")
        self.minsize(500, 690)
        self.session: PracticeSession | None = None
        self.version = current_version()
        self.screen = "home"
        self.choice_buttons: list[tk.Button] = []
        self.action_button: tk.Button | None = None
        self.update_status_label: tk.Label | None = None
        self.startup_updater = StartupUpdater(self)
        self.bind_all("<Key-1>", self._keyboard_choice)
        self.bind_all("<Key-2>", self._keyboard_choice)
        self.bind_all("<Key-3>", self._keyboard_choice)
        self.bind_all("<Return>", self._keyboard_action)
        self.after(0, self.startup_updater.start)

    def _clear(self) -> None:
        for child in self.winfo_children():
            child.destroy()
        self.choice_buttons = []
        self.action_button = None
        self.update_status_label = None

    def _base(self, eyebrow: str, heading: str) -> tk.Frame:
        self._clear()
        outer = tk.Frame(self, bg=COLORS["background"], padx=24, pady=24)
        outer.pack(fill="both", expand=True)
        card = tk.Frame(
            outer,
            bg=COLORS["surface"],
            padx=32,
            pady=20,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True)
        header = tk.Frame(card, bg=COLORS["surface"])
        header.pack(fill="x")
        tk.Label(
            header, text=eyebrow, bg=COLORS["surface"], fg=COLORS["primary"],
            font=("Microsoft JhengHei UI", 14, "bold"),
        ).pack(side="left")
        tk.Label(
            header, text=f"目前版本 v{self.version}", bg=COLORS["surface"],
            fg=COLORS["muted"], font=("Microsoft JhengHei UI", 12),
        ).pack(side="right")
        tk.Label(
            card, text=heading, bg=COLORS["surface"], fg=COLORS["ink"],
            font=("Microsoft JhengHei UI", 29, "bold"),
        ).pack(anchor="w", pady=(7, 8))
        return card

    def _button(self, parent: tk.Misc, text: str, command, *, primary: bool = True) -> tk.Button:
        background = COLORS["primary"] if primary else COLORS["soft_blue"]
        foreground = "#FFFFFF" if primary else COLORS["ink"]
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Microsoft JhengHei UI", 18, "bold"),
            bg=background,
            fg=foreground,
            activebackground=COLORS["primary_hover"] if primary else COLORS["border"],
            activeforeground=foreground,
            disabledforeground=COLORS["muted"],
            relief="flat",
            bd=0,
            padx=24,
            pady=12,
            cursor="hand2",
            highlightthickness=3,
            highlightbackground=COLORS["surface"],
            highlightcolor=COLORS["primary"],
            takefocus=True,
        )
        return button

    def show_home(self) -> None:
        self.screen = "home"
        card = self._base("一起來玩數字", "加法小勇士")
        tk.Label(
            card,
            text="看一看、數一數，選出正確答案！",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Microsoft JhengHei UI", 18),
            wraplength=650, justify="left",
        ).pack(anchor="w", pady=(8, 24))
        art = tk.Canvas(card, height=220, bg=COLORS["soft_blue"], highlightthickness=0)
        art.pack(fill="x", pady=(0, 22))
        art.bind("<Configure>", lambda _event: self._draw_home_art(art))
        tk.Label(
            card,
            text=f"每次 {QUESTION_COUNT} 題  ·  {MAX_SUM} 以內的加法  ·  點選答案",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Microsoft JhengHei UI", 14),
        ).pack(anchor="w", pady=(0, 18))
        self.action_button = self._button(card, "開始練習", self.start_practice)
        self.action_button.pack(anchor="w")
        self.action_button.focus_set()

    def show_update_status(self, message: str) -> None:
        if self.screen == "updating" and self.update_status_label is not None:
            self.update_status_label.configure(text=message)
            return
        self.screen = "updating"
        card = self._base("啟動檢查", "準備開始練習")
        self.update_status_label = tk.Label(
            card, text=message, bg=COLORS["surface"], fg=COLORS["ink"],
            font=("Microsoft JhengHei UI", 19), wraplength=650,
        )
        self.update_status_label.pack(pady=(110, 30))

    def show_update_required(self) -> None:
        self.show_update_status("找到新版本，完成更新後才能開始練習。")
        dialog = tk.Toplevel(self)
        dialog.title("必須更新版本")
        dialog.configure(bg=COLORS["surface"])
        dialog.geometry("560x310")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.protocol("WM_DELETE_WINDOW", self.destroy)

        content = tk.Frame(dialog, bg=COLORS["surface"], padx=32, pady=28)
        content.pack(fill="both", expand=True)
        tk.Label(
            content, text="發現新版本", bg=COLORS["surface"], fg=COLORS["ink"],
            font=("Microsoft JhengHei UI", 26, "bold"),
        ).pack(anchor="w")
        tk.Label(
            content, text=f"目前版本 v{self.version}。請先更新，才能繼續使用。",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Microsoft JhengHei UI", 16), wraplength=480, justify="left",
        ).pack(anchor="w", pady=(16, 30))

        def begin_update() -> None:
            dialog.grab_release()
            dialog.destroy()
            self.startup_updater.download()

        actions = tk.Frame(content, bg=COLORS["surface"])
        actions.pack(anchor="w")
        update_button = self._button(actions, "立即更新", begin_update)
        update_button.pack(side="left", padx=(0, 12))
        self._button(actions, "關閉程式", self.destroy, primary=False).pack(side="left")
        dialog.grab_set()
        update_button.focus_set()

    def show_update_error(self, message: str) -> None:
        self.screen = "update_error"
        card = self._base("更新提醒", "目前無法完成更新")
        tk.Label(
            card, text=message, bg=COLORS["error_bg"], fg=COLORS["error"],
            font=("Microsoft JhengHei UI", 17), wraplength=650,
            justify="left", padx=20, pady=20,
        ).pack(fill="x", pady=(70, 22))
        actions = tk.Frame(card, bg=COLORS["surface"])
        actions.pack()
        retry = self._button(actions, "重試更新", self.startup_updater.start)
        retry.pack(side="left", padx=8)
        self._button(actions, "關閉程式", self.destroy, primary=False).pack(side="left", padx=8)
        retry.focus_set()

    def _draw_home_art(self, canvas: tk.Canvas) -> None:
        canvas.delete("all")
        width = canvas.winfo_width()
        center = width / 2
        canvas.create_text(
            center, 108, text="2   +   3   =   ?", fill=COLORS["ink"],
            font=("Microsoft JhengHei UI", 38, "bold"),
        )
        for x, y in ((center - 160, 52), (center - 115, 52),
                     (center + 80, 52), (center + 125, 52), (center + 170, 52)):
            self._draw_fruit(canvas, x, y, 13)

    @staticmethod
    def _draw_fruit(canvas: tk.Canvas, x: float, y: float, radius: float) -> None:
        canvas.create_oval(
            x - radius, y - radius, x + radius, y + radius,
            fill=COLORS["fruit"], outline=COLORS["fruit_dark"], width=2,
        )
        canvas.create_oval(
            x + 1, y - radius - 5, x + radius * 0.85, y - radius + 2,
            fill=COLORS["leaf"], outline="",
        )

    def start_practice(self) -> None:
        self.session = PracticeSession()
        self.show_question()

    def show_question(self) -> None:
        assert self.session is not None
        self.screen = "question"
        question = self.session.current
        card = self._base("加法練習", f"第 {self.session.index + 1} / {QUESTION_COUNT} 題")
        progress = tk.Canvas(card, height=20, bg=COLORS["surface"], highlightthickness=0)
        progress.pack(fill="x", pady=(4, 18))
        progress.bind("<Configure>", lambda _event: self._draw_progress(progress))

        drawing = tk.Canvas(card, height=160, bg=COLORS["soft_blue"], highlightthickness=0)
        drawing.pack(fill="x", pady=(0, 16))
        drawing.bind("<Configure>", lambda _event: self._draw_question(drawing))
        tk.Label(
            card, text=f"{question.left} + {question.right} = ?",
            bg=COLORS["surface"], fg=COLORS["ink"],
            font=("Microsoft JhengHei UI", 36, "bold"),
        ).pack(pady=(0, 8))
        tk.Label(
            card, text="選一個答案", bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Microsoft JhengHei UI", 16),
        ).pack(pady=(0, 12))
        choices = tk.Frame(card, bg=COLORS["surface"])
        choices.pack(fill="x")
        for position, value in enumerate(question.choices):
            button = self._button(
                choices, str(value), lambda chosen=value: self.choose(chosen), primary=False,
            )
            button.grid(row=0, column=position, sticky="ew", padx=6)
            choices.columnconfigure(position, weight=1, uniform="answer")
            self.choice_buttons.append(button)
        self.feedback = tk.Label(
            card, text="", bg=COLORS["surface"], fg=COLORS["ink"],
            font=("Microsoft JhengHei UI", 17, "bold"),
            wraplength=650, height=2,
        )
        self.feedback.pack(pady=(12, 0))
        self.action_button = self._button(
            card, "看結果" if self.session.is_last else "下一題", self.advance,
        )
        self.action_button.pack(pady=(4, 0))
        self.action_button.configure(state="disabled")
        self.choice_buttons[0].focus_set()

    def _draw_progress(self, canvas: tk.Canvas) -> None:
        canvas.delete("all")
        if self.session is None:
            return
        width = max(1, canvas.winfo_width())
        gap = 5
        segment_width = (width - gap * (QUESTION_COUNT - 1)) / QUESTION_COUNT
        for index in range(QUESTION_COUNT):
            x = index * (segment_width + gap)
            color = COLORS["primary"] if index <= self.session.index else COLORS["border"]
            canvas.create_rectangle(x, 3, x + segment_width, 17, fill=color, outline="")

    def _draw_question(self, canvas: tk.Canvas) -> None:
        canvas.delete("all")
        if self.session is None:
            return
        question = self.session.current
        width = max(1, canvas.winfo_width())
        left_center = width * 0.27
        right_center = width * 0.73
        for center, count in ((left_center, question.left), (right_center, question.right)):
            columns = 5
            spacing = min(32, max(25, (width * 0.4) / columns))
            for index in range(count):
                row, column = divmod(index, columns)
                x = center + (column - min(count - row * columns, columns) / 2 + 0.5) * spacing
                y = 74 + row * 43
                self._draw_fruit(canvas, x, y, 11)
        canvas.create_text(
            width / 2, 85, text="+", fill=COLORS["primary"],
            font=("Microsoft JhengHei UI", 36, "bold"),
        )

    def choose(self, value: int) -> None:
        if self.session is None or self.screen != "question" or self.session.answered:
            return
        correct = self.session.answer(value)
        for button in self.choice_buttons:
            button.configure(state="disabled")
        if correct:
            self.feedback.configure(
                text="答對了！你好棒！", fg=COLORS["success"], bg=COLORS["success_bg"],
            )
        else:
            self.feedback.configure(
                text=f"再看看，正確答案是 {self.session.current.answer}。",
                fg=COLORS["error"], bg=COLORS["error_bg"],
            )
        assert self.action_button is not None
        self.action_button.configure(state="normal")
        self.action_button.focus_set()

    def advance(self) -> None:
        if self.session is None or not self.session.answered:
            return
        if self.session.next_question():
            self.show_question()
        else:
            self.show_result()

    def show_result(self) -> None:
        assert self.session is not None
        self.screen = "result"
        card = self._base("練習完成", "做得好！")
        tk.Label(
            card,
            text=f"你答對了 {self.session.correct_count} / {QUESTION_COUNT} 題",
            bg=COLORS["surface"], fg=COLORS["primary"],
            font=("Microsoft JhengHei UI", 29, "bold"),
        ).pack(pady=(80, 18))
        tk.Label(
            card, text="每次練習都會讓你更熟練。",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Microsoft JhengHei UI", 18),
        ).pack(pady=(0, 50))
        self.action_button = self._button(card, "再練一次", self.start_practice)
        self.action_button.pack()
        self.action_button.focus_set()

    def _keyboard_choice(self, event: tk.Event) -> None:
        if self.screen != "question" or self.session is None or self.session.answered:
            return
        index = int(event.keysym) - 1
        if 0 <= index < len(self.session.current.choices):
            self.choose(self.session.current.choices[index])

    def _keyboard_action(self, _event: tk.Event) -> None:
        if self.screen == "question":
            if self.session is not None and self.session.answered:
                self.advance()
            return
        if self.action_button is not None and str(self.action_button["state"]) == "normal":
            self.action_button.invoke()


if __name__ == "__main__":
    velopack.App().run()
    app = AdditionApp()
    app.mainloop()
