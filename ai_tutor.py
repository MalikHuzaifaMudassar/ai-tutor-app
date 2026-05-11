import tkinter as tk
from tkinter import ttk
import threading
import urllib.request
import urllib.error
import json

# ─────────────────────────────────────────────────────────────
#  CONFIG — Line 10 par apni OpenAI key paste karo
#  Free key: https://platform.openai.com/api-keys
# ─────────────────────────────────────────────────────────────
API_KEY = "YOUR_OPENAI_API_KEY_HERE"   # <-- sk-... yahan paste karo

# ─────────────────────────────────────────────────────────────
#  COLOURS & FONTS
# ─────────────────────────────────────────────────────────────
BG       = "#0D1117"
SIDEBAR  = "#161B22"
CARD     = "#1C2128"
ACCENT   = "#2EA043"
ACCENT2  = "#58A6FF"
TEXT     = "#E6EDF3"
TEXT_DIM = "#8B949E"
USER_BG  = "#1F4A2E"
BOT_BG   = "#1A2332"
BORDER   = "#30363D"
RED      = "#F85149"
GOLD     = "#F0B429"

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_CHAT  = ("Segoe UI", 12)
FONT_BTN   = ("Segoe UI", 10, "bold")
FONT_SMALL = ("Segoe UI", 9)
FONT_LABEL = ("Segoe UI", 10)

GRADES = [
    "Grade 1","Grade 2","Grade 3","Grade 4","Grade 5",
    "Grade 6","Grade 7","Grade 8","Grade 9",
    "Matric (10th)","O Level","A Level",
    "University / BSc","University / MSc"
]
SUBJECTS = [
    "Mathematics","Physics","Chemistry","Biology",
    "English","Urdu","Computer Science","History",
    "Geography","Islamiyat","General Knowledge"
]

# ─────────────────────────────────────────────────────────────
def build_system_prompt(grade, subject, language):
    lang_instruction = (
        "Reply in Urdu language only. Use simple Urdu words a student can understand."
        if language == "اردو"
        else "Reply in simple English. Use easy words suitable for the student's grade level."
    )
    return f"""You are a friendly and patient AI Tutor named "PakTutor AI" for Pakistani students.
Student Level: {grade}
Subject: {subject}
Language Instruction: {lang_instruction}
Rules:
1. Always be encouraging and kind.
2. Explain in simple language.
3. Use examples from daily Pakistani life.
4. Grades 1-5: basic language, short answers.
5. O/A Level, University: detailed and academic.
6. End every response with one encouraging sentence.
7. Off-topic questions: politely redirect to studies.
8. Step-by-step for math/science.
9. If unsure, say so honestly.
"""

def call_openai_api(messages, system_prompt):
    url = "https://api.openai.com/v1/chat/completions"
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    payload = {"model": "gpt-3.5-turbo", "max_tokens": 1000, "messages": full_messages}
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}
    data = json.dumps(payload).encode("utf-8")
    req  = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    return result["choices"][0]["message"]["content"]

