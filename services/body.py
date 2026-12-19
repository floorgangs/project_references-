"""body.py: tính toán cho chỉ số cơ thể: BMI, tổng hợp theo năm, lần cân gần một ngày nhất."""


def bmi(weight_kg, height_cm):
    """BMI = cân nặng (kg) ÷ chiều cao (m)², làm tròn 1 chữ số. Chưa có chiều cao thì trả về None."""
    if not height_cm or not weight_kg:
        return None
    height_m = height_cm / 100
    return round(weight_kg / (height_m * height_m), 1)


def yearly_summary(rows):
    """Tổng hợp theo năm từ các bộ (ngày, cân nặng, vòng eo): số lần ghi, cân nặng trung bình / thấp nhất /
    cao nhất, vòng eo trung bình. Năm mới nhất đứng đầu."""
    years = {}
    for day, weight, waist in rows:
        bucket = years.setdefault(day.year, {"weights": [], "waists": []})
        bucket["weights"].append(weight)
        if waist is not None:
            bucket["waists"].append(waist)

    summary = []
    for year in sorted(years, reverse=True):
        weights = years[year]["weights"]
        waists = years[year]["waists"]
        summary.append({
            "year": year,
            "count": len(weights),
            "avg": round(sum(weights) / len(weights), 1),
            "min": min(weights),
            "max": max(weights),
            "avg_waist": round(sum(waists) / len(waists), 1) if waists else None,
        })
    return summary


def nearest_metric(metrics, target):
    """Tìm lần cân gần ngày `target` nhất (trước hoặc sau đều được; cách đều thì lấy lần trước).
    metrics: các bộ (ngày, cân nặng). Trả về (ngày, cân nặng, số ngày chênh lệch) hoặc None."""
    best = None
    for day, weight in metrics:
        distance = abs((day - target).days)
        if best is None or distance < best[2] or (distance == best[2] and day < best[0]):
            best = (day, weight, distance)
    return best
