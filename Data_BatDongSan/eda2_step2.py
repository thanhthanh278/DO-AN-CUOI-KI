import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans

# Cấu hình
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

print("=== BẮT ĐẦU EDA 2: PHÂN CỤM NÂNG CAO (PCA + K-MEANS) ===")

# 1. ĐỌC DỮ LIỆU
df = pd.read_csv('final_data_merged.csv')

# --- CHUẨN BỊ DỮ LIỆU ---
# Machine Learning chỉ làm việc với SỐ, không làm việc với CHỮ.
# Ta chọn các cột quan trọng để phân tích
features = ['gia_giao_dich_vnd', 'dien_tich_m2', 'diem_khu_vuc', 'lai_suat', 'so_ngay_tren_thi_truong']

# Lọc bỏ các dòng bị thiếu dữ liệu (nếu có) để tránh lỗi
df_ml = df[features].dropna()

# Lọc bớt Outlier quá lớn để biểu đồ không bị xấu (Ví dụ: Bỏ nhà > 100 tỷ)
df_ml = df_ml[df_ml['gia_giao_dich_vnd'] < 100000000000]

print(f"-> Dữ liệu sẵn sàng: {df_ml.shape[0]} dòng.")

# ==========================================================
# GIAI ĐOẠN 1: STANDARDIZATION (CHUẨN HÓA Z-SCORE)
# Mục đích: Đưa Giá (tỷ) và Diện tích (m2) về cùng đơn vị chuẩn
# ==========================================================
scaler = StandardScaler()
# Máy tính sẽ tính Z-score cho từng cột
df_scaled = scaler.fit_transform(df_ml)
print("-> [Xong] Giai đoạn 1: Đã chuẩn hóa dữ liệu (Z-score).")


# ==========================================================
# GIAI ĐOẠN 2: PCA (GIẢM CHIỀU DỮ LIỆU)
# Mục đích: Nén 5 cột dữ liệu trên thành 2 cột chính (PC1, PC2) để vẽ hình
# ==========================================================
pca = PCA(n_components=2)
df_pca = pca.fit_transform(df_scaled)

# Tạo bảng kết quả PCA
df_pca_final = pd.DataFrame(data=df_pca, columns=['PC1', 'PC2'])
print("-> [Xong] Giai đoạn 2: Đã nén dữ liệu xuống 2 chiều (PCA).")


# ==========================================================
# GIAI ĐOẠN 3: K-MEANS CLUSTERING (PHÂN NHÓM)
# Mục đích: Gom các ngôi nhà thành 3 nhóm (Cluster 0, 1, 2)
# ==========================================================
k = 3  # Giả sử ta muốn chia thị trường thành 3 phân khúc
kmeans = KMeans(n_clusters=k, random_state=42)

# Máy tính bắt đầu học và phân nhóm
clusters = kmeans.fit_predict(df_scaled)

# Gán nhãn nhóm vào bảng PCA để vẽ
df_pca_final['Cluster'] = clusters
print("-> [Xong] Giai đoạn 3: Đã phân chia thành 3 nhóm (K-means).")


# ==========================================================
# VẼ BIỂU ĐỒ KẾT QUẢ
# ==========================================================
print("\nĐang vẽ biểu đồ phân cụm...")
plt.figure(figsize=(10, 7))

# Vẽ biểu đồ chấm (Scatter)
# Trục X là PC1, Trục Y là PC2, Màu sắc là Nhóm (Cluster)
sns.scatterplot(data=df_pca_final, x='PC1', y='PC2', hue='Cluster', palette='viridis', s=50, alpha=0.7)

# Vẽ tâm của các cụm (Centroids) - điểm đại diện cho nhóm
centers = pca.transform(kmeans.cluster_centers_)
plt.scatter(centers[:, 0], centers[:, 1], c='red', s=200, marker='X', label='Tâm nhóm (Centroids)')

plt.title('Kết quả Phân cụm Bất động sản (K-means + PCA)\n(3 Nhóm nhà có đặc điểm giống nhau)')
plt.legend()
plt.savefig('eda2_kmeans_pca.png')
print("-> HOÀN TẤT! Hãy mở file ảnh 'eda2_kmeans_pca.png' để xem kết quả.")
plt.show()

#--------------------------------------------------
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# --- CHẠY LẠI CÁC BƯỚC ĐỂ CÓ DỮ LIỆU (Giống code trước) ---
# (Mình viết gọn lại để bạn dễ chạy luôn)
df = pd.read_csv('final_data_merged.csv')
features = ['gia_giao_dich_vnd', 'dien_tich_m2', 'diem_khu_vuc', 'lai_suat']
df_ml = df[features].dropna()
df_ml = df_ml[df_ml['gia_giao_dich_vnd'] < 100000000000] # Lọc nhiễu

# Chạy K-means
scaler = StandardScaler()
df_scaled = scaler.fit_transform(df_ml)
kmeans = KMeans(n_clusters=3, random_state=42)
df_ml['Nhom'] = kmeans.fit_predict(df_scaled)

# --- ĐÂY LÀ PHẦN QUAN TRỌNG NHẤT: XEM HỒ SƠ TỪNG NHÓM ---
print("=== BẢNG ĐẶC ĐIỂM CỦA 3 NHÓM (CLUSTER PROFILE) ===")

# Tính trung bình cộng của từng nhóm
profile = df_ml.groupby('Nhom')[['gia_giao_dich_vnd', 'dien_tich_m2', 'diem_khu_vuc']].mean()

# Làm đẹp bảng kết quả
profile['gia_ty_vnd'] = (profile['gia_giao_dich_vnd'] / 1e9).round(2) # Đổi ra Tỷ
profile['dien_tich_m2'] = profile['dien_tich_m2'].round(1)
profile['diem_khu_vuc'] = profile['diem_khu_vuc'].round(1)

# Chỉ in ra các cột quan trọng
print(profile[['gia_ty_vnd', 'dien_tich_m2', 'diem_khu_vuc']])

print("\n=== HƯỚNG DẪN ĐỌC KẾT QUẢ ===")
print("- Nhóm có giá thấp nhất, diện tích nhỏ nhất -> 'PHÂN KHÚC BÌNH DÂN'")
print("- Nhóm có giá vừa, diện tích vừa -> 'PHÂN KHÚC TRUNG CẤP'")
print("- Nhóm có giá cao ngất ngưởng, diện tích lớn -> 'PHÂN KHÚC CAO CẤP / BIỆT THỰ'")