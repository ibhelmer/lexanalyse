# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
"""Desktop interface for LexAnalyse."""
import csv
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from analysis import frequencies, percentages, compare
from readers import read_document

ENCODINGS = ("auto", "ascii", "utf-8", "utf-8-sig", "utf-16", "utf-16-le",
             "utf-16-be", "utf-32", "utf-32-le", "utf-32-be", "iso-8859-1",
             "iso-8859-15", "cp1252", "cp1250", "cp850")
FILE_TYPES = [("Supported documents", "*.txt *.pdf *.html *.htm *.docx *.csv *.md *.log *.json *.xml"),
              ("All files", "*")]
EXAMPLES = Path(__file__).resolve().parent / "examples"

def analyze_document(path, encoding, mode, sensitive, references, reference_encoding):
    """Perform document extraction and analysis outside the GUI thread."""
    text, detected = read_document(path, encoding)
    counts = frequencies(text, mode, sensitive)
    if not counts:
        raise ValueError("No matching characters. Scanned PDFs require OCR.")
    results = []
    for ref in references:
        sample, _ = read_document(ref, reference_encoding)
        ref_counts = frequencies(sample, mode, sensitive)
        results.append((ref.name, percentages(ref_counts), compare(counts, ref_counts)))
    return counts, detected, results

