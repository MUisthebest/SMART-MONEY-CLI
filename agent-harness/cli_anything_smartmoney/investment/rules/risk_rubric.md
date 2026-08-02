# Risk Rubric — cách chấm band rủi ro (v1)

Điểm 0–100. **Điểm khai báo** đặt nền; **tín hiệu hành vi** (từ snapshot) chỉ được phép
TRỪ điểm, không bao giờ cộng — người dùng có thể tự nhận mình liều, nhưng dữ liệu chi tiêu
cho thấy ngược lại thì phải hạ xuống.

## 1. Điểm nền theo khai báo

| Yếu tố | Giá trị | Điểm |
|---|---|---|
| risk_tolerance | CONSERVATIVE | 15 |
| | MODERATE | 40 |
| | AGGRESSIVE | 65 |
| investment_horizon_months | < 6 | +0 |
| | 6–24 | +10 |
| | > 24 | +20 |
| investment_experience | NONE | +0 |
| | BASIC | +7 |
| | EXPERIENCED | +15 |

## 2. Điều chỉnh hành vi (chỉ trừ, lấy từ snapshot)

| Tín hiệu | Điều kiện | Điều chỉnh |
|---|---|---|
| Thu nhập biến động | hệ số biến thiên (stddev/mean) thu nhập 6 tháng > 0.25 | −10 |
| Tháng chi vượt thu | ≥ 2 / 6 tháng gần nhất | −10 |
| Project off-track | ≥ 1 project active chậm tiến độ so với pace deadline | −8 |
| Quỹ khẩn cấp mỏng | emergency_fund_months < 3 | −15 |
| Nợ lãi cao | has_high_interest_debt = true | −15 |

Điểm sàn 0. Không có điều chỉnh cộng.

## 3. Band

| Điểm | Band | Trần risk_level kênh được đề xuất |
|---|---|---|
| 0–34 | AN_TOAN (Conservative) | 1–2 |
| 35–64 | CAN_BANG (Balanced) | 1–3 |
| 65–100 | TANG_TRUONG (Growth) | 1–4 |

risk_level 5 (đầu cơ) **không bao giờ** được đề xuất ở v1, bất kể điểm.

## 4. Minh bạch

Khi công bố band, luôn nêu 2–3 dòng điểm cụ thể đã cộng/trừ (ví dụ: "khai báo MODERATE +40,
kỳ hạn 12 tháng +10, nhưng thu nhập 6 tháng qua biến động mạnh −10 → **45 điểm, band Cân bằng**").
Không giấu điều chỉnh trừ — đó là căn cứ để user tin đề xuất.
