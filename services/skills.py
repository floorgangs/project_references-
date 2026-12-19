"""skills.py: tóm tắt tiến độ một thang kỹ năng (bậc hiện tại, bậc tiếp theo, đã đạt bao nhiêu bậc)."""


def ladder_summary(steps, achieved):
    """steps: các bậc đã sắp theo position; achieved: {step_id: ngày đạt}.
    Bậc hiện tại = bậc CAO NHẤT đã đạt (không bắt buộc đạt đủ các bậc thấp hơn).
    Bậc tiếp theo = bậc ngay trên bậc hiện tại (chưa đạt bậc nào thì là bậc đầu tiên)."""
    current = None
    for step in steps:
        if step["id"] in achieved:
            current = step
    if current is None:
        next_step = steps[0] if steps else None
    else:
        higher = [s for s in steps if s["position"] > current["position"]]
        next_step = higher[0] if higher else None
    return {
        "current": current,
        "next": next_step,
        "achieved": sum(1 for s in steps if s["id"] in achieved),
        "total": len(steps),
    }