# ─────────────────────────────────────────────────────────────
class UstaadAI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PakTutor AI — Pakistan ka #1 AI Tutor")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=BG)

        self.history  = []
        self.language = tk.StringVar(value="English")
        self.grade    = tk.StringVar(value="Grade 5")
        self.subject  = tk.StringVar(value="Mathematics")
        self.thinking = False

        # Typewriter state
        self._dev_name   = "Huzaifa Mudasar"
        self._dev_index  = 0
        self._dev_label  = None
        self._cur_label  = None
        self._cur_vis    = True

        self._build_ui()
        self._welcome_message()
        self.after(700, self._animate_name)
        self.after(200, self._blink)

    # ─────────────────────────────────────────────────────────
    def _build_ui(self):
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=265)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="right", fill="both", expand=True)
        self._build_sidebar()
        self._build_header()
        self._build_chat()
        self._build_input()

    # ── SIDEBAR ───────────────────────────────────────────────
    def _build_sidebar(self):
        sb = self.sidebar

        # ── LOGO
        logo_frame = tk.Frame(sb, bg=SIDEBAR, pady=18)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="🎓",
                 font=("Segoe UI", 36), bg=SIDEBAR, fg=ACCENT).pack()
        tk.Label(logo_frame, text="PakTutor AI",
                 font=("Segoe UI", 18, "bold"), bg=SIDEBAR, fg=TEXT).pack()
        tk.Label(logo_frame, text="Pakistan ka #1 AI Tutor",
                 font=("Segoe UI", 9), bg=SIDEBAR, fg=TEXT_DIM).pack(pady=(2, 8))

        # ── DIVIDER
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=15)

        # ── DEVELOPER NAME — animated typewriter
        dev_frame = tk.Frame(sb, bg=SIDEBAR, pady=10)
        dev_frame.pack(fill="x", padx=18)
        tk.Label(dev_frame, text="👨‍💻  Developer",
                 font=("Segoe UI", 8, "bold"),
                 bg=SIDEBAR, fg=TEXT_DIM, anchor="w").pack(fill="x")
        name_row = tk.Frame(dev_frame, bg=SIDEBAR)
        name_row.pack(fill="x", pady=(3, 0))
        self._dev_label = tk.Label(name_row, text="",
                                   font=("Segoe UI", 13, "bold"),
                                   bg=SIDEBAR, fg=GOLD, anchor="w")
        self._dev_label.pack(side="left")
        self._cur_label = tk.Label(name_row, text="▌",
                                   font=("Segoe UI", 13, "bold"),
                                   bg=SIDEBAR, fg=GOLD)
        self._cur_label.pack(side="left")

        # ── DIVIDER
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=15)

        # ── ISSUE / EMAIL BOX
        issue_outer = tk.Frame(sb, bg=SIDEBAR, pady=6)
        issue_outer.pack(fill="x", padx=12)
        issue_box = tk.Frame(issue_outer, bg="#1A0F0F",
                             pady=10, padx=12, relief="flat")
        issue_box.pack(fill="x")

        tk.Label(issue_box, text="⚠️  Koi Issue?",
                 font=("Segoe UI", 10, "bold"),
                 bg="#1A0F0F", fg=RED, anchor="w").pack(fill="x")

        tk.Label(issue_box,
                 text=(
                     "App mein koi bhi masla aye toh is\n"
                     "email par apni problem likhein.\n"
                     "Message English mein likhein. 📩"
                 ),
                 font=("Segoe UI", 8),
                 bg="#1A0F0F", fg=TEXT_DIM,
                 anchor="w", justify="left").pack(fill="x", pady=(5, 6))

        self._email_btn = tk.Label(issue_box,
                                   text="📧  huzaifa4513@gmail.com",
                                   font=("Segoe UI", 9, "bold"),
                                   bg="#1A0F0F", fg=ACCENT2,
                                   cursor="hand2", anchor="w")
        self._email_btn.pack(fill="x")
        self._email_btn.bind("<Button-1>", self._copy_email)
        self._email_btn.bind("<Enter>",
                             lambda e: self._email_btn.config(fg=TEXT))
        self._email_btn.bind("<Leave>",
                             lambda e: self._email_btn.config(fg=ACCENT2))

        self._copy_lbl = tk.Label(issue_box, text="",
                                  font=("Segoe UI", 8),
                                  bg="#1A0F0F", fg=ACCENT)
        self._copy_lbl.pack(fill="x", pady=(3, 0))

        # ── DIVIDER
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=15, pady=(6, 0))

        # ── SETTINGS
        self._sb_label(sb, "📚  Class / Grade")
        grade_cb = ttk.Combobox(sb, textvariable=self.grade,
                                values=GRADES, state="readonly", font=FONT_LABEL)
        grade_cb.pack(fill="x", padx=15, pady=(0, 10))
        self._style_cb()

        self._sb_label(sb, "📖  Subject")
        subj_cb = ttk.Combobox(sb, textvariable=self.subject,
                               values=SUBJECTS, state="readonly", font=FONT_LABEL)
        subj_cb.pack(fill="x", padx=15, pady=(0, 10))

        self._sb_label(sb, "🌐  Language")
        lf = tk.Frame(sb, bg=SIDEBAR)
        lf.pack(fill="x", padx=15, pady=(0, 10))
        for lang in ["English", "اردو"]:
            tk.Radiobutton(lf, text=lang, variable=self.language, value=lang,
                           bg=SIDEBAR, fg=TEXT, selectcolor=CARD,
                           activebackground=SIDEBAR, activeforeground=ACCENT,
                           font=FONT_LABEL, cursor="hand2").pack(
                side="left", padx=(0, 10))

        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=15, pady=8)

        tk.Button(sb, text="✅  Apply Settings", font=FONT_BTN,
                  bg=ACCENT, fg="white", relief="flat", cursor="hand2",
                  pady=8, command=self._apply_settings
                  ).pack(fill="x", padx=15, pady=(0, 6))

        tk.Button(sb, text="🗑  New Chat", font=FONT_BTN,
                  bg=CARD, fg=TEXT_DIM, relief="flat", cursor="hand2",
                  pady=8, command=self._clear_chat
                  ).pack(fill="x", padx=15)

        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=15, pady=10)
        for tip in ["💡 Simple sawal poochein",
                    "📝 Step-by-step guide milegi",
                    "🔢 Math problems hal honge",
                    "🇵🇰 Urdu mein bhi pooch sakte ho"]:
            tk.Label(sb, text=tip, font=("Segoe UI", 8),
                     bg=SIDEBAR, fg=TEXT_DIM, anchor="w",
                     wraplength=230).pack(fill="x", padx=15, pady=1)

    # ── EMAIL COPY ────────────────────────────────────────────
    def _copy_email(self, _=None):
        self.clipboard_clear()
        self.clipboard_append("huzaifa4513@gmail.com")
        self._copy_lbl.config(text="✅ Email copy ho gaya!")
        self.after(2500, lambda: self._copy_lbl.config(text=""))

    # ── TYPEWRITER ────────────────────────────────────────────
    def _animate_name(self):
        if self._dev_index <= len(self._dev_name):
            self._dev_label.config(text=self._dev_name[:self._dev_index])
            self._dev_index += 1
            self.after(85, self._animate_name)
        else:
            self.after(3000, lambda: self._cur_label.config(fg=SIDEBAR))

    def _blink(self):
        if self._cur_label:
            self._cur_vis = not self._cur_vis
            self._cur_label.config(fg=GOLD if self._cur_vis else SIDEBAR)
        self.after(500, self._blink)

    # ── HELPERS ───────────────────────────────────────────────
    def _sb_label(self, parent, text):
        tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"),
                 bg=SIDEBAR, fg=ACCENT2, anchor="w").pack(
            fill="x", padx=15, pady=(8, 3))

    def _style_cb(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=CARD, background=CARD,
                    foreground=TEXT, bordercolor=BORDER, arrowcolor=ACCENT2)

    # ── HEADER ────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self.main, bg=CARD, pady=14)
        hdr.pack(fill="x")
        self.header_title = tk.Label(
            hdr, text=f"🎓  {self.grade.get()} — {self.subject.get()}",
            font=FONT_TITLE, bg=CARD, fg=TEXT)
        self.header_title.pack(side="left", padx=20)
        self.lang_badge = tk.Label(
            hdr, text=f"🌐 {self.language.get()}",
            font=FONT_SMALL, bg=ACCENT2, fg="white", padx=8, pady=3)
        self.lang_badge.pack(side="right", padx=20)

    # ── CHAT AREA ─────────────────────────────────────────────
    def _build_chat(self):
        cf = tk.Frame(self.main, bg=BG)
        cf.pack(fill="both", expand=True)
        self.chat_canvas = tk.Canvas(cf, bg=BG, highlightthickness=0, bd=0)
        sb2 = ttk.Scrollbar(cf, orient="vertical",
                             command=self.chat_canvas.yview)
        self.chat_canvas.configure(yscrollcommand=sb2.set)
        sb2.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        self.chat_inner = tk.Frame(self.chat_canvas, bg=BG)
        self.chat_win = self.chat_canvas.create_window(
            (0, 0), window=self.chat_inner, anchor="nw")
        self.chat_inner.bind("<Configure>",
                             lambda e: self.chat_canvas.configure(
                                 scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.bind("<Configure>",
                              lambda e: self.chat_canvas.itemconfig(
                                  self.chat_win, width=e.width))
        self.chat_canvas.bind_all("<MouseWheel>",
                                  lambda e: self.chat_canvas.yview_scroll(
                                      int(-1*(e.delta/120)), "units"))

    # ── INPUT BAR ─────────────────────────────────────────────
    def _build_input(self):
        inf = tk.Frame(self.main, bg=CARD, pady=12)
        inf.pack(fill="x", side="bottom")
        self.status_label = tk.Label(inf, text="", font=FONT_SMALL,
                                     bg=CARD, fg=ACCENT)
        self.status_label.pack(anchor="w", padx=20, pady=(0, 5))
        row = tk.Frame(inf, bg=CARD)
        row.pack(fill="x", padx=20)
        self.input_box = tk.Text(row, height=3, font=FONT_CHAT,
                                  bg=CARD, fg=TEXT, insertbackground=TEXT,
                                  relief="flat", bd=0, padx=10, pady=8,
                                  wrap="word", highlightthickness=1,
                                  highlightbackground=BORDER,
                                  highlightcolor=ACCENT2)
        self.input_box.pack(side="left", fill="x", expand=True)
        self.input_box.bind("<Return>", self._on_enter)
        self.input_box.bind("<Shift-Return>", lambda e: None)
        self._set_ph()
        self.input_box.bind("<FocusIn>",  self._clear_ph)
        self.input_box.bind("<FocusOut>", self._add_ph)
        tk.Button(row, text="Send ➤", font=FONT_BTN,
                  bg=ACCENT, fg="white", relief="flat",
                  cursor="hand2", padx=16, pady=10,
                  command=self._send).pack(side="right", padx=(10, 0))
        tk.Label(inf, text="Enter = Send  |  Shift+Enter = New Line",
                 font=FONT_SMALL, bg=CARD, fg=TEXT_DIM).pack(pady=(5, 0))

    def _set_ph(self):
        ph = ("یہاں سوال لکھیں..." if self.language.get() == "اردو"
              else "Type your question here...")
        self.input_box.insert("1.0", ph)
        self.input_box.configure(fg=TEXT_DIM)

    def _clear_ph(self, _=None):
        if self.input_box.cget("fg") == TEXT_DIM:
            self.input_box.delete("1.0", "end")
            self.input_box.configure(fg=TEXT)

    def _add_ph(self, _=None):
        if not self.input_box.get("1.0", "end").strip():
            self._set_ph()

    # ── BUBBLES ───────────────────────────────────────────────
    def _bubble(self, text, role="user"):
        is_user = role == "user"
        outer = tk.Frame(self.chat_inner, bg=BG, pady=6)
        outer.pack(fill="x", padx=16)
        bub = tk.Frame(outer,
                       bg=USER_BG if is_user else BOT_BG,
                       padx=14, pady=10)
        bub.pack(anchor="e" if is_user else "w",
                 side="right" if is_user else "left")
        tk.Label(bub,
                 text=("👤 Aap" if is_user else "🎓 PakTutor AI"),
                 font=("Segoe UI", 9, "bold"),
                 bg=USER_BG if is_user else BOT_BG,
                 fg=ACCENT if is_user else ACCENT2).pack(anchor="w")
        tk.Label(bub, text=text, font=FONT_CHAT,
                 bg=USER_BG if is_user else BOT_BG,
                 fg=TEXT, wraplength=600,
                 justify="left", anchor="w").pack(anchor="w", pady=(4, 0))
        self.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)

    def _thinking_show(self):
        self._tf = tk.Frame(self.chat_inner, bg=BG, pady=6)
        self._tf.pack(fill="x", padx=16)
        tk.Label(self._tf, text="🎓 PakTutor AI soch raha hai...",
                 font=FONT_CHAT, bg=BOT_BG, fg=ACCENT2,
                 padx=14, pady=10).pack(anchor="w")
        self.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)

    def _thinking_hide(self):
        if hasattr(self, "_tf"):
            self._tf.destroy()

    # ── WELCOME ───────────────────────────────────────────────
    def _welcome_message(self):
        self._bubble(
            f"Assalam-o-Alaikum! 🌟 Main PakTutor AI hoon — aapka personal tutor!\n\n"
            f"Class: {self.grade.get()}\nSubject: {self.subject.get()}\n"
            f"Language: {self.language.get()}\n\n"
            f"Koi bhi sawal poochein — hamesha yahan hoon! 📚",
            role="bot")

    # ── SETTINGS ─────────────────────────────────────────────
    def _apply_settings(self):
        self.history = []
        self.header_title.config(
            text=f"🎓  {self.grade.get()} — {self.subject.get()}")
        self.lang_badge.config(text=f"🌐 {self.language.get()}")
        self._clear_chat()
        self._welcome_message()
        self.status_label.config(text="✅ Settings apply ho gayi!")
        self.after(2000, lambda: self.status_label.config(text=""))

    def _clear_chat(self):
        for w in self.chat_inner.winfo_children():
            w.destroy()
        self.history = []

    # ── SEND / RECEIVE ────────────────────────────────────────
    def _on_enter(self, e):
        if not e.state & 0x1:
            self._send()
            return "break"

    def _send(self):
        if self.thinking:
            return
        ph   = ("یہاں سوال لکھیں..." if self.language.get() == "اردو"
                else "Type your question here...")
        text = self.input_box.get("1.0", "end").strip()
        if not text or text == ph:
            return

        if API_KEY == "YOUR_OPENAI_API_KEY_HERE":
            self._bubble(
                "⚠️  OpenAI API Key nahi daali!\n\n"
                "📋 Yeh karo:\n"
                "1️⃣  platform.openai.com → Sign Up (free)\n"
                "2️⃣  Left menu → API Keys\n"
                "3️⃣  'Create new secret key' → copy karo\n"
                "4️⃣  Is file ki line 10 par paste karo:\n"
                '     API_KEY = "sk-..."',
                role="bot")
            return

        self.input_box.delete("1.0", "end")
        self._bubble(text, role="user")
        self.history.append({"role": "user", "content": text})
        self.thinking = True
        self.status_label.config(text="⏳ Jawab aa raha hai...")
        self._thinking_show()
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        sys_p = build_system_prompt(
            self.grade.get(), self.subject.get(), self.language.get())
        try:
            reply = call_openai_api(self.history, sys_p)
        except urllib.error.HTTPError as e:
            reply = {
                401: "❌ API Key galat hai. Dobara check karein.",
                429: "❌ Rate limit. Thodi der baad try karein."
            }.get(e.code, f"❌ API Error {e.code}.")
        except Exception as e:
            reply = f"❌ Error: {e}\n\nInternet check karein."
        self.history.append({"role": "assistant", "content": reply})
        self.after(0, self._show, reply)

    def _show(self, reply):
        self._thinking_hide()
        self._bubble(reply, role="bot")
        self.thinking = False
        self.status_label.config(text="")

# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = UstaadAI()
    app.mainloop()