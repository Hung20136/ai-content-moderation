# AI Content Moderation

Ứng dụng kiểm duyệt nội dung văn bản và hình ảnh theo thời gian thực sử dụng AI.

## Tính năng

- Kiểm duyệt văn bản: phân loại `SAFE / TOXIC / HATE` bằng BERT model
- Kiểm duyệt hình ảnh: phân loại `SAFE / NSFW / VIOLENCE` bằng EfficientNet-B0
- Lưu lịch sử kiểm duyệt vào database
- Giao diện real-time cập nhật mỗi 5 giây

## Yêu cầu hệ thống

- Python **3.11** (không dùng 3.12 hay 3.14)
- Git

---

## Cài đặt lần đầu

### 1. Clone repo

```bash
git clone <repo-url>
cd PJ_CK
```

### 2. Tạo virtual environment bằng Python 3.11

```bash
# Windows
py -3.11 -m venv venv

# Mac/Linux
python3.11 -m venv venv
```

### 3. Kích hoạt venv

```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

Sau khi kích hoạt, terminal sẽ hiện `(venv)` ở đầu dòng.

### 4. Cài thư viện

```bash
pip install -r requirements.txt
```

> Lưu ý: `torch` nặng khoảng 2GB, quá trình cài có thể mất 10–20 phút tùy tốc độ mạng.

### 5. Tạo file .env

```bash
# Windows
copy backend\.env.example backend\.env

# Mac/Linux
cp backend/.env.example backend/.env
```

Mở file `backend/.env` và điền thông tin nếu cần.

### 6. Download model AI

Tải 2 thư mục model từ Google Drive:

> 📦 **Link download:** `<https://drive.google.com/drive/folders/1LVLBbts7CMVIKxIcHdlqX5yPZsK-p7Jr?usp=sharing>`

Sau khi tải về, giải nén và đặt vào thư mục gốc của project:

```
PJ_CK/
├── backend/
├── image-moderation-model/   ← đặt vào đây
│   ├── config.json
│   └── model.pth
├── text-moderation-model/    ← đặt vào đây
│   ├── config.json
│   ├── model.safetensors
│   ├── tokenizer.json
│   └── tokenizer_config.json
├── templates/
└── ...
```

### 7. Migrate database

```bash
cd backend
python manage.py migrate
```

### 8. Collect static files

```bash
python manage.py collectstatic --noinput
```

### 9. Chạy server

```bash
python manage.py runserver
```

Mở trình duyệt và vào: **http://127.0.0.1:8000**

---

## Cấu trúc project

```
PJ_CK/
├── backend/                      # Django backend
│   ├── config/                   # Cấu hình Django (settings, urls)
│   ├── moderation/               # App chính
│   │   ├── ai_text.py            # Module AI kiểm duyệt văn bản (BERT)
│   │   ├── ai_image.py           # Module AI kiểm duyệt ảnh (EfficientNet)
│   │   ├── models.py             # Database model
│   │   ├── views.py              # API endpoints
│   │   ├── urls.py               # URL routing
│   │   └── serializers.py        # JSON serializer
│   ├── .env.example              # Mẫu biến môi trường
│   ├── db.sqlite3                # Database 
│   └── manage.py
├── image-moderation-model/       # Model ảnh 
├── text-moderation-model/        # Model text 
├── templates/
│   ├── HTML/index.html           # Giao diện chính
│   ├── CSS/style.css             # Stylesheet
│   └── JS/main.js                # JavaScript
├── uploads/                      # Ảnh upload tạm 
├── requirements.txt              # Danh sách thư viện
└── README.md
```

---

## API Endpoints

| Method | URL | Mô tả |
|--------|-----|-------|
| `GET` | `/` | Trang giao diện chính |
| `POST` | `/moderate/text/` | Kiểm duyệt văn bản |
| `POST` | `/moderate/image/` | Kiểm duyệt hình ảnh |
| `GET` | `/history/` | Lịch sử kiểm duyệt |
| `GET` | `/admin/` | Trang quản trị Django |

### Ví dụ gọi API kiểm duyệt text

```bash
curl -X POST http://127.0.0.1:8000/moderate/text/ \
  -F "text=Hello, how are you?"
```

Kết quả trả về:

```json
{
  "label": "SAFE",
  "is_toxic": false,
  "safe": 0.9821,
  "toxic": 0.0102,
  "hate": 0.0077,
  "toxicity": 0.0179,
  "input_text": "Hello, how are you?",
  "reason": "Nội dung an toàn"
}
```

---

## Công nghệ sử dụng

| Thành phần | Công nghệ |
|-----------|-----------|
| Backend | Django 4.2 + Django REST Framework |
| AI Text | BERT (fine-tune trên Jigsaw Toxic Comment dataset) |
| AI Image | EfficientNet-B0 (fine-tune trên NSFW + Violence dataset) |
| Database | SQLite |
| Frontend | HTML / CSS / JavaScript thuần |
| Deep Learning | PyTorch + Hugging Face Transformers + timm |

---

## Nhãn phân loại

### Văn bản
| Nhãn | Mô tả |
|------|-------|
| `SAFE` | Nội dung an toàn |
| `TOXIC` | Nội dung độc hại, tục tĩu |
| `HATE` | Nội dung thù ghét, phân biệt |

### Hình ảnh
| Nhãn | Mô tả |
|------|-------|
| `SAFE` | Ảnh an toàn |
| `NSFW` | Ảnh nội dung người lớn |
| `VIOLENCE` | Ảnh bạo lực |


