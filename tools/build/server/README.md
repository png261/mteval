# MTEval Server Factory & Large-Scale Systems Setup

Hệ thống hướng dẫn thiết lập và vận hành nhà máy dữ liệu (Data Factory) trên máy chủ (Server/Cluster) cho các hệ thống kiểm thử biến hình quy mô lớn (**Tier 1: Large-Scale**: SQLite, DuckDB, Z3, CVC4, TVM).

---

## 1. Yêu cầu cấu hình Server khuyến nghị

* **Hệ điều hành**: Ubuntu 22.04 / 24.04 LTS (x86_64 hoặc aarch64)
* **CPU**: $\ge 8$ Cores (khuyến nghị 16–32 vCPUs để chạy song song đột biến Mull & sinh ca kiểm thử)
* **RAM**: $\ge 16$ GB (cho SQLite/DuckDB) / $\ge 32$ GB (cho Z3/TVM)
* **Ổ cứng (Storage)**: $\ge 50$ GB SSD NVMe khả dụng cho execution traces và coverage matrices.
* **Phần mềm cốt lõi**:
  * Python 3.10+
  * Docker CE ($\ge 24.0$) với quyền user chạy không cần `sudo` (`sudo usermod -aG docker $USER`)
  * Clang/LLVM ($\ge 14.0$)
  * Git, tar, gzip, rsync

---

## 2. Kiểm tra môi trường Server (Pre-flight Diagnostic)

Trước khi chạy, hãy thực hiện kiểm tra tính sẵn sàng của server:

```bash
cd /path/to/mteval/tools/build/server
python3 check_env.py
```

Kết quả sẽ báo cáo dung lượng RAM, dung lượng ổ đĩa, trạng thái Docker Daemon và các gói phụ thuộc Python.

---

## 3. Kiến trúc Đóng gói Độc lập (Atomic Subject-Centric Packaging)

Mỗi hệ thống phần mềm (Subject) được xử lý và đóng gói thành 1 package độc lập:

```text
mteval_dataset/subjects/sqlite/
├── config.json            # Siêu dữ liệu: LOC, MRs, tier=large, domain=dbms
├── elements.npz           # Ma trận độ phủ nén (65,123 lines, 43,065 branches)
├── elements_meta.json     # Ánh xạ index và thông tin kích thước vector
├── mutants.json           # Danh sách 2,000 Mull mutants (vị trí, kills, crashes)
├── pairs.jsonl            # 4,000 cặp ca kiểm thử biến hình (NoREC, TLP, HAVING,...)
├── real_defects.json      # 41 lỗi thực tế từ lịch sử SQLite
├── clean.json             # Hash thực thi baseline của các ca kiểm thử
└── MANIFEST.sha256        # Chữ ký toàn vẹn SHA-256 cho từng file
```

---

## 4. Các bước chạy Pipeline cho SQLite trên Server

### Bước 1: Chuẩn bị dữ liệu thô (Raw Kit)
Đảm bảo thư mục dữ liệu SQLite (chứa `sqlite3.c`, `pairs.json`, `elements.npz`, `mutants/`, `realbugs.json`) có sẵn trên server (ví dụ tại `/data/mteval_raw/sqlite` hoặc qua Docker volume).

### Bước 2: Chạy Ingestion & Đóng gói tự động
Sử dụng script runner tự động:

```bash
cd /path/to/mteval/tools/build/server

# Cú pháp: ./run_server_pipeline.sh <subject_name> <path_to_raw_data>
./run_server_pipeline.sh sqlite "/data/mteval_raw/sqlite"
```

Pipeline sẽ tự động:
1. Xác thực cấu trúc dữ liệu thô.
2. Chuẩn hóa thành định dạng MTEval tiêu chuẩn trong `mteval_dataset/subjects/sqlite/`.
3. Sinh chữ ký kiểm tra tính toàn vẹn `MANIFEST.sha256`.
4. Nén thành gói atomic: `dist/packages/sqlite.tar.gz`.
5. Tự động cập nhật SHA-256, MD5 và kích thước vào `mteval/data/catalog.json`.

### Bước 3: Đồng bộ lên Zenodo (Tùy chọn)
Nếu muốn tải trực tiếp gói `sqlite.tar.gz` lên Zenodo Deposit:

```bash
export ZENODO_TOKEN="<your_zenodo_token>"
export UPLOAD_ZENODO=true
./run_server_pipeline.sh sqlite "/data/mteval_raw/sqlite"
```

---

## 5. Tiếp tục mở rộng cho các hệ thống tiếp theo (DuckDB, Z3, CVC4, TVM)

Mô hình nhà máy (Factory) đã được thiết kế sẵn sàng để mở rộng theo từng Subject:
1. **DuckDB**: Đã có sẵn 4,000 pairs và 1,251 mutants trong dữ liệu kit (`08_ingest_duckdb.py`).
2. **Z3 / CVC4**: Chạy `gen_pool_smt.sh` với Semantic Fusion để sinh các cặp SMT test cases.
3. **TVM**: Chạy `gen_pool_tvm.sh` với đồ thị tối ưu hóa.

Sau khi nén, các nhà nghiên cứu trên toàn thế giới có thể tải riêng SQLite về máy cá nhân bằng đúng 1 câu lệnh CLI:

```bash
mteval dataset download sqlite
```
hoặc theo domain:
```bash
mteval dataset download --domain dbms
```
