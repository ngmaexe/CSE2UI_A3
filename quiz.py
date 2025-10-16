import tkinter as tk
from tkinter import ttk, messagebox
import random

QUESTION_BANK = [
    {
        "q": "What is the capital of France?",
        "options": ["Berlin", "Paris", "Madrid", "Rome"],
        "answer": 1,
        "hint": "It’s known as the City of Light.",
        "explanation": "Paris is the capital and largest city of France."
    },
    {
        "q": "Which planet is known as the Red Planet?",
        "options": ["Venus", "Mars", "Jupiter", "Mercury"],
        "answer": 1,
        "hint": "Its surface is red because of iron oxide dust.",
        "explanation": "Mars appears red due to iron-rich dust on its surface."
    },
    {
        "q": "Which language is primarily used for modern iOS development?",
        "options": ["Kotlin", "Swift", "C#", "Ruby"],
        "answer": 1,
        "hint": "This language was introduced by Apple in 2014.",
        "explanation": "Swift replaced Objective-C as the main language for iOS and macOS development."
    },
    {
        "q": "Which keyword defines a function in Python?",
        "options": ["func", "def", "lambda", "define"],
        "answer": 1,
        "hint": "It has three letters.",
        "explanation": "`def` is used to define a function, while `lambda` creates anonymous functions."
    },
    {
        "q": "Which of the following is a GUI library in Python?",
        "options": ["NumPy", "Pandas", "Tkinter", "Requests"],
        "answer": 2,
        "hint": "It is the standard built-in GUI library in Python.",
        "explanation": "Tkinter is the standard GUI toolkit in Python, while NumPy and Pandas are for data processing."
    },
]

