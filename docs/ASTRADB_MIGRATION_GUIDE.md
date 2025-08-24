# 🚀 AstraDB Migration Guide

คู่มือการเปลี่ยนจาก Local Chroma Database ไปใช้ AstraDB Cloud Vector Database

## 📋 ขั้นตอนการเปลี่ยนแปลง

### 1. 🎯 Setup AstraDB Account

1. ไปที่ [DataStax AstraDB](https://astra.datastax.com/)
2. สร้างบัญชีใหม่หรือเข้าสู่ระบบ
3. สร้าง Database ใหม่:
   - เลือก **Vector Database**
   - เลือก region ที่ใกล้ที่สุด (เช่น Asia-Pacific)
   - ตั้งชื่อ database (เช่น `faculty-chatbot`)
   - สร้าง keyspace (เช่น `faculty_data`)

### 2. 📦 ติดตั้ง Dependencies

```bash
pip install cassio langchain-astradb
```

หรือใช้ไฟล์ `requirements.txt` ที่อัพเดทแล้ว:

```bash
pip install -r requirements.txt
```

### 3. ⚙️ Configuration

สร้างไฟล์ `.env` ในโฟลเดอร์โปรเจค:

```env
# OpenRouter API Key (for OpenAI models)
OPENROUTER_API_KEY=your_openrouter_api_key_here

# AstraDB Configuration
ASTRA_DB_APPLICATION_TOKEN=your_astra_db_application_token_here
ASTRA_DB_API_ENDPOINT=your_astra_db_api_endpoint_here
ASTRA_DB_KEYSPACE=your_keyspace_name_here
```

**วิธีหา credentials:**

1. **Application Token**: 
   - ไปที่ AstraDB Console
   - Settings → Application Tokens
   - สร้าง token ใหม่ (Database Administrator role)

2. **API Endpoint**:
   - ไปที่ Database Overview
   - คัดลอก API Endpoint URL

3. **Keyspace**:
   - ชื่อ keyspace ที่สร้างตอน setup database

### 4. 🔄 Migration Process

#### Option 1: ใช้ไฟล์ใหม่ (แนะนำ)

```bash
# 1. Ingest ข้อมูลใหม่ไปยัง AstraDB
python ingest_astradb.py

# 2. รันระบบด้วย AstraDB
python main_astradb.py

# 3. รัน Flask app ด้วย AstraDB
python app_astradb.py
```

#### Option 2: แทนที่ไฟล์เดิม

```bash
# สำรองไฟล์เดิม
cp ingest.py ingest_local_backup.py
cp main.py main_local_backup.py
cp app.py app_local_backup.py

# แทนที่ด้วยไฟล์ AstraDB version
cp ingest_astradb.py ingest.py
cp main_astradb.py main.py
cp app_astradb.py app.py
```

### 5. 🧪 Testing

```bash
# ทดสอบการ ingest
python ingest_astradb.py

# ทดสอบ QA system
python main_astradb.py

# ทดสอบ web app
python app_astradb.py
```

## 🔍 ความแตกต่างหลัก

| Feature | Local Chroma | AstraDB |
|---------|--------------|---------|
| **Storage** | Local files | Cloud database |
| **Scalability** | Limited | Highly scalable |
| **Availability** | Single machine | 99.9% uptime |
| **Backup** | Manual | Automatic |
| **Collaboration** | Limited | Multi-user |
| **Cost** | Free | Pay-per-use |

## 🛠️ Troubleshooting

### ปัญหาที่พบบ่อย:

1. **Connection Error**:
   ```
   Error: Could not connect to AstraDB
   ```
   - ตรวจสอบ credentials ใน `.env`
   - ตรวจสอบ internet connection
   - ตรวจสอบ database status ใน AstraDB console

2. **Import Error**:
   ```
   ImportError: No module named 'cassio'
   ```
   - รัน: `pip install cassio langchain-astradb`

3. **Authentication Error**:
   ```
   Error: Invalid token
   ```
   - สร้าง Application Token ใหม่
   - ตรวจสอบ token permissions (ต้องเป็น Database Administrator)

### 🔧 Debug Mode

เพิ่ม debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Performance Comparison

### Local Chroma:
- ✅ Fast local access
- ✅ No network dependency
- ❌ Limited to single machine
- ❌ No automatic backup

### AstraDB:
- ✅ Cloud scalability
- ✅ Automatic backup
- ✅ Multi-user access
- ✅ High availability
- ❌ Network dependency
- ❌ Usage costs

## 🎯 Next Steps

หลังจาก migration สำเร็จ:

1. **Monitor Usage**: ตรวจสอบการใช้งานใน AstraDB console
2. **Optimize Queries**: ปรับแต่ง similarity search parameters
3. **Set up Monitoring**: ตั้งค่า alerts สำหรับ errors
4. **Regular Backup**: แม้ AstraDB มี auto-backup แต่ควรมี export script
5. **Scale Planning**: วางแผนการขยายขนาดตามการใช้งาน

## 📞 Support

- [AstraDB Documentation](https://docs.datastax.com/en/astra-serverless/docs/)
- [LangChain AstraDB Integration](https://python.langchain.com/docs/integrations/vectorstores/astradb)
- [CassIO Documentation](https://cassio.org/)
