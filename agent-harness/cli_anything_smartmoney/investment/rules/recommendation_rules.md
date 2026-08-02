# Recommendation Rules — từ band + thặng dư → phân bổ (v1)

## 1. Gates — kiểm tra theo thứ tự, dừng ở gate đầu tiên trúng

| # | Điều kiện | Hành động thay thế (KHÔNG đề xuất kênh đầu tư) |
|---|---|---|
| G1 | has_high_interest_debt = true | Đề xuất dồn thặng dư trả nợ trước; giải thích lãi nợ > lợi nhuận kỳ vọng mọi kênh trong catalog |
| G2 | emergency_fund_months < 3 | Đề xuất tạo saving project "Quỹ khẩn cấp" mục tiêu = 3 × chi tiêu trung bình tháng (số từ snapshot); đây chính là hành động create_reinvestment_plan với kênh ảo `EMERGENCY_FUND` |
| G3 | investable_surplus ≤ 0 | Không đề xuất gì; chuyển hướng sang rà soát ngân sách/chi tiêu (dùng các tool budget/analytics sẵn có) |
| G4 | investable_surplus < min_amount nhỏ nhất trong catalog khớp band | Đề xuất tích lũy vào saving project đến khi đủ ngưỡng |

## 2. Lọc kênh (khi qua hết gates)

Chỉ giữ kênh thỏa TẤT CẢ:
- `risk_level` ≤ trần của band (risk_rubric.md §3)
- `min_amount` ≤ số tiền dự kiến phân bổ cho kênh đó
- `lock_period_months` ≤ investment_horizon_months
- `lock_period_months` không vượt quá số tháng đến deadline gần nhất của project active
  đang cần tiền (nếu user sắp phải chi cho project trong N tháng, loại kênh khóa > N tháng)
- `active` = true và `verified_source` khác rỗng

## 3. Phân bổ

- Tổng đầu tư/tháng = investable_surplus × min(max_invest_percent, 70%) — mặc định giữ lại
  ≥30% thặng dư linh hoạt.
- Chia 2–3 kênh **khác `channel_type`** (đa dạng hóa); không bao giờ 100% vào một kênh
  risk_level ≥ 3.
- Ưu tiên theo band:
  - AN_TOAN: ≥70% vào risk_level 1, phần còn lại risk_level 2.
  - CAN_BANG: 40–60% risk_level 1–2, còn lại risk_level 3.
  - TANG_TRUONG: tối đa 50% risk_level 4, phần còn lại bắt buộc có ≥30% risk_level 1–2.
- Loại kênh trùng `channel_type` với `existing_investment_types` khỏi phần ưu tiên (đã có
  rồi thì gợi ý loại khác trước), trừ khi không còn lựa chọn.
- Làm tròn số tiền mỗi kênh xuống bội 100.000 đ.

## 4. Tái đầu tư trong app (đầu ra hành động)

Mỗi allocation user chấp nhận → một saving project SmartMoney:
- name: `Đầu tư: <tên kênh>`
- description: `channel_id=<id>; expected_return=<min>–<max>%/năm (tham khảo); plan=v1`
- target_amount: số tiền tháng × min(12, investment_horizon_months); deadline tương ứng
- contribution đầu tiên = số tiền tháng (add_project_contribution)

Các tháng sau, nhắc user góp tiếp qua chính cơ chế theo dõi project — KHÔNG tạo cơ chế mới.
Kênh ảo `EMERGENCY_FUND` (gate G2) cũng đi đúng đường này.

## 5. Tần suất & chống spam

Không chủ động lặp lại đề xuất trong cùng phiên nếu user đã từ chối. Nếu user từ chối một
kênh cụ thể, loại kênh đó khỏi các lần đề xuất sau trong phiên và ghi chú vào
investment_profile (`declined_channels`).
