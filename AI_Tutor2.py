import tkinter as tk
from tkinter import scrolledtext, ttk, messagebox, filedialog
import requests, threading, webbrowser, base64

GROQ_API_KEY = "APNI_KEY_YAHAN"
MODEL = "llama-3.3-70b-versatile"
API_URL = "https://api.groq.com/openai/v1/chat/completions"

BG_MAIN="#0f0f1a"; BG_SIDEBAR="#1a1a2e"; BG_CARD="#16213e"; BG_DARK="#0a0a14"
ACCENT_BLUE="#1a73e8"; ACCENT_PURPLE="#7c4dff"; ACCENT_ORANGE="#ff6d00"
TEXT_PRIMARY="#ffffff"; TEXT_MUTED="#888899"; BORDER_COLOR="#2a2a4a"
BTN_GREEN="#28a745"; BTN_RED="#dc3545"

YOUTUBE_TEACHERS = {
    "Mathematics": [("Maqsood Hasni","https://www.youtube.com/@MaqsoodHasni"),("Khan Academy Urdu","https://www.youtube.com/@khanacademyurdu"),("Sabaq Foundation","https://www.youtube.com/@SabaqFoundation")],
    "Physics": [("Sabaq Foundation","https://www.youtube.com/@SabaqFoundation"),("Physics Urdu","https://www.youtube.com/results?search_query=physics+urdu+pakistan")],
    "Chemistry": [("Sabaq Foundation","https://www.youtube.com/@SabaqFoundation"),("Chemistry Urdu","https://www.youtube.com/results?search_query=chemistry+urdu+pakistan")],
    "Biology": [("Sabaq Foundation","https://www.youtube.com/@SabaqFoundation"),("Biology Urdu","https://www.youtube.com/results?search_query=biology+urdu+pakistan")],
    "English": [("English Pakistan","https://www.youtube.com/results?search_query=english+pakistan+board")],
    "Computer Science": [("CS Urdu","https://www.youtube.com/results?search_query=computer+science+urdu+pakistan")],
}

PAST_LINKS = {
    "Punjab Board":  "https://www.bisep.com.pk",
    "Federal Board": "https://fbise.edu.pk",
    "Sindh Board":   "https://www.bsek.edu.pk",
    "KPK Board":     "https://bsekp.edu.pk",
    "5 Star Notes":  "https://www.5starenotes.com",
    "Pakistan Education": "https://www.pakistaneducation.net",
}

def call_groq(messages, system="You are a helpful AI Tutor."):
    try:
        hdrs = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        pay  = {"model": MODEL, "messages": [{"role":"system","content":system}]+messages, "max_tokens":1024, "temperature":0.7}
        r = requests.post(API_URL, headers=hdrs, json=pay, timeout=60)
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {e}"