class LexAnalyseApp:
    """Manage controls, background analysis and visual results."""

    def __init__(self, root):
        self.root = root
        root.title("LexAnalyse | Character Frequency Analyzer")
        root.geometry("1160x780")
        root.minsize(850, 600)
        self.path = tk.StringVar()
        self.encoding = tk.StringVar(value="auto")
        self.ref_encoding = tk.StringVar(value="auto")
        self.mode = tk.StringVar(value="letters")
        self.sensitive = tk.BooleanVar()
        self.top = tk.StringVar(value="30")
        self.status = tk.StringVar(value="Open a document to begin.")
        self.references = []
        self.counts = None
        self.input_paths = set()
        self.executor = ThreadPoolExecutor(max_workers=1)
        root.protocol("WM_DELETE_WINDOW", self.close)

        controls = ttk.LabelFrame(root, text="Document and analysis settings", padding=10)
        controls.pack(fill="x", padx=12, pady=8)
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, text="Document:").grid(row=0, column=0, sticky="w")
        ttk.Entry(controls, textvariable=self.path).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(controls, text="Open file...", command=self.open_file).grid(row=0, column=2)
        options = ttk.Frame(controls)
        options.grid(row=1, column=0, columnspan=3, sticky="ew", pady=8)
        ttk.Label(options, text="Encoding:").pack(side="left")
        ttk.Combobox(options, textvariable=self.encoding, values=ENCODINGS, width=14).pack(side="left", padx=5)
        ttk.Label(options, text="Mode:").pack(side="left", padx=(10, 0))
        ttk.Combobox(options, textvariable=self.mode, values=("letters", "symbols"),
                     state="readonly", width=9).pack(side="left", padx=5)
        ttk.Checkbutton(options, text="Case sensitive", variable=self.sensitive).pack(side="left", padx=8)
        ttk.Label(options, text="Chart characters:").pack(side="left", padx=(10, 0))
        ttk.Spinbox(options, from_=1, to=100, textvariable=self.top, width=5).pack(side="left")

        refs = ttk.LabelFrame(root, text="Reference texts", padding=8)
        refs.pack(fill="x", padx=12, pady=4)
        buttons = ttk.Frame(refs)
        buttons.pack(side="left", fill="y")
        for label, name in (("Danish example", "danish.txt"), ("English example", "english.txt"),
                            ("German example", "german.txt")):
            ttk.Button(buttons, text=label, command=lambda n=name: self.add_refs([EXAMPLES / n])).pack(fill="x")
        ttk.Button(buttons, text="Add files...", command=self.choose_refs).pack(fill="x")
        self.ref_list = tk.Listbox(refs, height=4, selectmode="extended")
        self.ref_list.pack(side="left", fill="both", expand=True, padx=8)
        right = ttk.Frame(refs)
        right.pack(side="left")
        ttk.Button(right, text="Remove selected", command=self.remove_refs).pack(fill="x")
        ttk.Label(right, text="Reference encoding:").pack()
        ttk.Combobox(right, textvariable=self.ref_encoding, values=ENCODINGS, width=14).pack()
        ttk.Label(right, text="Examples are small samples.").pack()

        actions = ttk.Frame(root, padding=(12, 4))
        actions.pack(fill="x")
        self.run_button = ttk.Button(actions, text="Analyze", command=self.start_analysis)
        self.run_button.pack(side="left")
        self.export_button = ttk.Button(actions, text="Export CSV...", command=self.export_csv, state="disabled")
        self.export_button.pack(side="left", padx=8)
        ttk.Button(actions, text="About", command=self.about).pack(side="right")

        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True, padx=12, pady=6)
        table_frame = ttk.Frame(tabs)
        chart_frame = ttk.Frame(tabs)
        comparison_frame = ttk.Frame(tabs)
        tabs.add(table_frame, text="Frequency table")
        tabs.add(chart_frame, text="Frequency chart")
        tabs.add(comparison_frame, text="Language comparison")
        self.table = ttk.Treeview(table_frame, columns=("char", "unicode", "count", "percent"), show="headings")
        for col, label in zip(("char", "unicode", "count", "percent"), ("Character", "Unicode", "Count", "Frequency (%)")):
            self.table.heading(col, text=label)
            self.table.column(col, width=135, anchor="center")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.figure = Figure(figsize=(9, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
        toolbar = NavigationToolbar2Tk(self.canvas, chart_frame, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(side="bottom", fill="x")
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.comparison = ttk.Treeview(comparison_frame, columns=("name", "distance"), show="headings")
        self.comparison.heading("name", text="Reference corpus")
        self.comparison.heading("distance", text="Total variation distance (0–1)")
        self.comparison.pack(fill="both", expand=True)
        ttk.Label(comparison_frame, text="Lower distance means greater similarity; not a language probability.").pack(pady=5)
        ttk.Label(root, textvariable=self.status, padding=8, wraplength=800).pack(fill="x")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=FILE_TYPES)
        if path:
            self.path.set(path)

    def choose_refs(self):
        self.add_refs(map(Path, filedialog.askopenfilenames(filetypes=FILE_TYPES)))

    def add_refs(self, paths):
        for path in paths:
            path = path.resolve()
            if path not in self.references:
                self.references.append(path)
                self.ref_list.insert("end", str(path))

    def remove_refs(self):
        for index in reversed(self.ref_list.curselection()):
            self.ref_list.delete(index)
            del self.references[index]

    def start_analysis(self):
        try:
            path = Path(self.path.get()).resolve()
            if not path.is_file():
                raise ValueError("Select an existing document.")
            top = int(self.top.get())
            if not 1 <= top <= 100:
                raise ValueError("Chart characters must be between 1 and 100.")
            refs = tuple(self.references)
            self.pending_paths = {path, *refs}
            self.run_button.configure(state="disabled")
            self.export_button.configure(state="disabled")
            self.status.set("Analyzing document...")
            future = self.executor.submit(analyze_document, path, self.encoding.get(),
                                          self.mode.get(), self.sensitive.get(), refs, self.ref_encoding.get())
            self.root.after(100, lambda: self.poll(future, path, top))
        except Exception as exc:
            messagebox.showerror("Analysis error", str(exc))

    def poll(self, future, path, top):
        # Tk widgets must only be updated on the main thread.
        if not future.done():
            self.root.after(100, lambda: self.poll(future, path, top))
            return
        try:
            counts, detected, references = future.result()
            self.render(counts, references, top)
            self.counts = counts
            self.input_paths = self.pending_paths
            self.status.set(f"{path.name} | Encoding: {detected} | Characters: {sum(counts.values()):,} | Unique: {len(counts):,}")
            self.export_button.configure(state="normal")
        except Exception as exc:
            self.counts = None
            self.status.set("Analysis failed.")
            messagebox.showerror("Analysis error", str(exc))
        finally:
            self.run_button.configure(state="normal")

    def render(self, counts, references, top):
        observed = percentages(counts)
        self.table.delete(*self.table.get_children())
        for char, count in counts.most_common():
            self.table.insert("", "end", values=(repr(char), f"U+{ord(char):04X}", count, f"{observed[char]:.4f}"))
        self.comparison.delete(*self.comparison.get_children())
        for name, _, distance in sorted(references, key=lambda x: x[2]):
            self.comparison.insert("", "end", values=(name, f"{distance:.4f}"))
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        chars = [char for char, _ in counts.most_common(top)]
        series = [("Analyzed document", observed)] + [(n, f) for n, f, _ in references]
        width = 0.8 / len(series)
        for i, (name, values) in enumerate(series):
            ax.bar([j + (i - (len(series)-1)/2)*width for j in range(len(chars))],
                   [values.get(c, 0) for c in chars], width, label=name)
        ax.set_xticks(range(len(chars)), [repr(c) for c in chars], rotation=60)
        ax.set_ylabel("Relative frequency (%)")
        ax.legend(fontsize="small")
        self.figure.tight_layout()
        self.canvas.draw()

    def export_csv(self):
        if self.counts is None:
            return
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not filename:
            return
        try:
            if Path(filename).resolve() in self.input_paths:
                raise ValueError("CSV output must not overwrite an input file.")
            values = percentages(self.counts)
            with open(filename, "w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["character", "code_point", "count", "percent"])
                for char, count in self.counts.most_common():
                    writer.writerow([repr(char), f"U+{ord(char):04X}", count, values[char]])
            self.status.set(f"Exported: {filename}")
        except Exception as exc:
            messagebox.showerror("Export error", str(exc))

    def about(self):
        messagebox.showinfo("About LexAnalyse", "LexAnalyse\nCopyright 2026 Ib Helmer Nielsen\nApache License 2.0")

    def close(self):
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()

def main():
    root = tk.Tk()
    app = LexAnalyseApp(root)
    if "--smoke-test" in sys.argv:
        # Exercise GUI creation, bundled reference data and rendering.
        counts, _, refs = analyze_document(EXAMPLES / "danish.txt", "auto", "letters", False,
                                           [EXAMPLES / "english.txt"], "auto")
        app.render(counts, refs, 20)
        root.update_idletasks()
        app.close()
        return
    root.mainloop()

if __name__ == "__main__":
    main()
