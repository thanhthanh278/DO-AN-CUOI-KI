import pandas as pd
import numpy as np
import os

# --- CẤU HÌNH ---
TY_GIA_USD_VND = 25400  # 1 USD = 25,400 VND
OUTPUT_FOLDER = 'final_data'

# Tạo thư mục chứa kết quả
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

print("=== BẮT ĐẦU QUY TRÌNH XỬ LÝ DỮ LIỆU (BLACK -> BLUE) ===")

# ==============================================================================
# HÀM HỖ TRỢ (Functions)
# ==============================================================================

def buoc_1_co_ban(df):
    """
    Giai đoạn 1 (Màu Đen): Làm sạch tiêu chuẩn
    """
    # 1. Empty row: Xóa dòng rỗng hoàn toàn
    df.dropna(how='all', inplace=True)
    
    # 2. Duplicate: Xóa dòng trùng lặp
    df.drop_duplicates(inplace=True)
    
    return df

def xu_ly_missing_va_error(df, cot_so, chien_luoc='mean'):
    """
    Giai đoạn 2 (Màu Xanh): Xử lý Missing (Khuyết) và Error (Lỗi logic)
    """
    # 1. Error: Xử lý lỗi logic (Ví dụ: Diện tích hoặc Giá bị âm -> Lấy trị tuyệt đối)
    if cot_so in df.columns:
        df[cot_so] = df[cot_so].abs()
    
    # 2. Missing: Xử lý dữ liệu khuyết
    if cot_so in df.columns:
        if df[cot_so].isnull().sum() > 0:
            if chien_luoc == 'mean':
                gia_tri_the = df[cot_so].mean()
            elif chien_luoc == 'median':
                gia_tri_the = df[cot_so].median()
            else:
                gia_tri_the = 0
            
            df[cot_so] = df[cot_so].fillna(gia_tri_the)
            print(f"   -> Đã điền dữ liệu khuyết cột '{cot_so}' bằng {chien_luoc} ({gia_tri_the:.2f})")
            
    return df

# ==============================================================================
# PHẦN 1: XỬ LÝ FILE PROPERTIES.CSV (Bảng Quan Trọng Nhất)
# ==============================================================================
print("\n--- 1. Xử lý Properties.csv ---")
df_prop = pd.read_csv('properties.csv', encoding='utf-8')

# --- [MÀU ĐEN] CƠ BẢN ---
# 1. Rename (Đổi tên tiếng Việt không dấu)
df_prop.rename(columns={
    'property_id': 'ma_bat_dong_san',
    'location_id': 'ma_dia_diem',
    'owner_id': 'ma_chu_so_huu',
    'property_type': 'loai_hinh',
    'size_m2': 'dien_tich_m2',
    'price_usd': 'gia_usd',
    'listing_date': 'ngay_niem_yet',
    'days_on_market': 'so_ngay_tren_thi_truong',
    'liquidity_label': 'nhan_thanh_khoan'
}, inplace=True)

df_prop = buoc_1_co_ban(df_prop)

# 2. Currency (Đổi tiền tệ USD -> VND)
# Lưu ý: Giữ nguyên cột gốc để đối chiếu, tạo cột mới
df_prop['gia_vnd'] = (df_prop['gia_usd'] * TY_GIA_USD_VND).astype('int64')

# 3. Time (Chuẩn hóa thời gian)
# Format gốc là mm/dd/yyyy (Mỹ), chuyển về datetime rồi format lại dd/mm/yyyy (Việt)
df_prop['ngay_niem_yet'] = pd.to_datetime(df_prop['ngay_niem_yet'], format='%m/%d/%Y')
df_prop['ngay_niem_yet_str'] = df_prop['ngay_niem_yet'].dt.strftime('%d/%m/%Y')


# --- [MÀU XANH] CHI TIẾT & NÂNG CAO ---

# 1. Error & Missing (Logic âm dương, dữ liệu thiếu)
# Giả sử diện tích có thể nhập sai số âm -> dùng hàm abs()
df_prop = xu_ly_missing_va_error(df_prop, 'dien_tich_m2', chien_luoc='median')
df_prop = xu_ly_missing_va_error(df_prop, 'gia_usd', chien_luoc='mean')

# 2. Normalize (Chuẩn hóa văn bản - Giống ví dụ "kg/lbs" nhưng áp dụng cho text)
# Ví dụ: "Apartment", "apartment ", "APARTMENT" -> quy về "Apartment"
df_prop['loai_hinh'] = df_prop['loai_hinh'].str.title().str.strip()

# 3. Expand Data (Mở rộng dữ liệu)
# Tách cột: Phân loại kích thước bất động sản để dễ phân tích
# < 50: Nho | 50-100: Vua | > 100: Lon
conditions = [
    (df_prop['dien_tich_m2'] < 50),
    (df_prop['dien_tich_m2'] >= 50) & (df_prop['dien_tich_m2'] <= 100),
    (df_prop['dien_tich_m2'] > 100)
]
choices = ['Nho', 'Vua', 'Lon']
df_prop['phan_khuc_dien_tich'] = np.select(conditions, choices, default='Khac')

# Lưu file
df_prop.to_csv(f'{OUTPUT_FOLDER}/properties_final.csv', index=False, encoding='utf-8')