class App:
    def __init__(self, root):
        self.root = root
        root.title("AI Tutor - Pakistan Smart Learning")
        root.geometry("1100x700")
        root.configure(bg=BG_MAIN)
        self.chat_history = []
        self.fb = ("Arial",11); self.ft = ("Arial",14,"bold"); self.fs = ("Arial",9)
        self._build()

    def _build(self):
        sb = tk.Frame(self.root, bg=BG_SIDEBAR, width=220)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        sb.pack_propagate(False)
        tk.Label(sb, text="AI Tutor", font=("Arial",17,"bold"), bg=BG_SIDEBAR, fg=TEXT_PRIMARY).pack(pady=(20,2))
        tk.Label(sb, text="Pakistan Smart Learning", font=self.fs, bg=BG_SIDEBAR, fg=TEXT_MUTED).pack()
        tk.Frame(sb, bg=BORDER_COLOR, height=1).pack(fill=tk.X, padx=8, pady=8)
        self.nav_btns = {}
        for icon,label,key in [("💬","AI Chat","chat"),("📝","MCQs Test","test"),("📚","Past Papers","papers"),("▶️","YouTube","youtube"),("📖","Quran","quran"),("ℹ️","About","about")]:
            b = tk.Button(sb, text=f"  {icon}  {label}", font=self.fb, bg=BG_SIDEBAR, fg=TEXT_PRIMARY,
                activebackground=BG_CARD, activeforeground=ACCENT_BLUE,
                relief=tk.FLAT, anchor="w", padx=10, pady=10, cursor="hand2", bd=0,
                command=lambda k=key: self._show(k))
            b.pack(fill=tk.X, padx=8, pady=2)
            self.nav_btns[key] = b
        tk.Frame(sb, bg=BORDER_COLOR, height=1).pack(fill=tk.X, padx=8, pady=16)
        tk.Label(sb, text="Powered by Groq AI", font=self.fs, bg=BG_SIDEBAR, fg=TEXT_MUTED).pack(padx=16, anchor="w")
        self.cf = tk.Frame(self.root, bg=BG_MAIN)
        self.cf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._show("chat")

    def _show(self, key):
        for k,b in self.nav_btns.items():
            b.configure(bg=BG_CARD if k==key else BG_SIDEBAR, fg=ACCENT_BLUE if k==key else TEXT_PRIMARY)
        for w in self.cf.winfo_children(): w.destroy()
        {"chat":self._chat,"test":self._test,"papers":self._papers,"youtube":self._youtube,"quran":self._quran,"about":self._about}.get(key,self._chat)()

    def _chat(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="💬 AI Chat Tutor", font=self.ft, bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(f, text="Class 1 se University tak — koi bhi subject poochho", font=self.fs, bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w", pady=(2,8))
        self.cbox = scrolledtext.ScrolledText(f, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Consolas",11), wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT)
        self.cbox.pack(fill=tk.BOTH, expand=True, pady=(0,8))
        self.cbox.tag_config("u", foreground="#89dceb")
        self.cbox.tag_config("b", foreground="#a6e3a1")
        rf = tk.Frame(f, bg=BG_MAIN); rf.pack(fill=tk.X)
        self.cinp = tk.Entry(rf, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Arial",12), insertbackground="white", relief=tk.FLAT)
        self.cinp.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.cinp.bind("<Return>", lambda e: self._csend())
        self.sbtn = tk.Button(rf, text="Send", bg=ACCENT_BLUE, fg=TEXT_PRIMARY, font=("Arial",11,"bold"), bd=0,
            activebackground="#1557b0", activeforeground=TEXT_PRIMARY, cursor="hand2", command=self._csend)
        self.sbtn.pack(side=tk.RIGHT, padx=(8,0), ipady=8, ipadx=12)
        self._cadd("AI Tutor", "Salaam! Koi bhi subject poochho — Maths, Physics, Chemistry, Biology, English, CS aur bhi!", "b")

    def _csend(self):
        t = self.cinp.get().strip()
        if not t: return
        self.cinp.delete(0, tk.END)
        self.sbtn.config(state=tk.DISABLED, text="...")
        self._cadd("Aap", t, "u")
        self.chat_history.append({"role":"user","content":t})
        threading.Thread(target=self._capi, daemon=True).start()

    def _capi(self):
        sys = ("Expert AI Tutor for Pakistani students Class 1 to University. "
               "Help with Maths Physics Chemistry Biology English Urdu Islamiyat CS. "
               "Step by step explanations. Understand Roman Urdu, reply in simple English.")
        r = call_groq(self.chat_history, sys)
        self.chat_history.append({"role":"assistant","content":r})
        self.root.after(0, lambda: (self._cadd("AI Tutor", r, "b"), self.sbtn.config(state=tk.NORMAL, text="Send")))

    def _cadd(self, s, t, tag):
        self.cbox.config(state=tk.NORMAL)
        self.cbox.insert(tk.END, f"{s}:\n{t}\n{'─'*55}\n", tag)
        self.cbox.see(tk.END)
        self.cbox.config(state=tk.DISABLED)

    def _test(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="📝 MCQs Test Generator", font=self.ft, bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(f, text="Topic se ya image se MCQs generate karo", font=self.fs, bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w", pady=(2,8))
        fm = tk.Frame(f, bg=BG_CARD, pady=10, padx=10); fm.pack(fill=tk.X)
        tk.Label(fm, text="Topic:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=0, column=0, padx=8, pady=6, sticky="w")
        self.tt = tk.Entry(fm, bg=BG_DARK, fg=TEXT_PRIMARY, font=self.fb, width=30, insertbackground="white")
        self.tt.insert(0, "Newton's Laws")
        self.tt.grid(row=0, column=1, padx=8)
        tk.Label(fm, text="Class:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=0, column=2, padx=8)
        self.tc = ttk.Combobox(fm, values=["Class 6","Class 7","Class 8","Class 9","Class 10","Class 11","Class 12","University"], width=14)
        self.tc.set("Class 9"); self.tc.grid(row=0, column=3, padx=8)
        tk.Label(fm, text="MCQs:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=1, column=0, padx=8, pady=6, sticky="w")
        self.tn = ttk.Combobox(fm, values=["5","10","15","20"], width=10)
        self.tn.set("10"); self.tn.grid(row=1, column=1, padx=8, sticky="w")
        tk.Label(fm, text="Difficulty:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=1, column=2, padx=8)
        self.td = ttk.Combobox(fm, values=["Easy","Medium","Hard"], width=14)
        self.td.set("Medium"); self.td.grid(row=1, column=3, padx=8)
        bf = tk.Frame(fm, bg=BG_CARD); bf.grid(row=2, column=0, columnspan=4, pady=10)
        tk.Button(bf, text="Generate MCQs", bg=BTN_GREEN, fg=TEXT_PRIMARY, font=("Arial",11,"bold"), bd=0,
            activebackground="#218838", activeforeground=TEXT_PRIMARY, cursor="hand2", padx=16, pady=6,
            command=self._tgen).pack(side=tk.LEFT, padx=8)
        tk.Button(bf, text="MCQs from Image", bg=ACCENT_PURPLE, fg=TEXT_PRIMARY, font=("Arial",11,"bold"), bd=0,
            activebackground="#6a4aad", activeforeground=TEXT_PRIMARY, cursor="hand2", padx=16, pady=6,
            command=self._timg).pack(side=tk.LEFT, padx=8)
        self.tbox = scrolledtext.ScrolledText(f, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Consolas",11), wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT)
        self.tbox.pack(fill=tk.BOTH, expand=True, pady=(10,0))

    def _tgen(self):
        t=self.tt.get().strip(); c=self.tc.get(); n=self.tn.get(); d=self.td.get()
        if not t: messagebox.showwarning("Warning","Topic likho!"); return
        self._tadd(f"Generating {n} {d} MCQs: {t} ({c})...\n")
        threading.Thread(target=self._tapi, args=(t,c,n,d), daemon=True).start()

    def _timg(self):
        p = filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg")])
        if not p: return
        n=self.tn.get(); d=self.td.get()
        self._tadd("Image se MCQs generate ho rahi hain...\n")
        threading.Thread(target=self._tapi, args=(f"Generate {n} {d} MCQs from textbook image","",n,d), daemon=True).start()

    def _tapi(self, t, c, n, d):
        p = (f"Generate exactly {n} {d} MCQs about: {t}\nClass: {c}\n"
             f"Format:\nQ1. Question?\nA) ...\nB) ...\nC) ...\nD) ...\nAnswer: A\n\nFor Pakistani students.")
        r = call_groq([{"role":"user","content":p}], "Expert MCQ generator for Pakistani board exams.")
        self.root.after(0, lambda: self._tadd(r+"\n"+"─"*55+"\n"))

    def _tadd(self, t):
        self.tbox.config(state=tk.NORMAL)
        self.tbox.delete("1.0", tk.END)
        self.tbox.insert(tk.END, t)
        self.tbox.see(tk.END)
        self.tbox.config(state=tk.DISABLED)

    def _papers(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="📚 Past Papers & Board Links", font=self.ft, bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(f, text="Official board websites aur AI generated questions", font=self.fs, bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w", pady=(2,12))
        for board,url in PAST_LINKS.items():
            c = tk.Frame(f, bg=BG_CARD, pady=4); c.pack(fill=tk.X, pady=4)
            tk.Label(c, text=f"  📋  {board}", font=self.fb, bg=BG_CARD, fg=TEXT_PRIMARY, anchor="w").pack(side=tk.LEFT, padx=16, pady=10, fill=tk.X, expand=True)
            tk.Button(c, text="Open ↗", font=self.fs, bg=ACCENT_PURPLE, fg=TEXT_PRIMARY,
                activebackground="#6a4aad", activeforeground=TEXT_PRIMARY,
                relief=tk.FLAT, padx=12, pady=6, cursor="hand2",
                command=lambda u=url: webbrowser.open(u)).pack(side=tk.RIGHT, padx=12, pady=8)
        tk.Frame(f, bg=BORDER_COLOR, height=1).pack(fill=tk.X, pady=12)
        tk.Label(f, text="AI Generated Past Paper Questions", font=("Arial",12,"bold"), bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w")
        gf = tk.Frame(f, bg=BG_CARD, pady=8, padx=8); gf.pack(fill=tk.X, pady=8)
        tk.Label(gf, text="Subject:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=0, column=0, padx=8, pady=6)
        self.ps = ttk.Combobox(gf, values=["Mathematics","Physics","Chemistry","Biology","English","Urdu","CS"], width=18)
        self.ps.set("Physics"); self.ps.grid(row=0, column=1, padx=8)
        tk.Label(gf, text="Class:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=0, column=2, padx=8)
        self.pc = ttk.Combobox(gf, values=["Class 9","Class 10","Class 11","Class 12"], width=14)
        self.pc.set("Class 10"); self.pc.grid(row=0, column=3, padx=8)
        tk.Label(gf, text="Year:", bg=BG_CARD, fg=TEXT_PRIMARY, font=self.fb).grid(row=1, column=0, padx=8, pady=6)
        self.py = ttk.Combobox(gf, values=["2024","2023","2022","2021","2020"], width=10)
        self.py.set("2023"); self.py.grid(row=1, column=1, padx=8, sticky="w")
        tk.Button(gf, text="Generate Questions", bg=ACCENT_BLUE, fg=TEXT_PRIMARY, font=("Arial",11,"bold"), bd=0,
            activebackground="#1557b0", activeforeground=TEXT_PRIMARY, cursor="hand2", padx=16, pady=6,
            command=self._pgen).grid(row=1, column=2, columnspan=2, padx=8)
        self.pbox = scrolledtext.ScrolledText(f, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Consolas",11), wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT, height=10)
        self.pbox.pack(fill=tk.BOTH, expand=True, pady=(8,0))

    def _pgen(self):
        s=self.ps.get(); c=self.pc.get(); y=self.py.get()
        self.pbox.config(state=tk.NORMAL); self.pbox.delete("1.0",tk.END)
        self.pbox.insert(tk.END,f"Generating {c} {s} ({y}) questions...\n"); self.pbox.config(state=tk.DISABLED)
        threading.Thread(target=self._papi, args=(s,c,y), daemon=True).start()

    def _papi(self, s, c, y):
        p = (f"Generate {c} {s} Pakistan Board ({y}) past paper questions:\n"
             f"- 5 Short Questions (2 marks)\n- 3 Long Questions (5 marks)\n- Key topics\nLike real Punjab/Federal Board.")
        r = call_groq([{"role":"user","content":p}], "Expert in Pakistani board exams.")
        self.root.after(0, lambda: (self.pbox.config(state=tk.NORMAL), self.pbox.delete("1.0",tk.END), self.pbox.insert(tk.END,r), self.pbox.config(state=tk.DISABLED)))

    def _youtube(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="▶️ Best YouTube Teachers", font=self.ft, bg=BG_MAIN, fg="#FF4444").pack(anchor="w")
        tk.Label(f, text="Subject ke hisaab se best Pakistani teachers", font=self.fs, bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w", pady=(2,12))
        canvas = tk.Canvas(f, bg=BG_MAIN, highlightthickness=0)
        sb2 = ttk.Scrollbar(f, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=BG_MAIN)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=sb2.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb2.pack(side=tk.RIGHT, fill=tk.Y)
        for subj,teachers in YOUTUBE_TEACHERS.items():
            sh = tk.Frame(sf, bg=BG_CARD); sh.pack(fill=tk.X, pady=(8,2), padx=4)
            tk.Label(sh, text=f"  {subj}", font=("Arial",12,"bold"), bg=BG_CARD, fg=ACCENT_ORANGE).pack(side=tk.LEFT, padx=8, pady=8)
            for name,url in teachers:
                row = tk.Frame(sf, bg=BG_DARK); row.pack(fill=tk.X, padx=20, pady=2)
                tk.Label(row, text=f"▶  {name}", font=self.fb, bg=BG_DARK, fg=TEXT_PRIMARY, anchor="w").pack(side=tk.LEFT, fill=tk.X, expand=True)
                tk.Button(row, text="Watch ↗", font=self.fs, bg="#FF4444", fg="white",
                    activebackground="#CC0000", activeforeground="white",
                    relief=tk.FLAT, padx=10, pady=4, cursor="hand2",
                    command=lambda u=url: webbrowser.open(u)).pack(side=tk.RIGHT)

    def _quran(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="📖 Quran & Islamic Studies", font=self.ft, bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(f, text="Quran, Hadith, Islamic topics ke baare mein poochho", font=self.fs, bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w", pady=(2,8))
        rf = tk.Frame(f, bg=BG_MAIN); rf.pack(fill=tk.X, pady=(0,8))
        self.qinp = tk.Entry(rf, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Arial",12), insertbackground="white", relief=tk.FLAT)
        self.qinp.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.qinp.bind("<Return>", lambda e: self._qask())
        tk.Button(rf, text="Ask", bg=ACCENT_PURPLE, fg=TEXT_PRIMARY, font=("Arial",11,"bold"), bd=0,
            activebackground="#6a4aad", activeforeground=TEXT_PRIMARY, cursor="hand2",
            command=self._qask).pack(side=tk.RIGHT, padx=(8,0), ipady=8, ipadx=12)
        self.qbox = scrolledtext.ScrolledText(f, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Consolas",11), wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT)
        self.qbox.pack(fill=tk.BOTH, expand=True)
        self.qbox.tag_config("q", foreground="#89dceb")
        self.qbox.tag_config("a", foreground="#a6e3a1")

    def _qask(self):
        q = self.qinp.get().strip()
        if not q: return
        self.qinp.delete(0, tk.END)
        self.qbox.config(state=tk.NORMAL)
        self.qbox.insert(tk.END, f"You: {q}\n", "q")
        self.qbox.insert(tk.END, "Answer aa raha hai...\n")
        self.qbox.config(state=tk.DISABLED)
        threading.Thread(target=self._qapi, args=(q,), daemon=True).start()

    def _qapi(self, q):
        sys = "Knowledgeable Islamic scholar for Pakistani students. Be respectful and educational."
        r = call_groq([{"role":"user","content":q}], sys)
        self.root.after(0, lambda: (self.qbox.config(state=tk.NORMAL), self.qbox.insert(tk.END, f"Scholar:\n{r}\n{'─'*55}\n", "a"), self.qbox.see(tk.END), self.qbox.config(state=tk.DISABLED)))

    def _about(self):
        f = tk.Frame(self.cf, bg=BG_MAIN); f.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        tk.Label(f, text="About AI Tutor", font=self.ft, bg=BG_MAIN, fg=TEXT_PRIMARY).pack(anchor="w", pady=(0,16))
        for label,val in [("Developer","Huzaifa Mudssar"),("Email","huzaifa4513@gmail.com"),("AI Engine","Groq — llama-3.3-70b-versatile"),("Purpose","Free AI Education for Pakistani Students"),("Subjects","Class 1 to University — All subjects"),("Boards","Punjab, Sindh, KPK, Balochistan, Federal, AJK"),("Version","2.0 Groq Powered")]:
            row = tk.Frame(f, bg=BG_CARD); row.pack(fill=tk.X, pady=4)
            tk.Label(row, text=f"  {label}", font=self.fb, bg=BG_CARD, fg=TEXT_MUTED, width=20, anchor="w").pack(side=tk.LEFT, padx=12, pady=10)
            tk.Label(row, text=val, font=self.fb, bg=BG_CARD, fg=TEXT_PRIMARY, anchor="w").pack(side=tk.LEFT, padx=8)

root = tk.Tk()
app = App(root)
root.mainloop()
