"""dashboard.py: trang chủ. (Giai đoạn 1: tạm chuyển sang danh sách bản ghi tập.)"""
from flask import Blueprint, redirect, url_for

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    """Trang chủ: tạm thời chuyển hướng sang danh sách bản ghi tập."""
    return redirect(url_for("workouts.index"))
