# ShrinkPDF

แอป Windows ลากไฟล์ PDF มาวางแล้วบีบอัดทันที · Drag-and-drop Windows app to shrink PDFs · PDF をドラッグするだけで圧縮する Windows アプリ

**🌐 ภาษา / Language / 言語:** [ไทย](#thai) · [English](#english) · [日本語](#japanese)

---

<a id="thai"></a>

## 🇹🇭 ภาษาไทย

แอป Windows สำหรับบีบอัด PDF ด้วยการย่อและ re-encode รูปภาพที่ฝังอยู่ในไฟล์
**ลากไฟล์ PDF มาวางในหน้าต่าง แล้วโปรแกรมจะบีบให้ทันที** ไม่ต้องลง Python ไม่ต้องพิมพ์คำสั่ง

### สำหรับคนที่รับ `ShrinkPDF.exe` ไปใช้

1. ดับเบิลคลิก `ShrinkPDF.exe`
2. ลากไฟล์ PDF มาวางในหน้าต่าง (หรือกดปุ่ม **เลือกไฟล์…**)
3. รอสักครู่ — โปรแกรมจะโชว์ขนาดก่อน/หลัง เช่น `12.3 MB → 3.1 MB`

> ⚠️ **โปรแกรมเซฟทับไฟล์เดิม** (ใช้ชื่อเดิม ไม่เก็บสำรอง) ถ้าต้องการเก็บต้นฉบับ ให้ก๊อปปี้ไฟล์ไว้ก่อนลากเข้าโปรแกรม
> ถ้าบีบแล้วไม่เล็กลง โปรแกรมจะไม่แตะไฟล์เดิมและขึ้นว่า "ไฟล์นี้เล็กที่สุดแล้ว"
>
> ค่าบีบอัดตายตัว: ย่อรูปให้ด้านยาวไม่เกิน **900px** คุณภาพ JPEG **70** ทีละไฟล์

ไฟล์ `.exe` รวมทุกอย่างไว้ในตัว ส่งให้ใครก็ได้ผ่าน USB / อีเมล / แชต เปิดได้เลยบน Windows

### สำหรับนักพัฒนา (build / แก้ไข)

```powershell
# ติดตั้ง dependency
python -m pip install -r requirements.txt
python -m pip install pyinstaller pytest   # เครื่องมือ build + test

python -m pytest tests -q   # รันเทสต์
python app.py               # รันแบบ dev (ไม่ต้อง build)
.\build.ps1                 # build เป็น .exe -> dist\ShrinkPDF.exe
```

### โครงสร้างโปรเจกต์

| ไฟล์ | หน้าที่ |
|------|---------|
| `core.py` | logic บีบ PDF (บริสุทธิ์ เทสต์ได้) — `shrink_pdf`, `shrink_pdf_inplace`, `Report` |
| `app.py` | หน้าต่าง GUI ลากไฟล์เข้า (tkinter + tkinterdnd2) |
| `tests/` | เทสต์ pytest สำหรับ core และตัวแกะ path |
| `build.ps1` | คำสั่งสร้าง `.exe` ด้วย PyInstaller |
| `docs/superpowers/specs/` | เอกสารออกแบบ |

สถาปัตยกรรม: แยก **core** (logic) ออกจาก **GUI** (interface) ชัดเจน — GUI เป็นแค่ผู้เรียกใช้ core
หนึ่งราย ทำให้เทสต์ logic ได้โดยไม่ต้องเปิดหน้าต่าง และนำ core ไปใช้ซ้ำที่อื่นได้

---

<a id="english"></a>

## 🇬🇧 English

A Windows app that shrinks PDFs by downscaling and re-encoding their embedded images.
**Drag a PDF onto the window and it is compressed instantly** — no Python, no command line.

### For people who receive `ShrinkPDF.exe`

1. Double-click `ShrinkPDF.exe`
2. Drag a PDF onto the window (or click the **Choose file…** button)
3. Wait a moment — it shows the before/after size, e.g. `12.3 MB → 3.1 MB`

> ⚠️ **It overwrites the original file** (same name, no backup). If you want to keep the
> original, make a copy before dragging it in.
> If shrinking yields no gain, the file is left untouched and it reports "already smallest".
>
> Fixed settings: downscale images to a longest side of **900px**, JPEG quality **70**, one file at a time.

The `.exe` bundles everything. Send it to anyone via USB / email / chat and it runs directly on Windows.

### For developers (build / modify)

```powershell
# Install dependencies
python -m pip install -r requirements.txt
python -m pip install pyinstaller pytest   # build + test tools

python -m pytest tests -q   # run the tests
python app.py               # run in dev mode (no build)
.\build.ps1                 # build the .exe -> dist\ShrinkPDF.exe
```

### Project structure

| File | Purpose |
|------|---------|
| `core.py` | PDF-shrinking logic (pure, testable) — `shrink_pdf`, `shrink_pdf_inplace`, `Report` |
| `app.py` | drag-and-drop GUI window (tkinter + tkinterdnd2) |
| `tests/` | pytest tests for the core and the drop-path parser |
| `build.ps1` | PyInstaller command that builds the `.exe` |
| `docs/superpowers/specs/` | design document |

Architecture: the **core** (logic) is cleanly separated from the **GUI** (interface) — the GUI is
just one caller of the core, so the logic can be tested without opening a window and the core can
be reused elsewhere.

---

<a id="japanese"></a>

## 🇯🇵 日本語

PDF に埋め込まれた画像を縮小・再エンコードして PDF を圧縮する Windows アプリです。
**PDF をウィンドウにドラッグするだけで即座に圧縮します** — Python のインストールもコマンド入力も不要です。

### `ShrinkPDF.exe` を受け取った方へ

1. `ShrinkPDF.exe` をダブルクリック
2. PDF をウィンドウにドラッグ（または **「ファイルを選択…」** ボタンをクリック）
3. しばらく待つと、圧縮前後のサイズが表示されます（例: `12.3 MB → 3.1 MB`）

> ⚠️ **元のファイルを上書きします**（同じ名前・バックアップなし）。原本を残したい場合は、
> ドラッグする前にコピーを取ってください。
> 圧縮しても小さくならない場合は、ファイルに手を加えず「すでに最小です」と表示します。
>
> 設定は固定: 画像の長辺を最大 **900px** に縮小、JPEG 品質 **70**、1 ファイルずつ。

`.exe` にはすべて同梱されています。USB・メール・チャットで誰にでも送れて、Windows ですぐ実行できます。

### 開発者向け（ビルド／改変）

```powershell
# 依存関係のインストール
python -m pip install -r requirements.txt
python -m pip install pyinstaller pytest   # ビルド・テスト用ツール

python -m pytest tests -q   # テストの実行
python app.py               # 開発モードで実行（ビルド不要）
.\build.ps1                 # .exe をビルド -> dist\ShrinkPDF.exe
```

### プロジェクト構成

| ファイル | 役割 |
|------|---------|
| `core.py` | PDF 圧縮ロジック（純粋・テスト可能）— `shrink_pdf`, `shrink_pdf_inplace`, `Report` |
| `app.py` | ドラッグ&ドロップの GUI ウィンドウ（tkinter + tkinterdnd2） |
| `tests/` | core とパス解析の pytest テスト |
| `build.ps1` | PyInstaller で `.exe` を作るコマンド |
| `docs/superpowers/specs/` | 設計ドキュメント |

アーキテクチャ: **core**（ロジック）と **GUI**（インターフェース）を明確に分離しています。
GUI は core の一利用者にすぎないため、ウィンドウを開かずにロジックをテストでき、core を別の場所で
再利用できます。
