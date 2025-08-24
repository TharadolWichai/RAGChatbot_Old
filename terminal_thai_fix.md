# แก้ไขปัญหาภาษาไทยใน Windows Terminal

## 🔍 ปัญหา
Windows Terminal/PowerShell ไม่แสดงสระบน-ล่างภาษาไทยเวลาพิมพ์
- "ญานิกา" → กลายเป็น "ญานกา"  
- "มัลลิกา" → กลายเป็น "มลลกา"
- "วิชิราวุธ" → กลายเป็น "วชราวธ"

## 🚀 วิธีแก้ไข

### 1. **ใช้ Windows Terminal ใหม่**
```powershell
# ติดตั้ง Windows Terminal จาก Microsoft Store
# หรือใช้ WSL (Windows Subsystem for Linux)
```

### 2. **ตั้งค่า Font ที่รองรับภาษาไทย**
- เปิด Terminal Settings (Ctrl + ,)
- เลือก Font: "Cascadia Code", "Consolas", หรือ "Tahoma"
- เปิดใช้งาน "Use Unicode UTF-8"

### 3. **ใช้ Code Page UTF-8**
```cmd
chcp 65001
```

### 4. **ใช้ PowerShell 7+**
```powershell
# ติดตั้ง PowerShell 7
winget install Microsoft.PowerShell
```

### 5. **Copy-Paste แทนการพิมพ์**
- คัดลอกชื่อจากที่อื่น (เช่น Notepad) 
- วางใน Terminal

## ✅ ระบบได้รับการปรับปรุงแล้ว
ตอนนี้ระบบสามารถแก้ไขการสะกดที่ขาดสระอัตโนมัติ:

```python
# ตัวอย่าง
"ญานกา" → "ญานิกา"
"มลลกา" → "มัลลิกา" 
"วชราวธ" → "วชิราวุธ"
```

## 🎯 วิธีใช้งาน
1. พิมพ์ชื่อแม้จะขาดสระ ระบบจะแก้ไขให้
2. หรือ copy-paste ชื่อเต็มจากที่อื่น
3. ระบบจะค้นหาได้ทั้งสองแบบ
