import threading
import tkinter as tk
from tkinter import scrolledtext, ttk

from omni_agent.execution.safety import stop_event


class AgentGUI:
    def __init__(self, start_callback):
        """
        start_callback: function(prompt, gui_instance) -> starts the thread
        """
        self.start_callback = start_callback

        self.root = tk.Tk()
        self.root.title("Omni Agent Control")
        self.root.geometry("400x500")
        self.root.attributes("-topmost", True)  # Keep on top

        # Style
        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 12), padding=5)
        style.configure("Big.TButton", font=("Helvetica", 12, "bold"), padding=10)

        # Main Container
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. Status Section (Top)
        self.status_var = tk.StringVar(value="Ready. Waiting for command.")
        self.status_label = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            font=("Helvetica", 10),
            wraplength=380,
        )
        self.status_label.pack(pady=(0, 10), fill=tk.X)

        # 2. Checklist Section (Middle)
        checklist_lbl = ttk.Label(
            main_frame, text="Execution Plan:", font=("Helvetica", 10, "bold")
        )
        checklist_lbl.pack(anchor="w")

        self.checklist_box = scrolledtext.ScrolledText(
            main_frame, height=10, font=("Menlo", 11)
        )
        self.checklist_box.pack(fill=tk.BOTH, expand=True, pady=5)
        self.checklist_box.configure(state="disabled")  # Read-only mostly

        # 3. Input Section (Bottom)
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=10)

        lbl = ttk.Label(input_frame, text="Command:")
        lbl.pack(anchor="w")

        self.prompt_entry = ttk.Entry(input_frame, font=("Helvetica", 12))
        self.prompt_entry.pack(fill=tk.X, pady=5)
        self.prompt_entry.bind("<Return>", lambda e: self.on_run())

        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X)

        self.run_btn = ttk.Button(
            button_frame, text="RUN TASK", command=self.on_run, style="Big.TButton"
        )
        self.run_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.stop_btn = ttk.Button(
            button_frame, text="STOP", command=self.stop_agent, style="Big.TButton"
        )
        self.stop_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        # Handle Window Close
        self.root.protocol("WM_DELETE_WINDOW", self.stop_agent)

        # State
        self.is_running = False

    def on_run(self):
        if self.is_running:
            return

        prompt = self.prompt_entry.get().strip()
        if not prompt:
            self.update_status("Please enter a command.")
            return

        self.is_running = True
        self.run_btn.config(state="disabled")
        self.prompt_entry.config(state="disabled")
        self.update_status(f"Generating plan for: {prompt}...")

        # Start background thread
        threading.Thread(
            target=lambda: self.start_callback(prompt, self), daemon=True
        ).start()

    def update_checklist(self, items):
        """
        Populate the plan view.
        """
        self.root.after(0, lambda: self._update_list_ui(items))

    def _update_list_ui(self, items):
        self.checklist_box.configure(state="normal")
        self.checklist_box.delete("1.0", tk.END)
        for i, item in enumerate(items, 1):
            self.checklist_box.insert(tk.END, f"{i}. {item}\n")
        self.checklist_box.configure(state="disabled")

    def mark_active_step(self, step_index):
        # Could implement highlighting line by line here
        pass

    def stop_agent(self):
        self.status_var.set("Stopping...")
        stop_event.set()
        self.root.after(1000, self.reset_ui)

    def reset_ui(self):
        stop_event.clear()  # Reset for next run
        self.is_running = False
        self.run_btn.config(state="normal")
        self.prompt_entry.config(state="normal")
        self.status_var.set("Ready.")

    def update_status(self, text):
        clean_text = text.replace("\n", " ").strip()
        if len(clean_text) > 60:
            clean_text = clean_text[:57] + "..."
        self.root.after(0, lambda: self.status_var.set(clean_text))

    def run(self):
        self.root.mainloop()
