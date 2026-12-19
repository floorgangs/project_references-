"""constants.py: các hằng số dùng chung (nhóm bài tập, đơn vị, màu biểu đồ)."""

# Nhóm bài tập, theo thứ tự cố định: thứ tự này quyết định màu trong biểu đồ.
CATEGORIES = ["push", "pull", "legs", "core", "skill", "cardio", "mobility"]

# Đơn vị của một bài tập: số lần (reps) hoặc số giây (seconds).
UNITS = ["reps", "seconds"]

# Màu của từng nhóm bài (bảng màu phân loại đã kiểm tra cho người mù màu, dùng đúng thứ tự trên).
CATEGORY_COLORS = {
    "push": "#257de0",      # xanh dương
    "pull": "#f47230",      # cam
    "legs": "#00b894",      # xanh ngọc
    "core": "#f2a600",      # vàng
    "skill": "#ee7fac",     # hồng
    "cardio": "#008a17",    # xanh lá
    "mobility": "#6a4ce2",  # tím
}
