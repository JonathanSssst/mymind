import json
import os
import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
TOPICS_FILE = DATA_DIR / "topics.json"
DEPS_FILE = DATA_DIR / "dependencies.json"

TYPES = ["CONCEPTUAL (概念)", "PROCEDURAL (程序)", "REPRESENTATIONAL (表征)", "LANGUAGE (语言)", "META (元认知)"]
TYPE_VALUES = ["CONCEPTUAL", "PROCEDURAL", "REPRESENTATIONAL", "LANGUAGE", "META"]
SUBJECTS = ["Mathematics (数学)", "Physics (物理)", "Chemistry (化学)", "Biology (生物)", "Chinese (语文)", "English (英语)", "History (历史)", "Geography (地理)", "Politics (政治)"]
SUBJECT_VALUES = ["Mathematics", "Physics", "Chemistry", "Biology", "Chinese", "English", "History", "Geography", "Politics"]


def load_json(filepath):
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class TaxonomyEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("My Mind - Taxonomy Editor")
        self.geometry("1200x700")
        self.topics_data = load_json(TOPICS_FILE) or {"version": "0.1.0", "topicCount": 0, "topics": []}
        self.deps_data = load_json(DEPS_FILE) or {"version": "0.1.0", "edgeCount": 0, "dependencies": []}
        self.current_topic_id = None
        self._build_ui()
        self._refresh_topic_list()

    def _build_ui(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.tab_topics = ttk.Frame(notebook)
        self.tab_deps = ttk.Frame(notebook)
        notebook.add(self.tab_topics, text="Topics (知识点)")
        notebook.add(self.tab_deps, text="Dependencies (依赖关系)")

        self._build_topics_tab()
        self._build_deps_tab()

    def _build_topics_tab(self):
        paned = ttk.PanedWindow(self.tab_topics, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, width=350)
        paned.add(left, weight=1)

        toolbar = ttk.Frame(left)
        toolbar.pack(fill=tk.X, pady=(0, 6))
        ttk.Button(toolbar, text="Add New (新增)", command=self._add_topic).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(toolbar, text="Delete (删除)", command=self._delete_topic).pack(side=tk.LEFT, padx=(0, 4))
        self.btn_ai_domain = ttk.Button(toolbar, text="AI Normalize Domain (AI规范化章节)", command=self._ai_normalize_domain)
        self.btn_ai_domain.pack(side=tk.LEFT, padx=(0, 4))
        self.btn_ai_centrality = ttk.Button(toolbar, text="AI Normalize Centrality (AI规范化中心度)", command=self._ai_normalize_centrality)
        self.btn_ai_centrality.pack(side=tk.LEFT, padx=(0, 4))
        self.topic_search = ttk.Entry(toolbar, width=16)
        self.topic_search.pack(side=tk.LEFT, padx=(8, 0))
        self.topic_search.bind("<KeyRelease>", lambda e: self._refresh_topic_list())

        self.topic_list = tk.Listbox(left, selectmode=tk.SINGLE)
        self.topic_list.pack(fill=tk.BOTH, expand=True)
        self.topic_list.bind("<<ListboxSelect>>", self._on_topic_select)

        right = ttk.Frame(paned)
        paned.add(right, weight=3)

        canvas = tk.Canvas(right)
        scrollbar = ttk.Scrollbar(right, orient=tk.VERTICAL, command=canvas.yview)
        self.form_frame = ttk.Frame(canvas)
        self.form_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.form_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._build_topic_form()

    def _build_topic_form(self):
        f = self.form_frame
        for w in f.winfo_children():
            w.destroy()

        row = 0

        ttk.Label(f, text="ID (编号，自动生成)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_id = tk.StringVar()
        ttk.Entry(f, textvariable=self.var_id, state="readonly", width=40).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Type (类型)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_type = tk.StringVar(value=TYPE_VALUES[0])
        ttk.Combobox(f, textvariable=self.var_type, values=TYPES, state="readonly", width=26).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Subject (科目)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_subject = tk.StringVar(value=SUBJECT_VALUES[0])
        ttk.Combobox(f, textvariable=self.var_subject, values=SUBJECTS, state="readonly", width=26).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Domain (领域/章节)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_domain = tk.StringVar()
        ttk.Entry(f, textvariable=self.var_domain, width=40).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Name (名称)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_name = tk.StringVar()
        ttk.Entry(f, textvariable=self.var_name, width=50).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Age (年龄)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_age = tk.IntVar(value=15)
        ttk.Spinbox(f, from_=5, to=20, textvariable=self.var_age, width=5).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Centrality (中心度 0-1)", font=("", 10, "bold")).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        self.var_centrality = tk.StringVar(value="0.5")
        ttk.Entry(f, textvariable=self.var_centrality, width=10).grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Description (描述)", font=("", 10, "bold")).grid(row=row, column=0, sticky="nw", padx=4, pady=4)
        self.text_desc = tk.Text(f, width=60, height=4, wrap=tk.WORD)
        self.text_desc.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Evidence (学习目标)\n每行一条", font=("", 10, "bold")).grid(row=row, column=0, sticky="nw", padx=4, pady=4)
        self.text_evidence = tk.Text(f, width=60, height=4, wrap=tk.WORD)
        self.text_evidence.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Assessment Prompt\n(评估提示)", font=("", 10, "bold")).grid(row=row, column=0, sticky="nw", padx=4, pady=4)
        self.text_assess = tk.Text(f, width=60, height=3, wrap=tk.WORD)
        self.text_assess.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        ttk.Label(f, text="Standards (课程标准)\n每行一条", font=("", 10, "bold")).grid(row=row, column=0, sticky="nw", padx=4, pady=4)
        self.text_standards = tk.Text(f, width=60, height=3, wrap=tk.WORD)
        self.text_standards.grid(row=row, column=1, sticky="w", padx=4, pady=4)
        row += 1

        btn_frame = ttk.Frame(f)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=12)
        self.btn_ai = ttk.Button(btn_frame, text="AI Complete (AI完善)", command=self._ai_complete)
        self.btn_ai.pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="Save (保存)", command=self._save_topic).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="Cancel (取消)", command=self._clear_form).pack(side=tk.LEFT, padx=4)
        row += 1
        self.status_label = ttk.Label(f, text="", foreground="gray")
        self.status_label.grid(row=row, column=0, columnspan=2, sticky="w", padx=4)

    def _build_deps_tab(self):
        top = ttk.Frame(self.tab_deps)
        top.pack(fill=tk.X, padx=8, pady=8)
        ttk.Button(top, text="Add Dependency (新增依赖)", command=self._add_dep).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(top, text="Delete Selected (删除选中)", command=self._delete_dep).pack(side=tk.LEFT, padx=(0, 4))
        self.btn_ai_dep = ttk.Button(top, text="AI Analyze (AI分析依赖)", command=self._ai_analyze_deps)
        self.btn_ai_dep.pack(side=tk.LEFT, padx=(0, 4))
        self.dep_status_label = ttk.Label(top, text="", foreground="gray")
        self.dep_status_label.pack(side=tk.LEFT, padx=8)

        cols = ("topicId", "prerequisiteId", "strength", "reason")
        self.dep_tree = ttk.Treeview(self.tab_deps, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.dep_tree.heading(c, text=c)
            if c in ("topicId", "prerequisiteId"):
                self.dep_tree.column(c, width=250)
            elif c == "reason":
                self.dep_tree.column(c, width=280)
            else:
                self.dep_tree.column(c, width=120)
        self.dep_tree.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self._refresh_dep_list()

    def _refresh_topic_list(self):
        self.topic_list.delete(0, tk.END)
        search = self.topic_search.get().lower()
        for t in self.topics_data.get("topics", []):
            label = f"[{t['id']}] {t.get('name', 'Unnamed')}"
            if search and search not in label.lower() and search not in t.get("subject", "").lower():
                continue
            self.topic_list.insert(tk.END, label)

    def _on_topic_select(self, event):
        sel = self.topic_list.curselection()
        if not sel:
            return
        label = self.topic_list.get(sel[0])
        topic_id = label.split("]")[0].lstrip("[")
        for t in self.topics_data["topics"]:
            if t["id"] == topic_id:
                self._fill_form(t)
                break

    def _fill_form(self, t):
        self.current_topic_id = t["id"]
        self.var_id.set(t["id"])
        self.status_label.config(text="")

        raw_type = t.get("type", TYPE_VALUES[0])
        for display in TYPES:
            if display.startswith(raw_type):
                self.var_type.set(display)
                break
        else:
            self.var_type.set(raw_type)

        raw_subject = t.get("subject", SUBJECT_VALUES[0])
        for display in SUBJECTS:
            if display.startswith(raw_subject):
                self.var_subject.set(display)
                break
        else:
            self.var_subject.set(raw_subject)
        self.var_domain.set(t.get("domain", ""))
        self.var_name.set(t.get("name", ""))
        self.var_age.set(t.get("age", 15))
        self.var_centrality.set(str(t.get("centrality", 0.5)))
        self.text_desc.delete("1.0", tk.END)
        self.text_desc.insert(tk.END, t.get("description", ""))
        self.text_evidence.delete("1.0", tk.END)
        self.text_evidence.insert(tk.END, "\n".join(t.get("evidence", [])))
        self.text_assess.delete("1.0", tk.END)
        self.text_assess.insert(tk.END, t.get("assessmentPrompt") or "")
        self.text_standards.delete("1.0", tk.END)
        self.text_standards.insert(tk.END, "\n".join(t.get("standards") or []))

    def _clear_form(self):
        self.current_topic_id = None
        self.var_id.set("")
        self.var_type.set(TYPES[0])
        self.var_subject.set(SUBJECTS[0])
        self.var_domain.set("")
        self.var_name.set("")
        self.var_age.set(15)
        self.var_centrality.set("0.5")
        self.text_desc.delete("1.0", tk.END)
        self.text_evidence.delete("1.0", tk.END)
        self.text_assess.delete("1.0", tk.END)
        self.text_standards.delete("1.0", tk.END)

    def _collect_form(self):
        evidence = [line.strip() for line in self.text_evidence.get("1.0", tk.END).strip().split("\n") if line.strip()]
        standards = [line.strip() for line in self.text_standards.get("1.0", tk.END).strip().split("\n") if line.strip()]
        try:
            centrality = float(self.var_centrality.get())
        except ValueError:
            centrality = 0.5

        raw_type = self.var_type.get()
        raw_subject = self.var_subject.get()

        return {
            "type": raw_type.split(" ")[0] if " " in raw_type else raw_type,
            "subject": raw_subject.split(" ")[0] if " " in raw_subject else raw_subject,
            "domain": self.var_domain.get().strip() or None,
            "name": self.var_name.get().strip() or None,
            "description": self.text_desc.get("1.0", tk.END).strip(),
            "age": self.var_age.get(),
            "centrality": centrality,
            "evidence": evidence,
            "assessmentPrompt": self.text_assess.get("1.0", tk.END).strip() or None,
            "standards": standards,
        }

    def _add_topic(self):
        self._clear_form()
        self.status_label.config(text="")
        existing_ids = {t["id"] for t in self.topics_data.get("topics", [])}
        while True:
            new_id = str(random.randint(10000000, 99999999))
            if new_id not in existing_ids:
                break
        topic = {
            "id": new_id,
            "type": "CONCEPTUAL",
            "subject": "Mathematics",
            "domain": "",
            "name": "",
            "description": "",
            "age": 15,
            "centrality": 0.5,
            "evidence": [],
            "assessmentPrompt": "",
            "standards": [],
        }
        self.topics_data["topics"].append(topic)
        self.topics_data["topicCount"] = len(self.topics_data["topics"])
        self._refresh_topic_list()
        self._fill_form(topic)
        self._save_files()

    def _save_topic(self):
        if not self.current_topic_id:
            messagebox.showinfo("Info", "No topic selected. Use 'Add New' first.")
            return
        form = self._collect_form()
        for t in self.topics_data["topics"]:
            if t["id"] == self.current_topic_id:
                t.update(form)
                break
        self._save_files()
        self._refresh_topic_list()
        messagebox.showinfo("Saved", f"Topic {self.current_topic_id} saved.")

    def _delete_topic(self):
        sel = self.topic_list.curselection()
        if not sel:
            return
        label = self.topic_list.get(sel[0])
        topic_id = label.split("]")[0].lstrip("[")
        if not messagebox.askyesno("Confirm", f"Delete topic {topic_id}?"):
            return
        self.topics_data["topics"] = [t for t in self.topics_data["topics"] if t["id"] != topic_id]
        self.topics_data["topicCount"] = len(self.topics_data["topics"])
        self.deps_data["dependencies"] = [
            d for d in self.deps_data["dependencies"]
            if d["topicId"] != topic_id and d["prerequisiteId"] != topic_id
        ]
        self.deps_data["edgeCount"] = len(self.deps_data["dependencies"])
        self._clear_form()
        self._refresh_topic_list()
        self._refresh_dep_list()
        self._save_files()

    def _get_topic_name(self, topic_id):
        for t in self.topics_data.get("topics", []):
            if t["id"] == topic_id:
                return t.get("name", "")
        return ""

    def _refresh_dep_list(self):
        self.dep_tree.delete(*self.dep_tree.get_children())
        for d in self.deps_data.get("dependencies", []):
            topic_id = d.get("topicId", "")
            prereq_id = d.get("prerequisiteId", "")
            topic_name = self._get_topic_name(topic_id)
            prereq_name = self._get_topic_name(prereq_id)
            self.dep_tree.insert("", tk.END, values=(
                f"{topic_id} - {topic_name}",
                f"{prereq_id} - {prereq_name}",
                d.get("strength", "soft"),
                d.get("reason", ""),
            ))

    def _add_dep(self):
        win = tk.Toplevel(self)
        win.title("Add Dependency")
        win.geometry("420x200")

        ids = [t["id"] for t in self.topics_data.get("topics", [])]

        ttk.Label(win, text="Topic ID (依赖方):").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        var_topic = tk.StringVar()
        ttk.Combobox(win, textvariable=var_topic, values=ids, width=35).grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(win, text="Prerequisite ID (被依赖方):").grid(row=1, column=0, padx=8, pady=6, sticky="w")
        var_prereq = tk.StringVar()
        ttk.Combobox(win, textvariable=var_prereq, values=ids, width=35).grid(row=1, column=1, padx=8, pady=6)

        ttk.Label(win, text="Strength (强度):").grid(row=2, column=0, padx=8, pady=6, sticky="w")
        var_strength = tk.StringVar(value="hard")
        ttk.Combobox(win, textvariable=var_strength, values=["hard", "soft"], state="readonly", width=10).grid(row=2, column=1, padx=8, pady=6, sticky="w")

        ttk.Label(win, text="Reason (原因):").grid(row=3, column=0, padx=8, pady=6, sticky="w")
        var_reason = tk.StringVar()
        ttk.Entry(win, textvariable=var_reason, width=35).grid(row=3, column=1, padx=8, pady=6)

        def confirm():
            tid = var_topic.get().strip()
            pid = var_prereq.get().strip()
            if not tid or not pid:
                messagebox.showerror("Error", "Please select both IDs.")
                return
            if tid == pid:
                messagebox.showerror("Error", "Cannot depend on itself.")
                return
            dep = {"topicId": tid, "prerequisiteId": pid, "strength": var_strength.get(), "reason": var_reason.get().strip() or None}
            self.deps_data["dependencies"].append(dep)
            self.deps_data["edgeCount"] = len(self.deps_data["dependencies"])
            self._refresh_dep_list()
            self._save_files()
            win.destroy()

        ttk.Button(win, text="Add (添加)", command=confirm).grid(row=4, column=0, columnspan=2, pady=12)

    def _delete_dep(self):
        sel = self.dep_tree.selection()
        if not sel:
            return
        vals = self.dep_tree.item(sel[0], "values")
        self.deps_data["dependencies"] = [
            d for d in self.deps_data["dependencies"]
            if not (d["topicId"] == vals[0] and d["prerequisiteId"] == vals[1])
        ]
        self.deps_data["edgeCount"] = len(self.deps_data["dependencies"])
        self._refresh_dep_list()
        self._save_files()

    def _ai_complete(self):
        current = self._collect_form()
        hints = []
        if current.get("name"):
            hints.append(f"Name: {current['name']}")
        if current.get("subject"):
            hints.append(f"Subject: {current['subject']}")
        if current.get("domain"):
            hints.append(f"Domain: {current['domain']}")
        if current.get("description"):
            hints.append(f"Description: {current['description']}")
        if current.get("evidence"):
            hints.append(f"Evidence: {'; '.join(current['evidence'])}")
        if current.get("assessmentPrompt"):
            hints.append(f"AssessmentPrompt: {current['assessmentPrompt']}")
        if current.get("standards"):
            hints.append(f"Standards: {'; '.join(current['standards'])}")

        if not hints:
            messagebox.showwarning("Warning", "Please fill in at least Name or Subject first.")
            return

        prompt = (
            "你正在构建一个高中知识图谱。"
            "根据以下关于某个学习知识点的部分信息，生成完整的字段数据，可以修改除name之外你认为错误的信息。"
            "只返回一个 JSON 对象，包含以下字段：\n"
            "- type: 只能是 CONCEPTUAL、PROCEDURAL、REPRESENTATIONAL、LANGUAGE、META 之一\n"
            "- subject: 只能是 Mathematics、Physics、Chemistry、Biology、Chinese、English、History、Geography、Politics 之一\n"
            "- domain: 知识点所属领域或章节名称\n"
            "- name: 知识点名称（不可修改，所有字段依据这个编写）\n"
            "- description: 100-200字描述（中文）\n"
            "- age: 学习该知识点时学生的年龄（整数），如 15 表示高一学生。\n"
            "- centrality: 0 到 1 的浮点数，中心度，用于衡量知识点的核心程度\n"
            "- evidence: 学习目标，数组（中文，每条一个字符串）\n"
            "- assessmentPrompt: 评估提示（中文），用于评估学生学习进度的标准\n"
            "- standards: 课程标准编号数组，格式为 'rjb-科目缩写:编号'，例如 'rjb-math:A1.1'、'rjb-phys:2.3'、'rjb-chem:1.2'。"
            "科目缩写对照：Mathematics→math、Physics→phys、Chemistry→chem、Biology→bio、Chinese→chinese、English→english、History→history、Geography→geo、Politics→politics。\n\n"
            "已有信息：\n" + "\n".join(hints)
        )

        self.status_label.config(text="AI generating...")
        self.btn_ai.config(state=tk.DISABLED)

        def call_api():
            try:
                from volcenginesdkarkruntime import Ark
                api_key = os.getenv('ARK_API_KEY')
                if not api_key:
                    raise EnvironmentError("ARK_API_KEY environment variable not set.")
                client = Ark(
                    base_url='https://ark.cn-beijing.volces.com/api/v3',
                    api_key=api_key,
                )
                response = client.responses.create(
                    model="deepseek-v4-flash-260425",
                    input=[{"role": "user", "content": prompt}],
                )
                text = ""
                for item in response.output:
                    if hasattr(item, "content") and item.content:
                        for block in item.content:
                            if hasattr(block, "text"):
                                text += block.text

                start = text.find("{")
                end = text.rfind("}") + 1
                if start == -1 or end == 0:
                    raise ValueError("No JSON found in AI response.")
                result = json.loads(text[start:end])
                self.after(0, lambda: self._apply_ai_result(result))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda: self._ai_error(err_msg))

        threading.Thread(target=call_api, daemon=True).start()

    def _apply_ai_result(self, result):
        self.btn_ai.config(state=tk.NORMAL)
        self.status_label.config(text="AI complete.")

        if result.get("type"):
            raw = result["type"]
            for display in TYPES:
                if display.startswith(raw):
                    self.var_type.set(display)
                    break
        if result.get("subject"):
            raw = result["subject"]
            for display in SUBJECTS:
                if display.startswith(raw):
                    self.var_subject.set(display)
                    break
        if result.get("domain"):
            self.var_domain.set(result["domain"])
        if result.get("name"):
            self.var_name.set(result["name"])
        if result.get("age") is not None:
            self.var_age.set(int(result["age"]))
        if result.get("centrality") is not None:
            self.var_centrality.set(str(result["centrality"]))
        if result.get("description"):
            self.text_desc.delete("1.0", tk.END)
            self.text_desc.insert(tk.END, str(result["description"]))
        if result.get("evidence") and isinstance(result["evidence"], list):
            self.text_evidence.delete("1.0", tk.END)
            self.text_evidence.insert(tk.END, "\n".join(str(x) for x in result["evidence"]))
        if result.get("assessmentPrompt"):
            self.text_assess.delete("1.0", tk.END)
            self.text_assess.insert(tk.END, str(result["assessmentPrompt"]))
        if result.get("standards") and isinstance(result["standards"], list):
            self.text_standards.delete("1.0", tk.END)
            self.text_standards.insert(tk.END, "\n".join(str(x) for x in result["standards"]))

    def _ai_error(self, msg):
        self.btn_ai.config(state=tk.NORMAL)
        self.status_label.config(text="AI failed.")
        messagebox.showerror("AI Error", msg)

    def _ai_analyze_deps(self):
        topics = self.topics_data.get("topics", [])
        if len(topics) < 2:
            messagebox.showwarning("Warning", "Need at least 2 topics to analyze dependencies.")
            return

        topic_lines = []
        for t in topics:
            topic_lines.append(f"[{t['id']}] {t.get('name', 'Unnamed')} ({t.get('subject', '')} / {t.get('domain', '')}): {t.get('description', '')}")
        topic_text = "\n".join(topic_lines)

        existing_deps = set()
        for d in self.deps_data.get("dependencies", []):
            existing_deps.add((d["topicId"], d["prerequisiteId"]))

        prompt = (
            "你是一名教育知识图谱专家。请分析以下高中知识点之间的前置依赖关系。\n\n"
            "规则：\n"
            "1. 只建立真正存在学习先后顺序的依赖，即 topicId 必须在掌握了 prerequisiteId 之后才能学习\n"
            "2. 同一科目内的依赖优先考虑，跨科目依赖仅在确有必要时建立\n"
            "3. strength 为 hard 表示必须先掌握，soft 表示建议先掌握\n"
            "4. reason 用一句话简洁说明依赖原因\n"
            "5. 每个知识点的前置知识点数量建议不超过 3 个\n\n"
            "知识点列表：\n" + topic_text + "\n\n"
            "请返回一个 JSON 数组，每个元素包含：topicId、prerequisiteId、strength、reason。"
            "只返回数组，不要其他内容。"
        )

        self.dep_status_label.config(text="AI analyzing...")
        self.btn_ai_dep.config(state=tk.DISABLED)

        def call_api():
            try:
                from volcenginesdkarkruntime import Ark
                api_key = os.getenv('ARK_API_KEY')
                if not api_key:
                    raise EnvironmentError("ARK_API_KEY environment variable not set.")
                client = Ark(
                    base_url='https://ark.cn-beijing.volces.com/api/v3',
                    api_key=api_key,
                )
                response = client.responses.create(
                    model="deepseek-v4-flash-260425",
                    input=[{"role": "user", "content": prompt}],
                )
                text = ""
                for item in response.output:
                    if hasattr(item, "content") and item.content:
                        for block in item.content:
                            if hasattr(block, "text"):
                                text += block.text

                start = text.find("[")
                end = text.rfind("]") + 1
                if start == -1 or end == 0:
                    raise ValueError("No JSON array found in AI response.")
                result = json.loads(text[start:end])
                self.after(0, lambda r=result, e=existing_deps: self._apply_ai_deps(r, e))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda: self._ai_dep_error(err_msg))

        threading.Thread(target=call_api, daemon=True).start()

    def _apply_ai_deps(self, result, existing_deps):
        self.btn_ai_dep.config(state=tk.NORMAL)
        topic_ids = {t["id"] for t in self.topics_data.get("topics", [])}
        added = 0
        skipped = 0
        for dep in result:
            tid = str(dep.get("topicId", ""))
            pid = str(dep.get("prerequisiteId", ""))
            if tid not in topic_ids or pid not in topic_ids:
                skipped += 1
                continue
            if tid == pid:
                skipped += 1
                continue
            if (tid, pid) in existing_deps:
                skipped += 1
                continue
            new_dep = {
                "topicId": tid,
                "prerequisiteId": pid,
                "strength": dep.get("strength", "soft"),
                "reason": dep.get("reason"),
            }
            self.deps_data["dependencies"].append(new_dep)
            existing_deps.add((tid, pid))
            added += 1

        self.deps_data["edgeCount"] = len(self.deps_data["dependencies"])
        self._refresh_dep_list()
        self._save_files()
        self.dep_status_label.config(text=f"Added {added}, skipped {skipped}.")

    def _ai_dep_error(self, msg):
        self.btn_ai_dep.config(state=tk.NORMAL)
        self.dep_status_label.config(text="AI failed.")
        messagebox.showerror("AI Error", msg)

    def _ai_normalize_domain(self):
        topics = self.topics_data.get("topics", [])
        if not topics:
            messagebox.showinfo("Info", "No topics found.")
            return

        domains_by_subject = {}
        for t in topics:
            subj = t.get("subject")
            dom = t.get("domain", "")
            if subj not in domains_by_subject:
                domains_by_subject[subj] = []
            if dom:
                domains_by_subject[subj].append(f"- [{t['id']}] {t.get('name', '')}: {dom}")

        subject_domains_text = ""
        for subj, doms in domains_by_subject.items():
            subject_domains_text += f"科目: {subj}\n" + "\n".join(doms) + "\n\n"

        prompt = (
            "你是一个高中课程专家。请对以下知识点的领域/章节名称进行规范化处理。\n"
            "任务要求：\n"
            "1. 将相似或重复的章节名称合并为统一的标准名称\n"
            "2. 使用规范的教材章节命名格式，例如'必修一'、'必修二'、'选修'等\n"
            "3. 每个科目应该有清晰的层次结构\n"
            "4. 输出一个映射表，将原始章节名称映射到规范化后的标准名称\n"
            "\n"
            "只返回一个 JSON 对象，格式如下：\n"
            "{\n"
            "  \"subjectName\": {\n"
            "    \"原始名称1\": \"规范化名称\",\n"
            "    \"原始名称2\": \"规范化名称\"\n"
            "  }\n"
            "}\n"
            "\n"
            "知识点章节数据：\n"
            + subject_domains_text
        )

        self.btn_ai_domain.config(state=tk.DISABLED)
        self.status_label.config(text="AI normalizing domains...")

        def call_api():
            try:
                from volcenginesdkarkruntime import Ark
                api_key = os.getenv('ARK_API_KEY')
                if not api_key:
                    raise EnvironmentError("ARK_API_KEY environment variable not set.")
                client = Ark(
                    base_url='https://ark.cn-beijing.volces.com/api/v3',
                    api_key=api_key,
                )
                response = client.responses.create(
                    model="deepseek-v4-flash-260425",
                    input=[{"role": "user", "content": prompt}],
                )
                text = ""
                for item in response.output:
                    if hasattr(item, "content") and item.content:
                        for block in item.content:
                            if hasattr(block, "text"):
                                text += block.text

                start = text.find("{")
                end = text.rfind("}") + 1
                if start == -1 or end == 0:
                    raise ValueError("No JSON found in AI response.")
                result = json.loads(text[start:end])
                self.after(0, lambda: self._apply_domain_normalization(result))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda: self._domain_normalize_error(err_msg))

        threading.Thread(target=call_api, daemon=True).start()

    def _apply_domain_normalization(self, result):
        topics = self.topics_data.get("topics", [])
        changed_count = 0

        for t in topics:
            subj = t.get("subject")
            old_domain = t.get("domain", "")
            if subj in result and old_domain in result[subj]:
                new_domain = result[subj][old_domain]
                if new_domain != old_domain:
                    t["domain"] = new_domain
                    changed_count += 1

        self.topics_data["topicCount"] = len(topics)
        self._save_files()
        self._refresh_topic_list()

        if self.current_topic_id:
            for t in topics:
                if t["id"] == self.current_topic_id:
                    self._fill_form(t)
                    break

        self.btn_ai_domain.config(state=tk.NORMAL)
        self.status_label.config(text=f"Domain normalization complete. Changed {changed_count} topics.")
        messagebox.showinfo("Complete", f"Successfully normalized {changed_count} domain names.")

    def _domain_normalize_error(self, msg):
        self.btn_ai_domain.config(state=tk.NORMAL)
        self.status_label.config(text="AI failed.")
        messagebox.showerror("AI Error", msg)

    def _ai_normalize_centrality(self):
        topics = self.topics_data.get("topics", [])
        if not topics:
            messagebox.showinfo("Info", "No topics found.")
            return

        topics_text = ""
        for t in topics:
            topics_text += (
                f"- ID: {t['id']}\n"
                f"  Name: {t.get('name', '')}\n"
                f"  Type: {t.get('type', '')}\n"
                f"  Subject: {t.get('subject', '')}\n"
                f"  Domain: {t.get('domain', '')}\n"
                f"  Current Centrality: {t.get('centrality', 0.5)}\n"
            )

        prompt = (
            "你是一个高中课程专家。请为以下知识点评估并分配中心度（centrality）分数。\n"
            "中心度定义：\n"
            "- 0.0-0.3: 边缘知识点，属于分支内容或拓展知识\n"
            "- 0.3-0.6: 中等中心度，是重要的知识点但不是核心\n"
            "- 0.6-0.85: 高中心度，是学科的核心知识点\n"
            "- 0.85-1.0: 极高中心度，是整个学科体系的基石和核心概念\n"
            "\n"
            "评估标准：\n"
            "1. 概念型（CONCEPTUAL）核心概念通常具有较高中心度\n"
            "2. 程序型（PROCEDURAL）基础算法和方法通常具有较高中心度\n"
            "3. 表征型（REPRESENTATIONAL）基础表示方法具有较高中心度\n"
            "4. 语言型（LANGUAGE）和元认知型（META）通常中心度较低\n"
            "5. 必修内容通常比选修内容中心度高\n"
            "6. 基础性知识（如集合、函数、方程）通常中心度高于应用知识\n"
            "\n"
            "输出格式：只返回一个 JSON 对象，将每个知识点的 ID 映射到中心度数值（0-1 的浮点数）\n"
            "{\n"
            "  \"topicId\": 0.75,\n"
            "  \"topicId2\": 0.45\n"
            "}\n"
            "\n"
            "知识点数据：\n"
            + topics_text
        )

        self.btn_ai_centrality.config(state=tk.DISABLED)
        self.status_label.config(text="AI normalizing centrality...")

        def call_api():
            try:
                from volcenginesdkarkruntime import Ark
                api_key = os.getenv('ARK_API_KEY')
                if not api_key:
                    raise EnvironmentError("ARK_API_KEY environment variable not set.")
                client = Ark(
                    base_url='https://ark.cn-beijing.volces.com/api/v3',
                    api_key=api_key,
                )
                response = client.responses.create(
                    model="deepseek-v4-flash-260425",
                    input=[{"role": "user", "content": prompt}],
                )
                text = ""
                for item in response.output:
                    if hasattr(item, "content") and item.content:
                        for block in item.content:
                            if hasattr(block, "text"):
                                text += block.text

                start = text.find("{")
                end = text.rfind("}") + 1
                if start == -1 or end == 0:
                    raise ValueError("No JSON found in AI response.")
                result = json.loads(text[start:end])
                self.after(0, lambda: self._apply_centrality_normalization(result))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda: self._centrality_normalize_error(err_msg))

        threading.Thread(target=call_api, daemon=True).start()

    def _apply_centrality_normalization(self, result):
        topics = self.topics_data.get("topics", [])
        changed_count = 0

        for t in topics:
            topic_id = t["id"]
            if topic_id in result:
                new_centrality = float(result[topic_id])
                old_centrality = t.get("centrality", 0.5)
                if abs(new_centrality - old_centrality) > 0.001:
                    t["centrality"] = new_centrality
                    changed_count += 1

        self.topics_data["topicCount"] = len(topics)
        self._save_files()
        self._refresh_topic_list()

        if self.current_topic_id:
            for t in topics:
                if t["id"] == self.current_topic_id:
                    self._fill_form(t)
                    break

        self.btn_ai_centrality.config(state=tk.NORMAL)
        self.status_label.config(text=f"Centrality normalization complete. Changed {changed_count} topics.")
        messagebox.showinfo("Complete", f"Successfully normalized centrality for {changed_count} topics.")

    def _centrality_normalize_error(self, msg):
        self.btn_ai_centrality.config(state=tk.NORMAL)
        self.status_label.config(text="AI failed.")
        messagebox.showerror("AI Error", msg)

    def _save_files(self):
        save_json(TOPICS_FILE, self.topics_data)
        save_json(DEPS_FILE, self.deps_data)


if __name__ == "__main__":
    app = TaxonomyEditor()
    app.mainloop()