# --------------------------
# APP
# --------------------------
class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quiz App")
        self.geometry("420x760")
        self.configure(bg="#0f172a")  # dark mode

        # styles
        self._build_styles()

        # state
        self.question_timer_secs = 30
        self.timer_job = None
        self.time_used_current = 0
        self.times_per_question = []

        self.lifeline_5050 = 1
        self.lifeline_hint = 1
        self.lifeline_skip = 1

        self.questions = random.sample(QUESTION_BANK, k=len(QUESTION_BANK))
        self.idx = 0
        self.score = 0

        self.runtime = [{"shown_options": None,
                         "correct_shown_index": None,
                         "user_answer": -1} for _ in self.questions]

        self.container = tk.Frame(self, bg="#0f172a")
        self.container.pack(fill="both", expand=True)
        self.header = self._build_header(self.container, "Quiz App")
        self.content = tk.Frame(self.container, bg="#0f172a")
        self.content.pack(fill="both", expand=True, padx=16, pady=(6, 10))
        self.navbar = self._build_navbar(self)

        self.show_start()

    # ---------- Styles ----------
    def _build_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        self.c_bg="#0f172a"; self.c_card="#111827"; self.c_card2="#0b1220"
        self.c_text="#e5e7eb"; self.c_muted="#94a3b8"
        self.c_primary="#2563eb"; self.c_primary_dim="#1e40af"
        self.c_border="#1f2937"; self.c_success="#22c55e"; self.c_danger="#ef4444"
        s.configure("TLabel", background=self.c_bg, foreground=self.c_text)
        s.configure("Muted.TLabel", background=self.c_bg, foreground=self.c_muted)
        s.configure("H1.TLabel", font=("Inter", 20, "bold"), background=self.c_bg, foreground=self.c_text)
        s.configure("H2.TLabel", font=("Inter", 14, "bold"), background=self.c_bg, foreground=self.c_text)
        s.configure("TButton", background=self.c_primary, foreground="white", padding=10, borderwidth=0)
        s.map("TButton", background=[("active", self.c_primary_dim)])
        s.configure("Ghost.TButton", background=self.c_card, foreground=self.c_text, padding=10, borderwidth=0)
        s.map("Ghost.TButton", background=[("active", self.c_card2)])
        s.configure("Card.TFrame", background=self.c_card)
        s.configure("blue.Horizontal.TProgressbar",
                    troughcolor=self.c_card, background=self.c_primary,
                    bordercolor=self.c_card, lightcolor=self.c_primary, darkcolor=self.c_primary)

    # ---------- Header/Nav ----------
    def _build_header(self, parent, title="Quiz App"):
        header = tk.Frame(parent, bg=self.c_bg)
        header.pack(fill="x", pady=(10, 6), padx=16)
        self.back_btn = ttk.Button(header, text="←", style="Ghost.TButton", command=self._on_back)
        self.back_btn.pack(side="left"); self.back_btn.pack_forget()
        self.header_title = ttk.Label(header, text=title, style="H2.TLabel")
        self.header_title.pack(side="top")
        self.settings_btn = ttk.Button(header, text="⚙", style="Ghost.TButton", command=self._open_settings)
        self.settings_btn.pack(side="right")
        return header

    def _build_navbar(self, parent):
        bar = tk.Frame(parent, bg=self.c_card2, height=64)
        bar.pack(side="bottom", fill="x")
        def tab(lbl):
            f = tk.Frame(bar, bg=self.c_card2); f.pack(side="left", expand=True, fill="both")
            tk.Label(f, text=lbl, fg=self.c_muted, bg=self.c_card2, font=("Inter", 11)).pack(pady=8)
            return f
        self.tab_home = tab("Home"); self.tab_quiz = tab("Quiz"); self.tab_settings = tab("Settings")
        return bar

    def _highlight_nav(self, name):
        for f in [self.tab_home, self.tab_quiz, self.tab_settings]:
            for w in f.winfo_children():
                if isinstance(w, tk.Label): w.config(fg=self.c_muted)
        active = {"Home":self.tab_home,"Quiz":self.tab_quiz,"Settings":self.tab_settings}.get(name,self.tab_home)
        for w in active.winfo_children():
            if isinstance(w, tk.Label): w.config(fg="white")

    # ---------- Screens ----------
    def _clear_content(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        for w in self.content.winfo_children(): w.destroy()

    def show_start(self):
        self._clear_content()
        self.header_title.config(text="Quiz App")
        self._highlight_nav("Home")
        self.back_btn.pack_forget()

        card = ttk.Frame(self.content, style="Card.TFrame"); card.pack(fill="both", expand=True, pady=8)
        ttk.Label(card, text="Welcome to the\nUltimate Quiz Challenge!", style="H1.TLabel",
                  anchor="center", justify="center").pack(pady=(28,8), padx=20)
        ttk.Label(card, text="Test your knowledge and see your score.",
                  style="Muted.TLabel", wraplength=340, anchor="center", justify="center").pack(pady=(0,24), padx=20)
        ttk.Button(card, text="Start Quiz", command=self.start_quiz).pack(pady=(0, 24), ipadx=8)

    # ---------- Quiz ----------
    def start_quiz(self):
        self.questions = random.sample(QUESTION_BANK, k=len(QUESTION_BANK))
        self.idx = 0; self.score = 0
        self.runtime = [{"shown_options": None,"correct_shown_index": None,"user_answer": -1}
                        for _ in self.questions]
        self.times_per_question = []
        self.lifeline_5050 = 1; self.lifeline_hint = 1; self.lifeline_skip = 1
        self.show_question()

    def _prepare_shuffled_options(self, q_index):
        q = self.questions[q_index]
        opts = [(t, i) for i, t in enumerate(q["options"])]
        random.shuffle(opts)
        shown = opts
        orig_correct = q["answer"]
        corr_shown = next(i for i, (_, oi) in enumerate(shown) if oi == orig_correct)
        self.runtime[q_index]["shown_options"] = shown
        self.runtime[q_index]["correct_shown_index"] = corr_shown

    def show_question(self):
        self._clear_content()
        self.header_title.config(text="Quiz")
        self._highlight_nav("Quiz")
        self.back_btn.pack(side="left")

        total = len(self.questions)
        if self.runtime[self.idx]["shown_options"] is None:
            self._prepare_shuffled_options(self.idx)

        qn = self.questions[self.idx]
        shown = self.runtime[self.idx]["shown_options"]
        corr = self.runtime[self.idx]["correct_shown_index"]

        head = tk.Frame(self.content, bg=self.c_bg); head.pack(fill="x")
        ttk.Label(head, text=f"Question {self.idx+1} of {total}", style="Muted.TLabel").pack(anchor="w", pady=(6,4))
        p = ttk.Progressbar(head, style="blue.Horizontal.TProgressbar", orient="horizontal", length=360, mode="determinate")
        p["maximum"]=total; p["value"]=self.idx+0.001; p.pack(fill="x")

        timer_row = tk.Frame(self.content, bg=self.c_bg); timer_row.pack(fill="x", pady=(6,0))
        ttk.Label(timer_row, text="Time left:", style="Muted.TLabel").pack(side="left")
        self.timer_label = ttk.Label(timer_row, text="", style="H2.TLabel"); self.timer_label.pack(side="left", padx=8)

        card = ttk.Frame(self.content, style="Card.TFrame"); card.pack(fill="x", pady=12)
        ttk.Label(card, text=qn["q"], style="H2.TLabel", wraplength=340, justify="left").pack(anchor="w", padx=16, pady=(16,10))

        self.sel = tk.IntVar(value=-1)
        self.option_widgets = []
        for i, (text, _) in enumerate(shown):
            opt_card = tk.Frame(card, bg=self.c_card, highlightthickness=1, highlightcolor=self.c_border,
                                highlightbackground=self.c_border)
            opt_card.pack(fill="x", padx=12, pady=6)
            rb = ttk.Radiobutton(opt_card, text=text, value=i, variable=self.sel)
            rb.pack(anchor="w", padx=12, pady=10)
            self.option_widgets.append((opt_card, rb))

        self.hint_var = tk.StringVar(value="")
        self.hint_label = ttk.Label(card, textvariable=self.hint_var, style="Muted.TLabel", wraplength=340)

        tools = tk.Frame(self.content, bg=self.c_bg); tools.pack(fill="x", pady=(6,0))
        self.btn_5050 = ttk.Button(tools, text=f"50/50 ({self.lifeline_5050})", style="Ghost.TButton",
                                   command=lambda: self.use_5050(corr))
        self.btn_5050.pack(side="left", expand=True, fill="x", padx=4)
        self.btn_hint = ttk.Button(tools, text=f"Hint ({self.lifeline_hint})", style="Ghost.TButton",
                                   command=lambda: self.use_hint(qn["hint"]))
        self.btn_hint.pack(side="left", expand=True, fill="x", padx=4)
        self.btn_skip = ttk.Button(tools, text=f"Skip ({self.lifeline_skip})", style="Ghost.TButton",
                                   command=self.use_skip)
        self.btn_skip.pack(side="left", expand=True, fill="x", padx=4)

        bottom = tk.Frame(self.content, bg=self.c_bg); bottom.pack(fill="x", pady=(12,0))
        ttk.Button(bottom, text="Submit Answer", command=self._submit_current).pack(fill="x")

        self.time_used_current = 0
        self._start_question_timer(self.question_timer_secs)

    # ---------- Timer ----------
    def _start_question_timer(self, secs):
        self.remaining = secs
        def tick():
            self.timer_label.config(text=f"{self.remaining}s")
            if self.remaining <= 0:
                self.runtime[self.idx]["user_answer"] = -1
                self.times_per_question.append(self.time_used_current)
                self.idx += 1
                if self.idx < len(self.questions): self.show_question()
                else: self._recompute_score_and_show()
                return
            self.remaining -= 1
            self.time_used_current += 1
            self.timer_job = self.after(1000, tick)
        tick()

    # ---------- Lifelines ----------
    def use_5050(self, correct_idx):
        if self.lifeline_5050 <= 0: return
        wrong_indices = [i for i in range(len(self.option_widgets)) if i != correct_idx]
        to_hide = random.sample(wrong_indices, k=min(2, len(wrong_indices)))
        for i in to_hide:
            card, rb = self.option_widgets[i]
            rb.state(["disabled"])
            rb.configure(text=rb.cget("text") + "  (removed)")
        self.lifeline_5050 -= 1
        self.btn_5050.config(text=f"50/50 ({self.lifeline_5050})", state=("disabled" if self.lifeline_5050==0 else "normal"))

    def use_hint(self, hint_text):
        if self.lifeline_hint <= 0: return
        self.hint_var.set("Hint: " + hint_text)
        self.hint_label.pack(anchor="w", padx=16, pady=(4,12))
        self.lifeline_hint -= 1
        self.btn_hint.config(text=f"Hint ({self.lifeline_hint})", state=("disabled" if self.lifeline_hint==0 else "normal"))

    def use_skip(self):
        if self.lifeline_skip <= 0: return
        if self.timer_job:
            self.after_cancel(self.timer_job); self.timer_job = None
        self.times_per_question.append(self.time_used_current)
        self.runtime[self.idx]["user_answer"] = -1
        self.lifeline_skip -= 1
        self.idx += 1
        if self.idx < len(self.questions): self.show_question()
        else: self._recompute_score_and_show()

    # ---------- Submit / Score / Review ----------
    def _submit_current(self):
        sel = self.sel.get()
        if sel == -1:
            messagebox.showwarning("No Answer", "Please select an option or use Skip.")
            return
        if self.timer_job:
            self.after_cancel(self.timer_job); self.timer_job = None
        self.runtime[self.idx]["user_answer"] = sel
        self.times_per_question.append(self.time_used_current)

        self.idx += 1
        if self.idx < len(self.questions):
            self.show_question()
        else:
            self._recompute_score_and_show()

    def _recompute_score_and_show(self):
        self.score = 0
        for i, r in enumerate(self.runtime):
            if r["user_answer"] == r["correct_shown_index"]:
                self.score += 1
        self.show_score()

    def show_score(self):
        self._clear_content()
        self.header_title.config(text="Quiz Results")
        self._highlight_nav("Quiz")

        total = len(self.questions)
        card = ttk.Frame(self.content, style="Card.TFrame"); card.pack(fill="x", pady=12)
        ttk.Label(card, text="Congratulations!", style="H1.TLabel").pack(pady=(20,4))
        ttk.Label(card, text="You've completed the quiz. Here's your score:",
                  style="Muted.TLabel").pack(pady=(0,8))
        tk.Label(card, text=f"{self.score} / {total}", bg=self.c_card, fg="white",
                 font=("Inter", 36, "bold")).pack(pady=(8,24))

        btns = tk.Frame(card, bg=self.c_card); btns.pack(pady=(8,20), fill="x")
        ttk.Button(btns, text="Retake Quiz", command=self.start_quiz).pack(fill="x", padx=18, pady=6)
        ttk.Button(btns, text="View Answers", style="Ghost.TButton", command=self._view_answers).pack(
            fill="x", padx=18, pady=6)
        ttk.Button(btns, text="Exit", style="Ghost.TButton", command=self.destroy).pack(
            fill="x", padx=18, pady=(6,0))

    def _view_answers(self):
        top = tk.Toplevel(self); top.title("Review Answers")
        top.configure(bg=self.c_bg); top.geometry("440x640")

        canvas = tk.Canvas(top, bg=self.c_bg, highlightthickness=0); canvas.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(top, orient="vertical", command=canvas.yview); scroll.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scroll.set)
        frame = tk.Frame(canvas, bg=self.c_bg); canvas.create_window((0,0), window=frame, anchor="nw")

        for i, q in enumerate(self.questions):
            r = self.runtime[i]
            card = ttk.Frame(frame, style="Card.TFrame"); card.pack(fill="x", padx=12, pady=8)

            ttk.Label(card, text=f"Q{i+1}. {q['q']}", style="H2.TLabel", wraplength=360).pack(
                anchor="w", padx=12, pady=(12,6))

            for j, (text, _) in enumerate(r["shown_options"]):
                row = tk.Frame(card, bg=self.c_card); row.pack(fill="x", padx=10, pady=2)
                color = self.c_muted; prefix = ""
                if j == r["correct_shown_index"]:
                    color = self.c_success; prefix = "✓ "
                if j == r["user_answer"] and r["user_answer"] != r["correct_shown_index"]:
                    color = self.c_danger; prefix = "✕ "
                tk.Label(row, text=prefix+text, bg=self.c_card, fg=color, wraplength=330, justify="left").pack(
                    side="left", padx=8, pady=4)

            t_used = self.times_per_question[i] if i < len(self.times_per_question) else 0
            ttk.Label(card, text=f"Time used: {t_used}s", style="Muted.TLabel").pack(anchor="w", padx=12, pady=(6,2))
            ttk.Label(card, text="Explanation: " + q["explanation"], style="Muted.TLabel",
                      wraplength=360).pack(anchor="w", padx=12, pady=(0,12))

        frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    def _open_settings(self):
        messagebox.showinfo("Settings", "Settings screen is a placeholder in this prototype.")

    def _on_back(self):
        self.show_start()

if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
