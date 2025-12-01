## Bài tập lớn môn học Xử lý ngôn ngữ tự nhiên HK251 (Phần 2)

**Họ và tên sinh viên:** Lê Trường Thống

**Mã số sinh viên:** 2213338

**Giảng viên hướng dẫn:** ThS. Võ Thanh Hùng

## Requirements
- openpyxl>=3.0.5
- xlrd>=1.2.0
- Click>=7.1.2
- deprecation>=2.1.0
- pandas>=1.1.4
- numpy>=1.19.4
- scipy>=1.5.4
- matplotlib>=3.3.2
- nltk>=3.9
- git+https://github.com/thanhhungqb/pyutils

Cài đặt tất cả các module được yêu cầu trong `requirements.txt` bằng cách:
```sh
pip install -r requirements.txt
```

## Ngữ cảnh bài toán:
Chúng ta xét ngữ cảnh đặt món ăn online. Khách hàng sẽ tương tác với hệ thống để thực hiện các hành động như: đặt món mới, hỏi thông tin món ăn, thêm hoặc hủy món, thay đổi số lượng, hoặc yêu cầu giao hàng theo thời gian cụ thể. Ví dụ:
- "Tôi muốn đặt 2 phần phở bò giao lúc 12 giờ."
- "Có món bún chả không"
- "Thêm 1 trà sữa ít đường vào đơn nhé."
- "Tôi muốn hủy món gà rán trong đơn hàng."

Bài tập lớn này xây dựng văn phạm, parser, và mở rộng thành hệ thống hỏi đáp hoặc chatbot dựa trên miền ngữ nghĩa hẹp này.

## Phần 2: Biểu diễn ngữ nghĩa và trả lời (Lựa chọn 1: Hệ thống hỏi đáp đơn giản)

Dựa trên văn phạm và parser từ Phần I, xây dựng hệ thống Q&A với cơ sở dữ liệu menu giả lập (tên món, giá, tùy chọn, thời gian giao hàng). Hệ thống cần trả lời được các truy vấn như:
- “Có những món nào trong menu?”
- “Phở bò giá bao nhiêu?”
- “Có món gà rán không?”
- “Tôi đã đặt những món gì?”
- “Thêm 1 ly trà sữa vào đơn.”

### Cập nhật file tập rule, văn phạm mới so với phần 1:

Input: `data/grammar.fcfg`

Output: `output/grammar.txt`

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 grammar.py
```

Kết quả trả về trong file `output/grammar.txt` sẽ là tất cả các luật sinh của văn phạm.

### 1. Xây dựng bộ phân tích cú pháp của văn phạm phụ thuộc

Input: `data/sentences.txt`

Output: `output/parse-result.txt`

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 sentences_parsing.py
```

Kết quả trả về trong file `output/parse-result.txt` sẽ là kết quả phân tích cú pháp cho từng câu, còn trên Terminal ứng với mỗi câu sẽ có hiển thị **Parsed** thể hiện
cho việc có cây cú pháp thoả mãn, **Invalid** nếu không có cây cú pháp thoả mãn, hoặc **Error** nếu tự vựng không nằm trong văn phạm.

### 2. Phân tích cú pháp và xuất ra các quan hệ ngữ nghĩa của các câu truy vấn

Input: Danh sách các câu trong list **QUERIES** (người dùng có thể thay đổi)

Output: `output/qhnn.txt`

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 sematic_extractor.py
```

Kết quả trả về trong file `output/qhnn.txt` sẽ là cây cú pháp và các quan hệ đặc trưng ngữ nghĩa cho từng câu.

### 3. Tạo các quan hệ văn phạm với cơ sở dữ liệu

Input: Danh sách các câu trong list **QUERIES** (người dùng có thể thay đổi)

Output: `output/qhvp.txt`

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 grammatical_relation.py
```

Kết quả trả về trong file `output/qhvp.txt` sẽ là kết quả bao gồm quan hệ văn phạm với cơ sở dữ liệu.

### 4. Tạo dạng luận lý và ngữ nghĩa thủ tục

Input: Danh sách các câu trong list **QUERIES** (người dùng có thể thay đổi)

Output: `output/ll.txt`

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 generate_logical.py
```

Kết quả trả về trong file `output/ll.txt` sẽ là kết quả bao gồm quan hệ ngữ nghĩa, dạng luận lý và ngữ nghĩa thủ tục.

### 5. Truy xuất cơ sở dữ liệu để tìm thông tin và trả lời truy vấn

Input: Danh sách các câu cần hỏi trong list **QUERIES** (người dùng có thể thay đổi)

Output: `output/answer.txt` 

Để thực thi file đơn lẻ, thực hiện `cd` đến thư mục gốc, sau đó thực hiện câu lệnh trên Terminal:
```sh
python3 qa_system.py
```

Kết quả trả về trong file `output/answer.txt` sẽ là kết quả bao gồm các câu trả lời cho các câu hỏi theo thứ tự.

## Sử dụng Docker

Bước 1: `cd` tới thư mục gốc

Bước 2: Build image:
```sh
docker build -t nlp-grammar .
```

Bước 3: Chạy container:
```sh
docker run --rm -it -v $(pwd)/output:/app/output nlp-grammar
```