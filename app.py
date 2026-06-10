"""Drag-and-drop Windows GUI for ShrinkPDF.

Drag one PDF onto the window (or use the button); the file is shrunk in place
using the fixed defaults from core. The actual shrinking runs on a worker
thread so the window stays responsive.
"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from tkinterdnd2 import DND_FILES, TkinterDnD

import core


def parse_dropped_path(data: str) -> str:
    """Extract the first file path from a tkinterdnd2 <<Drop>> data string.

    tkinterdnd2 wraps paths containing spaces in braces (``{C:/a b.pdf}``) and
    separates multiple dropped files with spaces. We only handle one file, so
    we return the first.
    """
    data = data.strip()
    if not data:
        return ""
    if data[0] == "{":
        end = data.find("}")
        if end != -1:
            return data[1:end]
        return data[1:].strip()
    return data.split()[0]


class ShrinkApp:
    def __init__(self, root: "TkinterDnD.Tk") -> None:
        self.root = root
        self.busy = False

        root.title("ShrinkPDF")
        root.geometry("440x280")
        root.resizable(False, False)

        self.drop = tk.Label(
            root,
            text="ลากไฟล์ PDF มาวางที่นี่",
            relief="ridge",
            borderwidth=2,
            font=("Segoe UI", 13),
            justify="center",
        )
        self.drop.pack(fill="both", expand=True, padx=16, pady=(16, 8))
        self.drop.drop_target_register(DND_FILES)
        self.drop.dnd_bind("<<Drop>>", self.on_drop)

        self.button = tk.Button(root, text="เลือกไฟล์…", command=self.on_browse)
        self.button.pack(pady=4)

        self.status = tk.Label(
            root,
            text="ใช้ค่ามาตรฐาน: ย่อรูป ≤ 900px, คุณภาพ 70  •  เซฟทับไฟล์เดิม",
            fg="gray",
            font=("Segoe UI", 9),
        )
        self.status.pack(pady=(4, 12))

    # --- event handlers -------------------------------------------------
    def on_drop(self, event) -> None:
        self.process(parse_dropped_path(event.data))

    def on_browse(self) -> None:
        path = filedialog.askopenfilename(
            title="เลือกไฟล์ PDF", filetypes=[("PDF files", "*.pdf")]
        )
        if path:
            self.process(path)

    # --- work -----------------------------------------------------------
    def process(self, path: str) -> None:
        if self.busy:
            return
        if not path or not path.lower().endswith(".pdf") or not os.path.isfile(path):
            messagebox.showwarning(
                "ไฟล์ไม่ถูกต้อง", "กรุณาลากไฟล์ .pdf ที่มีอยู่จริงเพียงไฟล์เดียว"
            )
            return
        self.busy = True
        self.set_status(f"กำลังบีบอัด…  {os.path.basename(path)}")
        threading.Thread(target=self._work, args=(path,), daemon=True).start()

    def _work(self, path: str) -> None:
        try:
            report = core.shrink_pdf_inplace(path)
        except Exception as exc:  # noqa: BLE001 - surfaced to the user
            self.root.after(0, self._finish_error, str(exc))
            return
        self.root.after(0, self._finish_ok, path, report)

    # --- callbacks on the UI thread ------------------------------------
    def _finish_ok(self, path: str, report: "core.Report") -> None:
        self.busy = False
        self.set_status(
            f"เสร็จ!  {report.before_mb:.1f} MB → {report.after_mb:.1f} MB"
            f"\n{os.path.basename(path)}"
        )

    def _finish_error(self, message: str) -> None:
        self.busy = False
        self.set_status("เกิดข้อผิดพลาด — ไฟล์เดิมไม่ถูกแตะต้อง")
        messagebox.showerror("บีบอัดไม่สำเร็จ", message)

    def set_status(self, text: str) -> None:
        self.status.config(text=text)


def main() -> None:
    root = TkinterDnD.Tk()
    ShrinkApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
