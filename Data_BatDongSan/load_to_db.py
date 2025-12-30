import pandas as pd
from sqlalchemy import create_engine
import os

print("=== BẮT ĐẦU ĐẨY DỮ LIỆU TỪ FOLDER 'final_data' VÀO POSTGRESQL ===")

# --- 1. CẤU HÌNH KẾT NỐI (QUAN TRỌNG: SỬA PASSWORD) ---
DB_TYPE = 'postgresql'
DB_DRIVER = 'psycopg2'
DB_USER = 'postgres'       # Thường mặc định là postgres
DB_PASS = '123'         # <--- HÃY ĐIỀN MẬT KHẨU PGADMIN CỦA BẠN VÀO ĐÂY
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'batdongsan_db'  # Tên database bạn đã tạo

connection_str = f"{DB_TYPE}+{DB_DRIVER}://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

try:
    engine = create_engine(connection_str)
    print(f"-> Đã kết nối thành công tới database: {DB_NAME}")
except Exception as e:
    print(f"-> LỖI KẾT NỐI: {e}")
    print("   (Gợi ý: Kiểm tra lại mật khẩu DB_PASS xem đúng chưa)")
    exit()

# --- 2. DANH SÁCH FILE CẦN ĐẨY (Lấy từ folder final_data) ---
# Đây là folder kết quả của code process_full.py
folder_nguon = 'final_data'

files_to_upload = {
    'properties': f'{folder_nguon}/properties_final.csv',
    'transactions': f'{folder_nguon}/transactions_final.csv',
    'locations': f'{folder_nguon}/locations_final.csv',
    'owners': f'{folder_nguon}/owners_final.csv',
    'market_indicators': f'{folder_nguon}/market_indicators_final.csv',
    'master_data': f'{folder_nguon}/master_data_complete.csv'
}

# --- 3. THỰC HIỆN ĐẨY DỮ LIỆU ---
for table_name, file_path in files_to_upload.items():
    if os.path.exists(file_path):
        print(f"\nĐang xử lý bảng: '{table_name}'...")
        
        # Đọc file CSV
        df = pd.read_csv(file_path)
        
        # Đẩy vào SQL
        try:
            # if_exists='replace': Nếu bảng cũ có rồi thì xóa đi tạo mới
            df.to_sql(name=table_name, con=engine, if_exists='replace', index=False)
            print(f"-> Thành công! Đã nạp {len(df)} dòng.")
        except Exception as e:
            print(f"-> LỖI khi đẩy bảng {table_name}: {e}")
    else:
        print(f"-> BỎ QUA: Không tìm thấy file tại '{file_path}'")
        print("   (Gợi ý: Bạn đã chạy file process_full.py để tạo folder final_data chưa?)")

print("\n=== HOÀN TẤT! MỞ PGADMIN ĐỂ KIỂM TRA DỮ LIỆU ===")