import tkinter as tk
from tkinter import ttk, messagebox
import json
import webbrowser
import os
import sys

DATA_DIR = r"E:\doc_launcher"
os.makedirs(DATA_DIR, exist_ok=True)
DATA_FILE = os.path.join(DATA_DIR, "links.json")

DEFAULT_LINKS = [
    {"name": "GitHub", "url": "https://github.com"},
    {"name": "Google", "url": "https://www.google.com"},
]

COLORS = {
    "bg":        "#f0f2f5",
    "header":    "#1e2a3a",
    "accent":    "#4a90d9",
    "accent2":   "#e74c3c",
    "text":      "#2c3e50",
    "subtle":    "#95a5a6",
    "white":     "#ffffff",
    "row_odd":   "#ffffff",
    "row_even":  "#f7f8fa",
    "row_sel":   "#d6eaf8",
}


def load_links():
    if not os.path.exists(DATA_FILE):
        return list(DEFAULT_LINKS)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_links(links):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(links, f, ensure_ascii=False, indent=2)


class LinkLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("网站记录工具")
        self.root.geometry("780x620")
        self.root.minsize(500, 400)
        self.root.configure(bg=COLORS["bg"])

        self.links = load_links()
        self._setup_styles()
        self._build_ui()
        self._refresh_tree()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Header.TFrame", background=COLORS["header"])
        style.configure("Body.TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["white"])

        style.configure(
            "Treeview",
            background=COLORS["white"],
            foreground=COLORS["text"],
            rowheight=36,
            fieldbackground=COLORS["white"],
            font=("Microsoft YaHei", 10),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["bg"],
            foreground=COLORS["text"],
            font=("Microsoft YaHei", 10, "bold"),
            relief="flat",
            borderwidth=0,
            padding=(10, 8),
        )
        style.map("Treeview",
            background=[("selected", COLORS["row_sel"])],
            foreground=[("selected", COLORS["text"])],
        )

        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground=COLORS["white"],
            borderwidth=0,
            focusthickness=0,
            font=("Microsoft YaHei", 9),
            padding=(14, 5),
        )
        style.map("Accent.TButton",
            background=[("active", "#357abd"), ("pressed", "#2a6cb5")],
        )

        style.configure(
            "Outline.TButton",
            background=COLORS["white"],
            foreground=COLORS["text"],
            borderwidth=1,
            focusthickness=0,
            font=("Microsoft YaHei", 9),
            padding=(14, 5),
        )
        style.map("Outline.TButton",
            background=[("active", "#e8ebef"), ("pressed", "#dde1e5")],
        )

        style.configure(
            "Danger.TButton",
            background=COLORS["accent2"],
            foreground=COLORS["white"],
            borderwidth=0,
            focusthickness=0,
            font=("Microsoft YaHei", 9),
            padding=(14, 5),
        )
        style.map("Danger.TButton",
            background=[("active", "#c0392b"), ("pressed", "#a93226")],
        )

    def _build_ui(self):
        # ====== 头部 ======
        header = ttk.Frame(self.root, style="Header.TFrame", padding=(20, 16))
        header.pack(fill=tk.X)

        title_frame = tk.Frame(header, bg=COLORS["header"])
        title_frame.pack(side=tk.LEFT)

        tk.Label(
            title_frame, text="◆", font=("Microsoft YaHei", 18),
            bg=COLORS["header"], fg=COLORS["accent"],
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(
            title_frame, text="网站记录工具", font=("Microsoft YaHei", 16, "bold"),
            bg=COLORS["header"], fg=COLORS["white"],
        ).pack(side=tk.LEFT)

        tk.Label(
            header, text=f"共 {len(self.links)} 个链接", font=("Microsoft YaHei", 9),
            bg=COLORS["header"], fg="#7f8c8d",
        ).pack(side=tk.RIGHT)

        self.count_label = header.winfo_children()[-1]

        # ====== 主体 ======
        body = ttk.Frame(self.root, style="Body.TFrame", padding=(20, 12))
        body.pack(fill=tk.BOTH, expand=True)

        # 搜索 + 操作栏
        toolbar = ttk.Frame(body, style="Body.TFrame")
        toolbar.pack(fill=tk.X, pady=(0, 10))

        search_frame = ttk.Frame(toolbar, style="Body.TFrame")
        search_frame.pack(side=tk.LEFT)

        tk.Label(
            search_frame, text=">", font=("Microsoft YaHei", 10, "bold"),
            bg=COLORS["bg"], fg=COLORS["subtle"],
        ).pack(side=tk.LEFT, padx=(0, 4))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._refresh_tree())
        search_entry = ttk.Entry(
            search_frame, textvariable=self.search_var, width=26,
            font=("Microsoft YaHei", 10),
        )
        search_entry.pack(side=tk.LEFT)

        btn_frame = ttk.Frame(toolbar, style="Body.TFrame")
        btn_frame.pack(side=tk.RIGHT)

        ttk.Button(btn_frame, text="＋ 添加", style="Accent.TButton",
                   command=self._add_link).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_frame, text="✎ 编辑", style="Outline.TButton",
                   command=self._edit_link).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_frame, text="✕ 删除", style="Danger.TButton",
                   command=self._delete_link).pack(side=tk.RIGHT, padx=(6, 0))

        # 列表
        card = ttk.Frame(body, style="Card.TFrame")
        card.pack(fill=tk.BOTH, expand=True)

        columns = ("name", "url")
        self.tree = ttk.Treeview(
            card, columns=columns, show="headings",
            selectmode="browse",
        )
        self.tree.heading("name", text="  名称")
        self.tree.heading("url", text="网址")
        self.tree.column("name", width=160, minwidth=100, stretch=False)
        self.tree.column("url", width=400, minwidth=200, stretch=True)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-Button-1>", lambda e: self._open_link())
        self.tree.bind("<Return>", lambda e: self._open_link())

        scrollbar = ttk.Scrollbar(card, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # 为奇偶行设置交替背景色
        self.tree.tag_configure("odd", background=COLORS["row_odd"])
        self.tree.tag_configure("even", background=COLORS["row_even"])

        # ====== 底部 ======
        footer = ttk.Frame(self.root, style="Body.TFrame", padding=(20, 10))
        footer.pack(fill=tk.X)

        tk.Label(
            footer, text="双击或按 Enter 打开",
            font=("Microsoft YaHei", 8), bg=COLORS["bg"], fg=COLORS["subtle"],
        ).pack(side=tk.LEFT)

        tk.Button(
            footer, text="  复制  ", command=self._copy_link,
            font=("Microsoft YaHei", 9), bg="#ffffff", fg=COLORS["text"],
            relief="solid", bd=1, padx=12, pady=4, cursor="hand2",
            activebackground="#e8ebef",
        ).pack(side=tk.RIGHT, padx=(6, 0))

        tk.Button(
            footer, text="  打开  ", command=self._open_link,
            font=("Microsoft YaHei", 9, "bold"), bg=COLORS["accent"], fg=COLORS["white"],
            relief="flat", bd=0, padx=12, pady=4, cursor="hand2",
            activebackground="#357abd", activeforeground=COLORS["white"],
        ).pack(side=tk.RIGHT, padx=(6, 0))

    # ==================== 数据 ====================

    def _refresh_tree(self):
        query = self.search_var.get().strip().lower()
        for item in self.tree.get_children():
            self.tree.delete(item)

        self._filtered_indices = []
        for i, link in enumerate(self.links):
            if query and query not in link["name"].lower() and query not in link["url"].lower():
                continue
            self._filtered_indices.append(i)
            tag = "even" if len(self._filtered_indices) % 2 == 1 else "odd"
            self.tree.insert("", tk.END, iid=str(i), values=(f"  {link['name']}", link["url"]), tags=(tag,))

        self.count_label.config(text=f"共 {len(self._filtered_indices)} 个链接")

    def _get_selected_link(self):
        sel = self.tree.selection()
        if not sel:
            return None
        idx = int(sel[0])
        return self.links[idx]

    def _open_link(self):
        link = self._get_selected_link()
        if link is None:
            messagebox.showinfo("提示", "请先选择一个链接")
            return
        webbrowser.open(link["url"])

    def _copy_link(self):
        link = self._get_selected_link()
        if link is None:
            messagebox.showinfo("提示", "请先选择一个链接")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(link["url"])

    def _add_link(self):
        dialog = LinkDialog(self.root, "添加链接")
        self.root.wait_window(dialog)
        if dialog.result:
            self.links.append(dialog.result)
            save_links(self.links)
            self._refresh_tree()

    def _edit_link(self):
        link = self._get_selected_link()
        if link is None:
            messagebox.showinfo("提示", "请先选择一个链接")
            return
        dialog = LinkDialog(self.root, "编辑链接", name=link["name"], url=link["url"])
        self.root.wait_window(dialog)
        if dialog.result:
            idx = self.links.index(link)
            self.links[idx] = dialog.result
            save_links(self.links)
            self._refresh_tree()

    def _delete_link(self):
        link = self._get_selected_link()
        if link is None:
            messagebox.showinfo("提示", "请先选择一个链接")
            return
        if messagebox.askyesno("确认", f"确定删除「{link['name']}」吗？"):
            self.links.remove(link)
            save_links(self.links)
            self._refresh_tree()


class LinkDialog(tk.Toplevel):
    def __init__(self, parent, title, name="", url=""):
        super().__init__(parent)
        self.title(title)
        self._dialog_title = title
        self.result = None
        self.geometry("440x200")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.transient(parent)
        self.attributes("-topmost", True)

        self._build(name, url)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.update_idletasks()
        self.name_entry.focus_set()
        self.lift()
        self.focus_force()
        self.grab_set()

    def _build(self, name, url):
        # 标题
        title_bar = tk.Frame(self, bg=COLORS["header"], height=40)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        tk.Label(
            title_bar, text=f"  {self._dialog_title}", font=("Microsoft YaHei", 11, "bold"),
            bg=COLORS["header"], fg=COLORS["white"],
        ).pack(side=tk.LEFT, padx=14, pady=8)

        # 表单
        form = tk.Frame(self, bg=COLORS["white"])
        form.pack(fill=tk.BOTH, expand=True, padx=1, pady=(0, 1))

        inner = tk.Frame(form, bg=COLORS["white"], padx=20, pady=16)
        inner.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            inner, text="名称", font=("Microsoft YaHei", 10, "bold"),
            bg=COLORS["white"], fg=COLORS["text"],
        ).grid(row=0, column=0, sticky=tk.W, pady=(0, 2))
        self.name_var = tk.StringVar(value=name)
        self.name_entry = tk.Entry(
            inner, textvariable=self.name_var, width=42,
            font=("Microsoft YaHei", 11), bg="#f8f9fa",
            relief="solid", bd=1, highlightthickness=0,
        )
        self.name_entry.grid(row=1, column=0, columnspan=2, pady=(0, 10))

        tk.Label(
            inner, text="网址", font=("Microsoft YaHei", 10, "bold"),
            bg=COLORS["white"], fg=COLORS["text"],
        ).grid(row=2, column=0, sticky=tk.W, pady=(0, 2))
        self.url_var = tk.StringVar(value=url)
        self.url_entry = tk.Entry(
            inner, textvariable=self.url_var, width=42,
            font=("Microsoft YaHei", 11), bg="#f8f9fa",
            relief="solid", bd=1, highlightthickness=0,
        )
        self.url_entry.grid(row=3, column=0, columnspan=2, pady=(0, 12))

        # 按钮
        btn_area = tk.Frame(form, bg=COLORS["white"])
        btn_area.pack(fill=tk.X, padx=20, pady=(0, 16))

        cancel_btn = tk.Button(
            btn_area, text="取消", command=self.destroy,
            font=("Microsoft YaHei", 10), bg="#e8ebef", fg=COLORS["text"],
            relief="flat", padx=20, pady=6, cursor="hand2",
            activebackground="#dde1e5",
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(8, 0))

        confirm_btn = tk.Button(
            btn_area, text="确定", command=self._confirm,
            font=("Microsoft YaHei", 10, "bold"), bg=COLORS["accent"], fg=COLORS["white"],
            relief="flat", padx=24, pady=6, cursor="hand2",
            activebackground="#357abd", activeforeground=COLORS["white"],
        )
        confirm_btn.pack(side=tk.RIGHT)

        self.bind("<Return>", lambda e: self._confirm())
        self.bind("<Escape>", lambda e: self.destroy())

    def _confirm(self):
        name = self.name_var.get().strip()
        url = self.url_var.get().strip()
        if not name:
            messagebox.showwarning("提示", "请输入名称", parent=self)
            self.name_entry.focus_set()
            return
        if not url:
            messagebox.showwarning("提示", "请输入网址", parent=self)
            self.url_entry.focus_set()
            return
        if "://" not in url:
            url = "https://" + url
        self.result = {"name": name, "url": url}
        self.destroy()


def main():
    root = tk.Tk()
    LinkLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
