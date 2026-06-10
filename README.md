# ShrinkPDF

แอป Windows สำหรับบีบอัด PDF ด้วยการย่อและ re-encode รูปภาพที่ฝังอยู่ในไฟล์
**ลากไฟล์ PDF มาวางในหน้าต่าง แล้วโปรแกรมจะบีบให้ทันที** ไม่ต้องลง Python ไม่ต้องพิมพ์คำสั่ง

---

## สำหรับคนที่รับ `ShrinkPDF.exe` ไปใช้

1. ดับเบิลคลิก `ShrinkPDF.exe`
2. ลากไฟล์ PDF มาวางในหน้าต่าง (หรือกดปุ่ม **เลือกไฟล์…**)
3. รอสักครู่ — โปรแกรมจะโชว์ขนาดก่อน/หลัง เช่น `12.3 MB → 3.1 MB`

> ⚠️ **โปรแกรมเซฟทับไฟล์เดิม** (ใช้ชื่อเดิม ไม่เก็บสำรอง) ถ้าต้องการเก็บต้นฉบับ ให้ก๊อปปี้ไฟล์ไว้ก่อนลากเข้าโปรแกรม
>
> ค่าบีบอัดตายตัว: ย่อรูปให้ด้านยาวไม่เกิน **900px** คุณภาพ JPEG **70** ทีละไฟล์

ไฟล์ `.exe` รวมทุกอย่างไว้ในตัว ส่งให้ใครก็ได้ผ่าน USB / อีเมล / แชต เปิดได้เลยบน Windows

---

## สำหรับนักพัฒนา (build / แก้ไข)

### ติดตั้ง dependency

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller pytest   # เครื่องมือ build + test
```

### รันเทสต์

```powershell
python -m pytest tests -q
```

### รันแบบ dev (ไม่ต้อง build)

```powershell
python app.py
```

### Build เป็น `.exe`

```powershell
.\build.ps1
```

ได้ผลลัพธ์ที่ `dist\ShrinkPDF.exe`

---

## โครงสร้างโปรเจกต์

| ไฟล์ | หน้าที่ |
|------|---------|
| `core.py` | logic บีบ PDF (บริสุทธิ์ เทสต์ได้) — `shrink_pdf`, `shrink_pdf_inplace`, `Report` |
| `app.py` | หน้าต่าง GUI ลากไฟล์เข้า (tkinter + tkinterdnd2) |
| `tests/` | เทสต์ pytest สำหรับ core และตัวแกะ path |
| `build.ps1` | คำสั่งสร้าง `.exe` ด้วย PyInstaller |
| `docs/superpowers/specs/` | เอกสารออกแบบ |

สถาปัตยกรรม: แยก **core** (logic) ออกจาก **GUI** (interface) ชัดเจน — GUI เป็นแค่ผู้เรียกใช้ core
หนึ่งราย ทำให้เทสต์ logic ได้โดยไม่ต้องเปิดหน้าต่าง และนำ core ไปใช้ซ้ำที่อื่นได้
