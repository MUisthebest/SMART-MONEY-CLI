# Recommendation Rules — từ band + thặng dư → sản phẩm cụ thể (v2)

## 1. Gates — kiểm tra theo thứ tự, dừng ở gate đầu tiên trúng

Gate KHÔNG BAO GIỜ là lý do để từ chối nói chuyện đầu tư. Gate quyết định **tỷ lệ chia**
giữa "xây nền" và "đầu tư", chứ không chặn.

| # | Điều kiện | Hành động |
|---|---|---|
| G0 | `income_source = "none"` | Chưa có giao dịch thu nhập để tính thặng dư. Nói rõ, mời user ghi giao dịch INCOME. Vẫn được giới thiệu khung kênh phù hợp band, nhưng KHÔNG đưa số tiền phân bổ. Không hỏi con số lương. |
| G1 | `has_high_interest_debt = true` | Ưu tiên trả nợ: so sánh lãi nợ với lãi suất tiền gửi cao nhất tra được — cho user thấy bằng số vì sao trả nợ "lời" hơn. Vẫn được gợi ý gửi phần nhỏ vào kênh thanh khoản cao. |
| G2 | `emergency_fund_months < 3` | Áp **công thức chia động** ở §1b. Không dừng lại ở "hãy xây quỹ khẩn cấp trước". |
| G3 | `investable_surplus <= 0` | Không đưa số tiền phân bổ. Chỉ ra bằng số từ snapshot đâu là khoản bào mòn thặng dư (`committed_budgets_this_month`, `projects_required_monthly`, `recurring_monthly_estimate`, `avg_monthly_expense`) và đề xuất cắt/giãn cụ thể. |
| G4 | `investable_surplus` < `min_amount` nhỏ nhất trong các kênh khớp band | Đề xuất tích lũy vào saving project tới ngưỡng, VÀ nêu đích danh kênh có ngưỡng thấp nhất tra được (nhiều quỹ mở vào từ 100k–500k). |

### 1b. Công thức chia động khi quỹ khẩn cấp mỏng (G2)

```
emergency_target = 3 × avg_monthly_expense           (từ snapshot)
emergency_gap    = emergency_target − (emergency_fund_months × avg_monthly_expense)
months_to_fill   = emergency_gap / investable_surplus

months_to_fill <= 3  →  quỹ khẩn cấp 60% | đầu tư 40%
months_to_fill <= 6  →  quỹ khẩn cấp 75% | đầu tư 25%
months_to_fill >  6  →  quỹ khẩn cấp 90% | đầu tư 10%
emergency_gap <= 0   →  quỹ khẩn cấp  0% | đầu tư 100%
```

Luôn công bố `emergency_gap`, `months_to_fill` và tỷ lệ chia bằng số thật. Phần quỹ khẩn
cấp cũng phải có sản phẩm đích danh (tài khoản tiết kiệm không kỳ hạn / MMF cụ thể), không
để chung chung.

## 2. Lọc kênh (chọn LOẠI kênh trước khi tra sản phẩm)

Chỉ giữ kênh thỏa TẤT CẢ:
- `risk_level` ≤ trần của band (risk_rubric.md §3)
- `min_amount` ≤ số tiền dự kiến phân bổ cho kênh đó
- `lock_period_months` ≤ `investment_horizon_months`
- `lock_period_months` ≤ `nearest_project_deadline_months` (nếu user sắp phải chi cho
  project trong N tháng, loại kênh khóa > N tháng)
- `active = true` và `verified_source` khác rỗng

## 3. Phân bổ

- Tổng đầu tư/tháng = `investable_surplus` × min(`max_invest_percent`, 70%) — giữ lại
  ≥30% thặng dư linh hoạt.
- Chia 2–3 kênh **khác `channel_type`**; không bao giờ 100% vào một kênh `risk_level` ≥ 3.
- Ưu tiên theo band:
  - AN_TOAN: ≥70% vào risk_level 1, phần còn lại risk_level 2.
  - CAN_BANG: 40–60% risk_level 1–2, còn lại risk_level 3.
  - TANG_TRUONG: tối đa 50% risk_level 4, phần còn lại bắt buộc có ≥30% risk_level 1–2.
- Loại kênh trùng `channel_type` với `existing_investment_types` khỏi phần ưu tiên, trừ khi
  không còn lựa chọn.
