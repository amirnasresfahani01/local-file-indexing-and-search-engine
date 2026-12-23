"""Rank local file names and HTML text with SQLite FTS5."""

import argparse
import os
import sqlite3
from pathlib import Path

from search_files import html_text


def ranked(root, query, limit=20):
    root = Path(root)
    terms = query.split()
    if not root.is_dir() or not terms or not 1 <= limit <= 500:
        raise ValueError("Choose a directory, search words and a limit from 1 to 500")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE VIRTUAL TABLE docs USING fts5(path UNINDEXED, name, body)")
        for folder, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if not (Path(folder) / d).is_junction()]
            for name in files:
                p = Path(folder) / name
                if p.is_symlink() or not p.is_file():
                    continue
                try:
                    body = html_text(p)
                except OSError:
                    body = ""
                db.execute(
                    "INSERT INTO docs VALUES(?,?,?)",
                    (p.relative_to(root).as_posix(), name, body),
                )
        phrase = " AND ".join('"' + word.replace('"', '""') + '"' for word in terms)
        return [
            r[0]
            for r in db.execute(
                "SELECT path FROM docs WHERE docs MATCH ? ORDER BY bm25(docs,0,6,1),path LIMIT ?",
                (phrase, limit),
            )
        ]
    finally:
        db.close()


def window():
    import tkinter as tk
    from concurrent.futures import ThreadPoolExecutor
    from tkinter import filedialog, ttk

    app = tk.Tk()
    app.title("Local search")
    app.geometry("740x440")
    folder = tk.StringVar()
    ttk.Button(
        app, text="Choose folder", command=lambda: folder.set(filedialog.askdirectory())
    ).pack()
    ttk.Label(app, textvariable=folder).pack()
    box = ttk.Entry(app)
    box.pack(fill="x", padx=16)
    results = tk.Listbox(app)
    pool = ThreadPoolExecutor(1)

    def start():
        if not folder.get():
            return
        button.configure(state="disabled")
        results.delete(0, "end")
        job = pool.submit(ranked, folder.get(), box.get())

        def poll():
            if not job.done():
                app.after(80, poll)
                return
            button.configure(state="normal")
            if job.exception():
                results.insert("end", str(job.exception()))
            else:
                results.insert("end", *(job.result() or ["No matches"]))

        poll()

    button = ttk.Button(app, text="Search top 20", command=start)
    button.pack(pady=8)
    results.pack(fill="both", expand=True, padx=16, pady=8)
    app.mainloop()
    pool.shutdown(wait=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?")
    parser.add_argument("query", nargs="?")
    args = parser.parse_args()
    if args.folder and args.query:
        for path in ranked(args.folder, args.query):
            print(path)
    elif not args.folder and not args.query:
        window()
    else:
        parser.error("Provide both a folder and a query")
