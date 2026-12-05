
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import joblib
import os
import re
import random
import string
import time
from datetime import datetime

# =====================================================
# PHISHGUARD - NEON CYBERSECURITY EMAIL DETECTOR
# =====================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ---------------- CONFIGURATION ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(MODEL_DIR, "best_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")

# ---------------- COLORS ----------------

COLORS = {
    "BG": "#05070a",
    "SIDEBAR": "#0c0f16",
    "CARD": "#131720",
    "GREEN": "#00ff9d",
    "RED": "#ff4d4d",
    "BLUE": "#00d4ff",
    "WHITE": "#ffffff",
    "GREY": "#778399",
    "YELLOW": "#ffcc00"
}

# ---------------- LOAD ML MODELS ----------------

model = None
vectorizer = None
MODEL_ERROR = None

try:
    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

except Exception as e:
    MODEL_ERROR = str(e)
    print("MODEL LOADING ERROR:", e)


# ---------------- PREPROCESSING ----------------

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# =====================================================
# MAIN APPLICATION
# =====================================================

class PhishGuard(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("PHISHGUARD :: NEON PROTOCOL")
        self.geometry("1350x850")
        self.minsize(1050, 700)

        self.configure(fg_color=COLORS["BG"])

        self.history = []
        self.total_scans = 0
        self.phishing_count = 0
        self.genuine_count = 0

        self.scanning = False
        self.scan_frame = 0
        self.page_token = 0

        self.stat_labels = {}

        self.create_layout()
        self.show_dashboard()

    # =================================================
    # LAYOUT
    # =================================================

    def create_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=COLORS["SIDEBAR"]
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="PHISHGUARD",
            font=("Courier New", 27, "bold"),
            text_color=COLORS["GREEN"]
        )

        self.logo_label.pack(pady=(40, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="NEON PROTOCOL v1.0",
            font=("Consolas", 10),
            text_color=COLORS["GREY"]
        ).pack(pady=(0, 40))

        self.animate_logo()

        self.add_nav("▣  DASHBOARD", self.show_dashboard)
        self.add_nav("⌕  EMAIL SCANNER", self.show_scanner)
        self.add_nav("◷  SCAN HISTORY", self.show_history)

        ctk.CTkLabel(
            self.sidebar,
            text="SYSTEM STATUS",
            font=("Consolas", 11, "bold"),
            text_color=COLORS["GREY"]
        ).pack(side="bottom", pady=(0, 5))

        self.sidebar_status = ctk.CTkLabel(
            self.sidebar,
            text="● ONLINE",
            font=("Consolas", 13, "bold"),
            text_color=COLORS["GREEN"]
        )

        self.sidebar_status.pack(side="bottom", pady=(0, 30))

        self.main = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=COLORS["BG"]
        )

        self.main.pack(side="right", fill="both", expand=True)

    # =================================================
    # SIDEBAR
    # =================================================

    def add_nav(self, text, command):

        btn = ctk.CTkButton(
            self.sidebar,
            text=text,
            command=command,
            height=48,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLORS["CARD"],
            text_color=COLORS["WHITE"],
            anchor="w",
            font=("Consolas", 14)
        )

        btn.pack(fill="x", padx=15, pady=7)

    def animate_logo(self):

        if not self.winfo_exists():
            return

        color = (
            COLORS["RED"]
            if random.random() < 0.08
            else COLORS["GREEN"]
        )

        self.logo_label.configure(text_color=color)

        self.after(500, self.animate_logo)

    # =================================================
    # COMMON FUNCTIONS
    # =================================================

    def clear_main(self):

        self.page_token += 1

        for widget in self.main.winfo_children():
            widget.destroy()

        self.stat_labels = {}

    def create_heading(self, title, subtitle):

        ctk.CTkLabel(
            self.main,
            text=title,
            font=("Courier New", 30, "bold"),
            text_color=COLORS["GREEN"]
        ).pack(anchor="w", padx=40, pady=(35, 5))

        ctk.CTkLabel(
            self.main,
            text=subtitle,
            font=("Consolas", 12),
            text_color=COLORS["GREY"]
        ).pack(anchor="w", padx=40, pady=(0, 25))

    # =================================================
    # DASHBOARD
    # =================================================

    def show_dashboard(self):

        self.clear_main()

        self.create_heading(
            "SYSTEM DASHBOARD",
            "PHISHGUARD // INTELLIGENCE AND THREAT MONITORING"
        )

        # Statistics

        stats_frame = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x", padx=30, pady=15)

        stats = [
            ("TOTAL SCANS", "total", COLORS["BLUE"]),
            ("PHISHING DETECTED", "phishing", COLORS["RED"]),
            ("GENUINE EMAILS", "genuine", COLORS["GREEN"])
        ]

        for title, key, color in stats:

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=COLORS["CARD"],
                corner_radius=15,
                height=130
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=10
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Consolas", 12, "bold"),
                text_color=COLORS["GREY"]
            ).pack(pady=(22, 8))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Courier New", 30, "bold"),
                text_color=color
            )

            value.pack()

            self.stat_labels[key] = value

        self.update_dashboard_stats()

        # System status

        status_card = ctk.CTkFrame(
            self.main,
            fg_color=COLORS["CARD"],
            corner_radius=15
        )

        status_card.pack(
            fill="x",
            padx=40,
            pady=25
        )

        ctk.CTkLabel(
            status_card,
            text="◈  SECURITY ENGINE STATUS",
            font=("Consolas", 17, "bold"),
            text_color=COLORS["GREEN"]
        ).pack(anchor="w", padx=25, pady=(20, 10))

        if model is not None and vectorizer is not None:
            model_status = "MACHINE LEARNING MODEL :: LOADED"
            model_color = COLORS["GREEN"]
        else:
            model_status = "MACHINE LEARNING MODEL :: ERROR"
            model_color = COLORS["RED"]

        ctk.CTkLabel(
            status_card,
            text=model_status,
            font=("Consolas", 13),
            text_color=model_color
        ).pack(anchor="w", padx=25, pady=5)

        ctk.CTkLabel(
            status_card,
            text="ALGORITHM :: LOGISTIC REGRESSION",
            font=("Consolas", 13),
            text_color=COLORS["BLUE"]
        ).pack(anchor="w", padx=25, pady=5)

        ctk.CTkLabel(
            status_card,
            text="FEATURE EXTRACTION :: TF-IDF",
            font=("Consolas", 13),
            text_color=COLORS["BLUE"]
        ).pack(anchor="w", padx=25, pady=(5, 20))

        # Data stream

        ctk.CTkLabel(
            self.main,
            text="LIVE SYSTEM ACTIVITY",
            font=("Consolas", 17, "bold"),
            text_color=COLORS["GREEN"]
        ).pack(anchor="w", padx=45, pady=(10, 5))

        self.stream_box = ctk.CTkTextbox(
            self.main,
            height=170,
            fg_color="#000000",
            text_color=COLORS["BLUE"],
            font=("Consolas", 12),
            corner_radius=10
        )

        self.stream_box.pack(fill="x", padx=40, pady=10)

        self.stream_box.configure(state="disabled")

        token = self.page_token
        self.run_data_stream(token)

    def update_dashboard_stats(self):

        values = {
            "total": self.total_scans,
            "phishing": self.phishing_count,
            "genuine": self.genuine_count
        }

        for key, value in values.items():

            if key in self.stat_labels:

                try:
                    self.stat_labels[key].configure(
                        text=str(value)
                    )
                except tk.TclError:
                    pass

    # =================================================
    # LIVE DATA STREAM
    # =================================================

    def run_data_stream(self, token):

        if token != self.page_token:
            return

        try:

            messages = [
                "SYSTEM MONITOR :: ACTIVE",
                "NETWORK ANALYSIS :: READY",
                "THREAT DETECTION ENGINE :: ONLINE",
                "TF-IDF VECTORIZER :: READY",
                "MACHINE LEARNING ENGINE :: READY",
                "SECURITY MONITORING :: ACTIVE"
            ]

            message = random.choice(messages)

            self.stream_box.configure(state="normal")

            self.stream_box.insert(
                "end",
                f"[{datetime.now().strftime('%H:%M:%S')}] "
                f"{message}\n"
            )

            self.stream_box.see("end")

            # Keep only recent messages
            lines = int(self.stream_box.index("end-1c").split(".")[0])

            if lines > 15:
                self.stream_box.delete("1.0", "2.0")

            self.stream_box.configure(state="disabled")

            self.after(
                1200,
                lambda: self.run_data_stream(token)
            )

        except tk.TclError:
            pass

    # =================================================
    # EMAIL SCANNER
    # =================================================

    def show_scanner(self):

        self.clear_main()

        self.create_heading(
            "EMAIL THREAT SCANNER",
            "ANALYZE EMAIL CONTENT USING YOUR TRAINED ML MODEL"
        )

        # Input area

        input_card = ctk.CTkFrame(
            self.main,
            fg_color=COLORS["CARD"],
            corner_radius=15
        )

        input_card.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=10
        )

        ctk.CTkLabel(
            input_card,
            text="ENTER EMAIL CONTENT",
            font=("Consolas", 17, "bold"),
            text_color=COLORS["BLUE"]
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.email_box = ctk.CTkTextbox(
            input_card,
            height=230,
            fg_color="#080b11",
            text_color=COLORS["WHITE"],
            font=("Consolas", 13),
            border_color=COLORS["BLUE"],
            border_width=1,
            corner_radius=10
        )

        self.email_box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # Upload and clear buttons

        utility_frame = ctk.CTkFrame(
            input_card,
            fg_color="transparent"
        )

        utility_frame.pack(fill="x", padx=25, pady=10)

        ctk.CTkButton(
            utility_frame,
            text="UPLOAD EMAIL .TXT",
            command=self.upload_email,
            fg_color=COLORS["SIDEBAR"],
            hover_color=COLORS["BLUE"],
            text_color=COLORS["WHITE"]
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            utility_frame,
            text="CLEAR INPUT",
            command=self.clear_email,
            fg_color=COLORS["SIDEBAR"],
            hover_color=COLORS["RED"],
            text_color=COLORS["WHITE"]
        ).pack(side="left")

        # Scan button

        self.scan_btn = ctk.CTkButton(
            input_card,
            text="⚡ EXECUTE THREAT SCAN",
            command=self.start_scan,
            height=55,
            fg_color=COLORS["BLUE"],
            hover_color="#009dbd",
            text_color=COLORS["BG"],
            font=("Courier New", 18, "bold"),
            corner_radius=10
        )

        self.scan_btn.pack(
            fill="x",
            padx=25,
            pady=15
        )

        # Animation label

        self.result_lbl = ctk.CTkLabel(
            self.main,
            text="AWAITING EMAIL INPUT...",
            font=("Courier New", 20, "bold"),
            text_color=COLORS["GREY"]
        )

        self.result_lbl.pack(pady=(15, 5))

        self.confidence_lbl = ctk.CTkLabel(
            self.main,
            text="CONFIDENCE SCORE :: --",
            font=("Consolas", 14),
            text_color=COLORS["BLUE"]
        )

        self.confidence_lbl.pack(pady=(5, 20))

    # =================================================
    # UPLOAD EMAIL
    # =================================================

    def upload_email(self):

        file_path = filedialog.askopenfilename(
            title="Select Email File",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="replace"
            ) as file:

                content = file.read()

            self.email_box.delete("1.0", "end")
            self.email_box.insert("1.0", content)

        except Exception as e:

            messagebox.showerror(
                "FILE ERROR",
                str(e)
            )

    def clear_email(self):

        self.email_box.delete("1.0", "end")

        self.result_lbl.configure(
            text="AWAITING EMAIL INPUT...",
            text_color=COLORS["GREY"]
        )

        self.confidence_lbl.configure(
            text="CONFIDENCE SCORE :: --"
        )

    # =================================================
    # SCAN ANIMATION
    # =================================================

    def start_scan(self):

        if self.scanning:
            return

        if model is None or vectorizer is None:

            messagebox.showerror(
                "MODEL ERROR",
                f"Could not load ML model.\n{MODEL_ERROR or 'Unknown error'}"
            )

            return

        email = self.email_box.get(
            "1.0",
            "end"
        ).strip()

        if not email:

            messagebox.showwarning(
                "EMPTY INPUT",
                "Please enter an email before scanning."
            )

            return

        self.scanning = True
        self.scan_frame = 0

        self.scan_btn.configure(state="disabled")

        self.result_lbl.configure(
            text="INITIALIZING SECURITY SCAN...",
            text_color=COLORS["BLUE"]
        )

        self.confidence_lbl.configure(
            text="CONFIDENCE SCORE :: CALCULATING..."
        )

        self.glitch_animation(email)

    def glitch_animation(self, email):

        if not self.scanning:
            return

        chars = string.ascii_uppercase + string.digits

        random_text = "".join(
            random.choice(chars)
            for _ in range(18)
        )

        color = (
            COLORS["RED"]
            if self.scan_frame % 2 == 0
            else COLORS["GREEN"]
        )

        self.result_lbl.configure(
            text=f"SCANNING :: {random_text}",
            text_color=color
        )

        self.scan_frame += 1

        if self.scan_frame < 15:

            self.after(
                100,
                lambda: self.glitch_animation(email)
            )

        else:

            self.perform_detection(email)

    # =================================================
    # MACHINE LEARNING DETECTION
    # =================================================

    def perform_detection(self, email):

        try:

            # Preprocessing
            cleaned = clean_text(email)

            # TF-IDF feature extraction
            features = vectorizer.transform([cleaned])

            # Logistic Regression prediction
            prediction = model.predict(features)[0]

            # Assumption: 1 = phishing, 0 = genuine
            if prediction == 1 or str(prediction).lower() in (
                "phishing",
                "spam",
                "1"
            ):

                status = "PHISHING DETECTED"
                color = COLORS["RED"]
                result_type = "PHISHING"

            else:

                status = "GENUINE EMAIL"
                color = COLORS["GREEN"]
                result_type = "GENUINE"

            # Calculate prediction confidence
            confidence = None

            if hasattr(model, "predict_proba"):

                probabilities = model.predict_proba(features)[0]

                classes = list(model.classes_)

                predicted_index = classes.index(prediction)

                confidence = float(
                    probabilities[predicted_index]
                ) * 100

            # Update counters
            self.total_scans += 1

            if result_type == "PHISHING":
                self.phishing_count += 1
            else:
                self.genuine_count += 1

            # Save scan history
            record = {
                "time": datetime.now().strftime(
                    "%d-%m-%Y %H:%M:%S"
                ),
                "result": result_type,
                "confidence": confidence,
                "preview": email[:100].replace("\n", " ")
            }

            self.history.insert(0, record)

            # Display result
            self.result_lbl.configure(
                text=f"RESULT :: {status}",
                text_color=color
            )

            if confidence is not None:

                self.confidence_lbl.configure(
                    text=f"CONFIDENCE SCORE :: {confidence:.2f}%"
                )

            else:

                self.confidence_lbl.configure(
                    text="CONFIDENCE SCORE :: NOT AVAILABLE"
                )

            self.update_dashboard_stats()

        except Exception as e:

            messagebox.showerror(
                "DETECTION ERROR",
                f"Could not analyze this email:\n{e}"
            )

            self.result_lbl.configure(
                text="SCAN FAILED",
                text_color=COLORS["RED"]
            )

        finally:

            self.scanning = False

            self.scan_btn.configure(
                state="normal"
            )

    # =================================================
    # DETECTION HISTORY
    # =================================================

    def show_history(self):

        self.clear_main()

        self.create_heading(
            "DETECTION HISTORY",
            "PREVIOUS EMAIL ANALYSIS AND SECURITY RESULTS"
        )

        # Statistics

        ctk.CTkLabel(
            self.main,
            text=(
                f"TOTAL SCANS: {self.total_scans}     |     "
                f"PHISHING: {self.phishing_count}     |     "
                f"GENUINE: {self.genuine_count}"
            ),
            font=("Consolas", 14, "bold"),
            text_color=COLORS["BLUE"]
        ).pack(anchor="w", padx=45, pady=15)

        history_box = ctk.CTkTextbox(
            self.main,
            fg_color=COLORS["CARD"],
            text_color=COLORS["WHITE"],
            font=("Consolas", 12),
            corner_radius=12
        )

        history_box.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=15
        )

        if not self.history:

            history_box.insert(
                "end",
                "\n\n          NO DETECTION RECORDS FOUND.\n"
                "          RUN YOUR FIRST EMAIL SCAN."
            )

        else:

            for index, record in enumerate(self.history, 1):

                history_box.insert(
                    "end",
                    f"\n{'=' * 65}\n"
                    f"SCAN NUMBER :: {index}\n"
                    f"DATE        :: {record['time']}\n"
                    f"RESULT      :: {record['result']}\n"
                )

                confidence = record["confidence"]

                if confidence is not None:

                    history_box.insert(
                        "end",
                        f"CONFIDENCE  :: {confidence:.2f}%\n"
                    )

                history_box.insert(
                    "end",
                    f"EMAIL       :: {record['preview']}\n"
                )

        history_box.configure(state="disabled")

        ctk.CTkButton(
            self.main,
            text="CLEAR HISTORY",
            command=self.clear_history,
            fg_color=COLORS["RED"],
            hover_color="#bb2222",
            text_color=COLORS["WHITE"],
            height=40
        ).pack(anchor="e", padx=45, pady=15)

    def clear_history(self):

        self.history.clear()

        self.total_scans = 0
        self.phishing_count = 0
        self.genuine_count = 0

        self.show_history()
        self.update_dashboard_stats()


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    app = PhishGuard()
    app.mainloop()