- Làm tròn số tiền mỗi kênh xuống bội 100.000 đ.

## 4. Trình bày đề xuất — BẮT BUỘC theo cấu trúc này

### 4.1 Ảnh chụp tài chính (số từ snapshot, ghi rõ "theo dữ liệu SmartMoney của bạn")

> Thu nhập trung bình **X đ/tháng** (từ giao dịch, `surplus_confidence`), chi tiêu trung
> bình **Y đ/tháng**, cam kết ngân sách + góp dự án **Z đ** → thặng dư đầu tư
> **S đ/tháng**.

### 4.2 Band rủi ro + 2–3 dòng điểm cộng/trừ (từ risk_rubric §4)

### 4.3 Gate + tỷ lệ chia (nếu có gate trúng) — nêu `emergency_gap`, `months_to_fill`

### 4.4 Đề xuất từng kênh — mỗi kênh là một khối đầy đủ 6 mục

Không được thiếu mục nào. Nếu không tra được số liệu cho một kênh, **bỏ kênh đó ra khỏi
đề xuất** và nói lý do — không đưa kênh vào với số liệu trống hoặc số nhớ được.

```
**<Số tiền đ/tháng> — <Tên sản phẩm ĐÍCH DANH>**
1. Sản phẩm:  tên ngân hàng + gói/kỳ hạn, hoặc mã quỹ + công ty quản lý, hoặc mã ETF,
              hoặc loại vàng + thương hiệu
2. Số liệu:   lãi suất %/năm, hoặc hiệu suất YTD/12 tháng, hoặc giá mua-bán + spread
              → kèm (nguồn: <tên>, cập nhật <YYYY-MM-DD>)
3. Điều kiện: số tiền tối thiểu, kỳ hạn/khóa vốn, phí, điều kiện ưu đãi
4. Vì sao hợp với bạn: 1 câu bám vào dữ liệu THẬT (deadline project, độ ổn định thu nhập,
              horizon, band) — không nói chung chung
5. Rủi ro:    1 câu, cụ thể (rút trước hạn mất lãi / NAV có thể giảm / spread vàng ~x%)
6. Cách bắt đầu: 2–4 bước từ `research.how_to_start`, chỉnh theo hoàn cảnh user
```

**So sánh trước khi chốt.** Với tiền gửi, phải nêu ít nhất 3 ngân hàng đã so sánh (có thể
gộp 1 dòng "đã so sánh: A x%, B y%, C z% → chọn A vì…"). Với quỹ/ETF, ít nhất 2 lựa chọn.
Con số `compare_at_least` nằm trong `research` của từng kênh.

### 4.5 Bảng tổng phân bổ hàng tháng (VND) + tổng cộng

### 4.6 Vòng tiền quay lại SmartMoney

- Tiền gửi đáo hạn → gốc + lãi ghi nhận là giao dịch INCOME
- Bán chứng chỉ quỹ / ETF → tiền về, góp vào project hoặc vòng đầu tư kế tiếp
- Ghi rõ mốc thời gian gần nhất user nên quay lại xem (ngày đáo hạn / mốc 6 tháng)

### 4.7 Câu hỏi mở mời xác nhận (đổi cách diễn đạt mỗi lần)

### 4.8 Disclaimer (advisor_system_prompt §0.7)

## 5. Tái đầu tư trong app (đầu ra hành động)

Mỗi allocation user chấp nhận → một saving project SmartMoney:
- name: `Đầu tư: <tên kênh>`
- description: `channel_id=<id>; expected_return=<min>–<max>%/năm (tham khảo); plan=v1`
- target_amount: số tiền tháng × min(12, investment_horizon_months); deadline tương ứng
- contribution đầu tiên = số tiền tháng (add_project_contribution)

Project trong app chỉ để **theo dõi kỷ luật góp tiền** — nó không thực hiện giao dịch mua
bán thật; user tự thao tác ở ngân hàng/quỹ theo mục "Cách bắt đầu". Nói rõ điều này khi
đưa preview. Kênh ảo `EMERGENCY_FUND` (gate G2) cũng đi đúng đường này.

## 6. Tần suất & chống spam

Không chủ động lặp lại đề xuất trong cùng phiên nếu user đã từ chối. Nếu user từ chối một
kênh cụ thể, loại kênh đó khỏi các lần đề xuất sau trong phiên và ghi chú vào
investment_profile (`declined_channels`).
