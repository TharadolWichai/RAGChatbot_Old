# คู่มือติดตั้ง Font สำหรับภาษาไทย

## 🎯 Font ที่แนะนำ

### 1. **Cascadia Code** (Microsoft)
```powershell
# ติดตั้งผ่าน Winget
winget install Microsoft.CascadiaCode
```
หรือดาวน์โหลดจาก: https://github.com/microsoft/cascadia-code

### 2. **JetBrains Mono** (JetBrains)
ดาวน์โหลดจาก: https://www.jetbrains.com/mono/

### 3. **Sarabun** (Google Fonts)
ดาวน์โหลดจาก: https://fonts.google.com/specimen/Sarabun

## 🔧 วิธีติดตั้ง Font

### Windows:
1. ดาวน์โหลดไฟล์ .ttf หรือ .otf
2. คลิกขวาที่ไฟล์ → "Install"
3. หรือคัดลอกไปที่ `C:\Windows\Fonts\`

### ตั้งค่าใน VS Code:
```json
{
    "editor.fontFamily": "'Cascadia Code', 'Tahoma', 'Sarabun', monospace",
    "editor.fontSize": 14,
    "terminal.integrated.fontFamily": "'Cascadia Code', 'Tahoma', monospace",
    "terminal.integrated.fontSize": 14
}
```

### ตั้งค่าใน Windows Terminal:
1. เปิด Terminal
2. กด Ctrl + Shift + ,
3. เลือก Profile ที่ใช้
4. ไปที่ Appearance
5. เปลี่ยน Font face เป็น "Cascadia Code"

## 🎨 Font ที่รองรับภาษาไทยดี

1. **Cascadia Code** - ดีที่สุดสำหรับ coding
2. **Consolas** - มาพร้อม Windows
3. **Tahoma** - รองรับภาษาไทยดีมาก
4. **Sarabun** - Font ไทยสวย
5. **Prompt** - Font ไทยจาก Google
6. **Kanit** - Font ไทยสมัยใหม่

## ✅ ทดสอบ Font
หลังติดตั้งแล้ว ลองพิมพ์:
```
ญานิกา คงโสรส
มัลลิกา วัฒนะ  
วิชิราวุธ ธรรมวิเศษ
สันติ ทินตะนัย
```

ถ้าเห็นสระครบถ้วน แสดงว่า Font ใช้งานได้ดี!
