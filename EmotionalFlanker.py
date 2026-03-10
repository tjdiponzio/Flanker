import tkinter as tk
from tkinter import messagebox
import time
import random

# Stimuli definition
Flankers = [
    ("😊😊😊😊😊", "s", "SmileCongruent"), ("😒😒😊😒😒", "s", "SmileIncongruent"),
    ("😊😊😒😊😊", "f", "FrownIncongruent"), ("😒😒😒😒😒", "f", "FrownCongruent")
]

trials = Flankers * 25
random.shuffle(trials)


class FlankerExperiment:
    def __init__(self, root):
        self.root = root
        self.root.title("Flanker Task")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="black")

        self.results = []
        self.trial_index = 0
        self.start_time = 0
        self.is_accepting_input = False
        self.experiment_started = False
        self.timeout_id = None

        self.TIME_LIMIT = 1500  # 1.5 seconds

        self.display_label = tk.Label(
            root,
            text="FLANKER TASK\n\n"
                 "t4Tt20q23t329Focus on the middle face.\n"
                 "'S' = 😊 \n'F' = 😒\n\nPress any key to start.",
            fg="white", bg="black", font=("Arial", 32)
        )
        self.display_label.pack(expand=True)

        self.root.bind("<Key>", self.process_keypress)

    def process_keypress(self, event):
        key = event.char.lower()

        if key == 'q':
            if self.timeout_id: self.root.after_cancel(self.timeout_id)
            self.end_experiment()
            return

        if not self.experiment_started:
            self.experiment_started = True
            self.run_next_trial()
            return

        if self.is_accepting_input and key in ['s', 'f']:
            if self.timeout_id:
                self.root.after_cancel(self.timeout_id)

            rt = (time.time() - self.start_time) * 1000
            _, correct_key, cond = trials[self.trial_index]

            if key == correct_key:
                self.display_feedback("CORRECT", "#00FF00", rt, 1, cond)
            else:
                self.display_feedback("INCORRECT", "#FF3333", rt, 0, cond)

    def handle_timeout(self):
        if self.is_accepting_input:
            _, _, cond = trials[self.trial_index]
            self.display_feedback("TOO SLOW!", "#FF3333", self.TIME_LIMIT, 0, cond)

    def display_feedback(self, msg, color, rt, accuracy, cond):
        self.is_accepting_input = False
        self.results.append((cond, rt, accuracy))
        self.trial_index += 1

        # Show feedback
        self.display_label.config(text=msg, fg=color, font=("Arial", 60, "bold"))
        # Wait 800ms before starting the next trial cycle
        self.root.after(800, self.run_next_trial)

    def run_next_trial(self):
        if self.trial_index >= len(trials):
            self.end_experiment()
            return

        # 1. Fixation Cross
        self.display_label.config(text="+", fg="white", font=("Arial", 80))
        # Wait 700ms then show stimulus
        self.root.after(700, self.show_stimulus)

    def show_stimulus(self):
        word_text, _, _ = trials[self.trial_index]
        self.display_label.config(text=word_text, fg="white", font=("Arial", 72, "bold"))

        self.start_time = time.time()
        self.is_accepting_input = True
        self.timeout_id = self.root.after(self.TIME_LIMIT, self.handle_timeout)

    def end_experiment(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.show_results_page()

    def show_results_page(self):
        res_frame = tk.Frame(self.root, bg="black")
        res_frame.pack(expand=True, fill="both")

        tk.Label(res_frame, text="TASK RESULTS", fg="#00FF00", bg="black", font=("Arial", 28, "bold")).pack(pady=40)

        for cond in ["SmileCongruent", "SmileIncongruent", "SmileCongruent", "SmileIncongruent"]:
            data = [r for r in self.results if r[0] == cond]
            correct_rts = [r[1] for r in data if r[2] == 1]
            avg_rt = sum(correct_rts) / len(correct_rts) if correct_rts else 0
            acc = (sum(r[2] for r in data) / len(data) * 100) if data else 0

            row = f"{cond:<15} | RT: {avg_rt:>7.2f}ms | Acc: {acc:>5.1f}%"
            tk.Label(res_frame, text=row, fg="white", bg="black", font=("Courier", 18)).pack(pady=10)

        tk.Button(res_frame, text="EXIT", command=self.root.destroy, width=20).pack(pady=40)


if __name__ == "__main__":
    root = tk.Tk()
    app = FlankerExperiment(root)
    root.mainloop()