# ==============================================================================
# PHẦN 2: XỬ LÝ FILE TRANSACTIONS.CSV
# ==============================================================================
print("\n--- 2. Xử lý Transactions.csv ---")
df_trans = pd.read_csv('transactions.csv', encoding='utf-8')

# [MÀU ĐEN]
df_trans.rename(columns={
    'transaction_id': 'ma_giao_dich',
    'property_id': 'ma_bat_dong_san', # Key nối bảng
    'transaction_price': 'gia_giao_dich_usd',
    'transaction_date': 'ngay_giao_dich'
}, inplace=True)
df_trans = buoc_1_co_ban(df_trans)

# Currency
df_trans['gia_giao_dich_vnd'] = (df_trans['gia_giao_dich_usd'] * TY_GIA_USD_VND).astype('int64')

# Time (File này thường format yyyy-mm-dd chuẩn ISO)
df_trans['ngay_giao_dich'] = pd.to_datetime(df_trans['ngay_giao_dich'])
df_trans['ngay_giao_dich_str'] = df_trans['ngay_giao_dich'].dt.strftime('%d/%m/%Y')

# [MÀU XANH] - Expand Data
# Tách ngày tháng năm để phân tích theo quý/năm
df_trans['nam_giao_dich'] = df_trans['ngay_giao_dich'].dt.year
df_trans['thang_giao_dich'] = df_trans['ngay_giao_dich'].dt.month
df_trans['quy_giao_dich'] = df_trans['ngay_giao_dich'].dt.quarter

df_trans.to_csv(f'{OUTPUT_FOLDER}/transactions_final.csv', index=False, encoding='utf-8')


# ==============================================================================
# PHẦN 3: XỬ LÝ FILE LOCATIONS.CSV
# ==============================================================================
print("\n--- 3. Xử lý Locations.csv ---")
df_loc = pd.read_csv('locations.csv', encoding='utf-8')

# [MÀU ĐEN]
df_loc.rename(columns={
    'location_id': 'ma_dia_diem',
    'city': 'thanh_pho',
    'district': 'quan_huyen',
    'region_score': 'diem_khu_vuc'
}, inplace=True)
df_loc = buoc_1_co_ban(df_loc)

# [MÀU XANH]
# Normalize: Chuẩn hóa tên thành phố (Viết hoa chữ cái đầu)
df_loc['thanh_pho'] = df_loc['thanh_pho'].str.title().str.strip()
df_loc['quan_huyen'] = df_loc['quan_huyen'].str.title().str.strip()

# Expand Data: Tạo cột địa chỉ đầy đủ
df_loc['dia_chi_day_du'] = df_loc['quan_huyen'] + ", " + df_loc['thanh_pho']

# Error/Missing: Nếu điểm khu vực bị thiếu -> điền bằng trung bình
df_loc = xu_ly_missing_va_error(df_loc, 'diem_khu_vuc', chien_luoc='mean')

df_loc.to_csv(f'{OUTPUT_FOLDER}/locations_final.csv', index=False, encoding='utf-8')


# ==============================================================================
# PHẦN 4: XỬ LÝ FILE OWNERS.CSV
# ==============================================================================
print("\n--- 4. Xử lý Owners.csv ---")
df_own = pd.read_csv('owners.csv', encoding='utf-8')

# [MÀU ĐEN]
df_own.rename(columns={
    'owner_id': 'ma_chu_so_huu',
    'owner_type': 'loai_chu_so_huu',
    'owner_rating': 'danh_gia_chu_so_huu'
}, inplace=True)
df_own = buoc_1_co_ban(df_own)

# [MÀU XANH]
# Normalize (Việt hóa dữ liệu categorical)
map_loai = {'Company': 'Doanh Nghiep', 'Individual': 'Ca Nhan'}
df_own['loai_chu_so_huu'] = df_own['loai_chu_so_huu'].map(map_loai).fillna(df_own['loai_chu_so_huu'])

# Error/Missing
df_own = xu_ly_missing_va_error(df_own, 'danh_gia_chu_so_huu', chien_luoc='mean')

df_own.to_csv(f'{OUTPUT_FOLDER}/owners_final.csv', index=False, encoding='utf-8')


# ==============================================================================
# PHẦN 5: XỬ LÝ FILE MARKET_INDICATORS.CSV
# ==============================================================================
print("\n--- 5. Xử lý Market Indicators.csv ---")
df_mkt = pd.read_csv('market_indicators.csv', encoding='utf-8')

# [MÀU ĐEN]
df_mkt.rename(columns={
    'market_id': 'ma_thi_truong',
    'year': 'nam',
    'interest_rate': 'lai_suat',
    'liquidity_index': 'chi_so_thanh_khoan'
}, inplace=True)
df_mkt = buoc_1_co_ban(df_mkt)

# [MÀU XANH]
# Logic Check: Lãi suất không thể âm. Nếu âm -> lấy trị tuyệt đối
df_mkt = xu_ly_missing_va_error(df_mkt, 'lai_suat')

df_mkt.to_csv(f'{OUTPUT_FOLDER}/market_indicators_final.csv', index=False, encoding='utf-8')

print(f"\n=== HOÀN TẤT! Dữ liệu sạch nằm trong thư mục '{OUTPUT_FOLDER}' ===")