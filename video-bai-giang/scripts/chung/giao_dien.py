"""Các kiểu giao diện. Chọn bằng "giao_dien" trong cau-hinh.json, hoặc biến môi trường GIAO_DIEN để thử nhanh."""
import os
from cauhinh import CH
MAC_DINH = CH["giao_dien"]
KIEU = {
    # tên: khung ngoài (trên, dưới), tờ giấy (bài gốc, bổ sung), chấm lưới, chữ tiêu đề, chữ phụ, nhấn, dải phụ đề, tối hay sáng
    "giay_navy": dict(khung=("#0C3557", "#1A6298"), giay="#FBFCFE", kem="#FFFAEE", cham="#D9E5EF", tieu="#FFFFFF", phu="#D3E6F4", vang="#FFE08A", dai=(6, 30, 50), pd="#FFFFFF", goc="#A8E3FF", bosung="#FFB84D", toi=False),
    "trang": dict(khung=("#FFFFFF", "#F1F4F8"), giay="#FFFFFF", kem="#FFF7E2", cham="#E8EDF3", tieu="#101828", phu="#475467", vang="#B54708", dai=(16, 24, 40), pd="#FFFFFF", goc="#1D4ED8", bosung="#F79009", toi=False),
    "kem": dict(khung=("#4A3A2A", "#7A5C3E"), giay="#FFFBF2", kem="#F4F8F0", cham="#EFE4CF", tieu="#FFF8EA", phu="#F0DFC4", vang="#FFD58A", dai=(48, 36, 25), pd="#FFFFFF", goc="#FFE3B0", bosung="#A6D189", toi=False),
    "than_chi": dict(khung=("#23272F", "#3D4451"), giay="#FFFFFF", kem="#FFF9EC", cham="#E6E8EC", tieu="#FFFFFF", phu="#CDD3DD", vang="#FFCF5C", dai=(22, 24, 29), pd="#FFFFFF", goc="#9BE7D8", bosung="#FFB454", toi=False),
    "la_nhat": dict(khung=("#0F4A43", "#1F7A6C"), giay="#FBFEFC", kem="#FFFBEF", cham="#D8EAE2", tieu="#FFFFFF", phu="#CDE9E1", vang="#FFE08A", dai=(8, 42, 38), pd="#FFFFFF", goc="#B6F0E0", bosung="#FFC266", toi=False),
    "den": dict(khung=("#0B0C0F", "#0B0C0F"), giay="#14161B", kem="#1B1710", cham="#23262E", tieu="#FFFFFF", phu="#B4BAC6", vang="#FFD866", dai=(8, 9, 11), pd="#FFFFFF", goc="#7CC7FF", bosung="#FFB454", toi=True),
}
TEN = os.environ.get("GIAO_DIEN") or MAC_DINH
GD = KIEU[TEN]
