```markdown
# AI-SERVICE

Dự án dịch vụ AI chấm điểm / phân tích hồ sơ IT (`it_scoring_v1`).

File này dùng để NHẮC LẠI cho chính mình:  
sau khi cài lại Windows / đổi máy / clone repo mới → làm gì để chạy được AI.

---

## 0. Cài phần mềm cần thiết (chỉ làm 1 lần cho mỗi máy)

Trên Windows:

1. Cài **Python 3.11.x**  
   - Tải: https://www.python.org/downloads/windows/  
   - Khi cài NHỚ tick: **“Add Python to PATH”**.

2. Cài **Git**  
   - Tải: https://git-scm.com/download/win  

3. (Tuỳ chọn) Cài **Visual Studio Code**  
   - Tải: https://code.visualstudio.com/

---

## 1. Lần đầu trên máy mới – clone repo

Mở **PowerShell**:


cd D:\                     # hoặc thư mục muốn lưu project
git clone https://github.com/Hades-KA/AI-SERVICE.git
cd AI-SERVICE
```

---

## 2. Tạo môi trường ảo `venv-ai` và cài thư viện

Tất cả lệnh dưới chạy trong thư mục `D:\AI-SERVICE`.


# Tạo môi trường ảo tên là venv-ai
python -m venv venv-ai

# Kích hoạt môi trường ảo (PowerShell)
.\venv-ai\Scripts\Activate.ps1
# Nếu thành công sẽ thấy prompt dạng:
# (venv-ai) PS D:\AI-SERVICE>

# Cập nhật pip (không bắt buộc nhưng nên làm)
pip install --upgrade pip

# Cài toàn bộ thư viện cần dùng cho dự án
pip install -r requirements.txt
```

---

## 3. Tạo file `.env` từ mẫu `.env.example`

Trong repo đã có file mẫu **.env.example** với nội dung ví dụ:

```env
AI_API_KEY=dev-key
MODEL_VERSION=it_scoring_v1
PORT=8001
```

Sau khi clone & cài thư viện xong:


cd D:\AI-SERVICE

# Tạo file .env từ file mẫu
copy .env.example .env     # hoặc: Copy-Item .env.example .env
```

Nếu muốn đổi key / port → sửa trực tiếp trong file `.env`.

---

## 4. CÁCH CHẠY AI (BACKEND FLASK) – CÁI ĐANG DÙNG HIỆN TẠI

Mỗi lần muốn chạy AI:


cd D:\AI-SERVICE

# 1) Kích hoạt môi trường ảo venv-ai
.\venv-ai\Scripts\Activate.ps1

# 2) Chạy file main.py
python main.py
```

Log chạy đúng sẽ giống như:

```text
 * Serving Flask app 'main'
 * Debug mode: on
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:8001
 * Running on http://192.168.x.x:8001
Press CTRL+C to quit
 * Restarting with watchdog (windowsapi)
 * Debugger is active!
```

- Gọi API từ máy mình: `http://127.0.0.1:8001`
- Máy khác trong LAN: `http://192.168.x.x:8001`
- Dừng server: bấm **Ctrl + C** trong cửa sổ PowerShell đang chạy.

---

## 5. Lần SAU (máy đã cài xong hết rồi) – chỉ cần làm bấy nhiêu

Mỗi lần bật máy lên, muốn chạy lại AI:


cd D:\AI-SERVICE
.\venv-ai\Scripts\Activate.ps1
python main.py
```

Không cần tạo lại `venv-ai`, không cần cài lại `requirements.txt` (trừ khi xoá cả thư mục venv).

---

## 6. Nếu sau này thêm thư viện mới

Ví dụ đang chạy project, muốn cài thêm:


.\venv-ai\Scripts\Activate.ps1
pip install <ten_thu_vien_moi>
# ví dụ: pip install openpyxl
```

Nếu MUỐN lưu lại vào `requirements.txt` (để sau này cài máy khác giống y chang):


pip freeze > requirements.txt
```

**Chú ý:** lệnh trên GHI ĐÈ file `requirements.txt` hiện tại.

---

## 7. Ghi chú Git (cho chính mình)

### 7.1. Lấy code mới nhất về (khi đổi máy / có code mới trên GitHub)

```powershell
cd D:\AI-SERVICE
git pull origin main
```

### 7.2. Đẩy code mình sửa lên GitHub

```powershell
cd D:\AI-SERVICE
.\venv-ai\Scripts\Activate.ps1   # không bắt buộc cho git, nhưng quen tay

git status                       # xem file nào đổi
git add .
git commit -m "Mo ta thay doi ngan gon, vd: sua scoring"
git push -u origin main
```

---

## 8. Những thư mục KHÔNG ĐỤNG TỚI khi làm việc với Git

Đã cấu hình trong `.gitignore` để **KHÔNG push lên**:

- `venv-ai/`
- `GiaoDien/venv/`
- `__pycache__/`
- `.env`  (chỉ dùng `.env.example` làm mẫu)

Chỉ cần nhớ: **mỗi lần chạy AI**:


cd D:\AI-SERVICE
.\venv-ai\Scripts\Activate.ps1
python main.py
```

Làm đúng 3 dòng trên là khởi động được AI như hiện tại.
```
