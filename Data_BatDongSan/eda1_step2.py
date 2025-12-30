import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Cấu hình hiển thị số cho dễ nhìn (không hiện số khoa học 1.5e+09)
pd.set_option('display.float_format', lambda x: '%.2f' % x)
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("=== BẮT ĐẦU EDA 1: KHÁM PHÁ TOÀN DIỆN (THEO HƯỚNG DẪN CỦA THẦY) ===")

# ---------------------------------------------------------
# PHẦN 1: TẢI DỮ LIỆU (Đã gộp từ bước trước)
# ---------------------------------------------------------
try:
    df = pd.read_csv('final_data_merged.csv')
    print(f"-> Đã tải dữ liệu thành công! Kích thước: {df.shape}")
except:
    print("LỖI: Không tìm thấy file 'final_data_merged.csv'.")
    exit()

# ---------------------------------------------------------
# PHẦN 2: 7 KỸ THUẬT CƠ BẢN (7 TECHNIQUES)
# ---------------------------------------------------------
print("\n--- [A] KIỂM TRA CẤU TRÚC (Shape, Head, Info) ---")
print(f"1. Số dòng (Rows): {df.shape[0]}")
print(f"2. Số cột (Columns): {df.shape[1]}")
print("3. Kiểu dữ liệu (Info):")
df.info()

print("\n--- [B] KIỂM TRA CHẤT LƯỢNG (Missing, Duplicate) ---")
missing = df.isnull().sum().sum()
duplicates = df.duplicated().sum()
print(f"4. Tổng số ô bị thiếu (Missing Values): {missing}")
print(f"5. Số dòng bị trùng lặp (Duplicates): {duplicates}")

# ---------------------------------------------------------
# PHẦN 3: PHÂN TÍCH CHUYÊN SÂU (Mean, Median, Mode, Std...)
# Chọn cột quan trọng nhất là 'gia_giao_dich_vnd' để phân tích mẫu
# ---------------------------------------------------------
col_target = 'gia_giao_dich_vnd'

if col_target in df.columns:
    print(f"\n--- [C] PHÂN TÍCH SÂU CỘT '{col_target}' (GIÁ GIAO DỊCH) ---")
    
    # Tính toán các chỉ số thống kê
    mean_val = df[col_target].mean()
    median_val = df[col_target].median()
    mode_val = df[col_target].mode()[0]
    std_val = df[col_target].std()
    min_val = df[col_target].min()
    max_val = df[col_target].max()
    
    # In ra kết quả (Chia cho 1 tỷ để dễ đọc)
    print(f"+ Mean (Trung bình): {mean_val/1e9:.2f} Tỷ VND")
    print(f"+ Median (Trung vị - Quan trọng): {median_val/1e9:.2f} Tỷ VND")
    print(f"+ Mode (Giá xuất hiện nhiều nhất): {mode_val/1e9:.2f} Tỷ VND")
    print(f"+ Std (Độ lệch chuẩn - Mức độ biến động): {std_val/1e9:.2f} Tỷ VND")
    print(f"+ Min - Max (Khoảng giá): {min_val/1e9:.2f} Tỷ - {max_val/1e9:.2f} Tỷ VND")
    
    # Nhận xét nhanh bằng code
    if mean_val > median_val:
        print("=> NHẬN XÉT: Mean > Median -> Phân phối lệch phải (Có nhà giá cực cao kéo trung bình lên).")
    else:
        print("=> NHẬN XÉT: Phân phối khá đều hoặc lệch trái.")

    # ---------------------------------------------------------
    # PHẦN 4: TRỰC QUAN HÓA (DISTRIBUTION & COUNT)
    # ---------------------------------------------------------
    print("\n--- [D] VẼ BIỂU ĐỒ MINH HỌA ---")
    
    # 1. DISTRIBUTION (Phân phối giá) - Histogram
    plt.figure(figsize=(10, 6))
    # Lọc bớt Outlier > 50 tỷ để biểu đồ dễ nhìn hơn
    data_plot = df[df[col_target] < 50000000000] 
    sns.histplot(data_plot[col_target]/1e9, bins=30, kde=True, color='blue')
    
    # Vẽ đường trung bình và trung vị lên biểu đồ
    plt.axvline(mean_val/1e9, color='red', linestyle='--', label=f'Mean: {mean_val/1e9:.2f} Tỷ')
    plt.axvline(median_val/1e9, color='green', linestyle='-', label=f'Median: {median_val/1e9:.2f} Tỷ')
    
    plt.title('DISTRIBUTION: Phân phối Giá Giao dịch (Có đường Mean & Median)')
    plt.xlabel('Giá (Tỷ VND)')
    plt.legend()
    plt.savefig('eda1_distribution_price.png')
    print("-> Đã lưu biểu đồ phân phối: 'eda1_distribution_price.png'")

    # 2. COUNT (Đếm số lượng) - Bar Chart cho Loại hình
    plt.figure(figsize=(10, 6))
    sns.countplot(data=df, x='loai_hinh', palette='viridis', order=df['loai_hinh'].value_counts().index)
    plt.title('COUNT: Số lượng giao dịch theo từng Loại hình')
    plt.xlabel('Loại hình BĐS')
    plt.ylabel('Số lượng (Count)')
    plt.savefig('eda1_count_type.png')
    print("-> Đã lưu biểu đồ đếm số lượng: 'eda1_count_type.png'")

    # 3. VALUE & OUTLIER (Kiểm tra giá trị bất thường) - Boxplot
    plt.figure(figsize=(10, 5))
    sns.boxplot(x=df[col_target]/1e9, color='orange')
    plt.title('VALUE CHECK: Biểu đồ hộp để tìm Outlier (Giá trị ngoại lai)')
    plt.xlabel('Giá (Tỷ VND)')
    plt.savefig('eda1_value_outlier.png')
    print("-> Đã lưu biểu đồ Outlier: 'eda1_value_outlier.png'")

else:
    print(f"Lỗi: Không tìm thấy cột '{col_target}' để phân tích.")

print("\n=== HOÀN TẤT EDA 1! HÃY KIỂM TRA CÁC FILE ẢNH VỪA TẠO ===")
plt.show()