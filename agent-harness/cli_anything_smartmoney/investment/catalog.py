# investment/catalog.py
#
# Channel catalog — FRAMEWORK for channel types. Claude MUST web-search to fill
# in current rates, specific products, and yields before recommending.
# search_queries: suggested queries Claude should run per channel type.
# example_products: examples to guide Claude's search (not hardcoded rates).

CHANNELS = [
    {
        "id": "BANK_DEPOSIT",
        "name": {"vi": "Gửi tiết kiệm ngân hàng có kỳ hạn", "en": "Bank term deposit"},
        "risk_level": 0, "min_horizon": "SHORT", "min_experience": "NONE",
        "liquidity": "HIGH",
        "why": {"vi": "Vốn được bảo toàn, kỳ hạn linh hoạt; bến đỗ mặc định của surplus.",
                "en": "Capital preserved, flexible terms; default parking for surplus."},
        "risks": {"vi": "Lãi suất thực có thể thấp hơn lạm phát; rút trước hạn mất lãi.",
                  "en": "Real yield may trail inflation; early withdrawal forfeits interest."},
        "cycle_back": {"vi": "Đáo hạn → gốc + lãi tự động quay về quỹ tiết kiệm SmartMoney.",
                       "en": "At maturity, principal + interest return to SmartMoney savings."},
        "search_queries": [
            "lãi suất tiết kiệm Techcombank 2026",
            "lãi suất gửi tiết kiệm VPBank MB ACB 6 tháng 12 tháng 2026",
            "so sánh lãi suất tiết kiệm ngân hàng Việt Nam mới nhất",
        ],
        "example_products": [
            "Techcombank gói F@st Save 6 tháng",
            "VPBank Super tiết kiệm 12 tháng",
            "MB gửi online kỳ hạn 6-12 tháng",
            "ACB tiết kiệm trực tuyến",
        ],
    },
    {
        "id": "GOV_BOND_FUND",
        "name": {"vi": "Quỹ trái phiếu mở", "en": "Open-ended bond fund"},
        "risk_level": 0, "min_horizon": "MEDIUM", "min_experience": "NONE",
        "liquidity": "MEDIUM",
        "why": {"vi": "Rủi ro tín dụng thấp, lợi suất nhỉnh hơn tiết kiệm ở kỳ hạn dài.",
                "en": "Low credit risk; usually yields above deposits at longer terms."},
        "risks": {"vi": "NAV quỹ trái phiếu vẫn dao động; trái phiếu DN riêng lẻ KHÔNG thuộc nhóm này.",
                  "en": "Bond-fund NAV still fluctuates; standalone corporate bonds NOT in this group."},
        "cycle_back": {"vi": "Bán chứng chỉ quỹ khi đạt mục tiêu → tiền về → nạp lại dự án SmartMoney.",
                       "en": "Redeem units at target → cash back → refill a SmartMoney project."},
        "search_queries": [
            "TCBF hiệu suất NAV 2026",
            "quỹ trái phiếu Việt Nam lợi suất 2026",
            "SSIBF VCBF-FI so sánh quỹ trái phiếu mở",
        ],
        "example_products": [
            "TCBF (Techcom Bond Fund)",
            "SSIBF (SSI Bond Fund)",
            "VCBF-FI (Vietcombank Fund)",
        ],
    },
    {
        "id": "BALANCED_FUND",
        "name": {"vi": "Quỹ mở cân bằng (cổ phiếu + trái phiếu)", "en": "Balanced open-ended fund"},
        "risk_level": 1, "min_horizon": "MEDIUM", "min_experience": "NONE",
        "liquidity": "MEDIUM",
        "why": {"vi": "Đa dạng hoá sẵn, phù hợp người bận rộn muốn vượt lãi tiết kiệm.",
                "en": "Built-in diversification; aims above deposit rates at moderate risk."},
        "risks": {"vi": "Có thể lỗ trong năm xấu; phí quản lý ăn vào lợi suất.",
                  "en": "Can lose in bad years; management fees eat into returns."},
        "cycle_back": {"vi": "DCA hàng tháng từ surplus; chốt từng phần khi dự án cần tiền.",
                       "en": "Monthly DCA from surplus; partial redemptions when project needs cash."},
        "search_queries": [
            "quỹ cân bằng Việt Nam hiệu suất 2026",
            "VCBF-TBF MBVF balanced fund performance",
        ],
        "example_products": [
            "VCBF-TBF (Vietcombank Balanced Fund)",
            "MBVF (MB Capital Balanced Fund)",
        ],
    },
    {
        "id": "ETF_INDEX",
        "name": {"vi": "ETF chỉ số niêm yết (VN30/VNDiamond)", "en": "Listed index ETFs"},
        "risk_level": 2, "min_horizon": "LONG", "min_experience": "BASIC",
        "liquidity": "HIGH",
        "why": {"vi": "Chi phí thấp, bám tăng trưởng dài hạn của thị trường VN.",
                "en": "Low cost, tracks long-run VN market growth."},
        "risks": {"vi": "Biến động mạnh; cần kỷ luật DCA và không dùng tiền có deadline gần.",
                  "en": "High volatility; needs DCA discipline, no near-deadline money."},
        "cycle_back": {"vi": "Lợi nhuận hiện thực hoá quay về tiết kiệm hoặc tái đầu tư (lãi kép).",
                       "en": "Realized gains flow back to savings or compound."},
        "search_queries": [
            "E1VFVN30 giá NAV hiệu suất 2026",
            "FUEVFVND ETF VNDiamond performance",
            "ETF Việt Nam so sánh 2026",
        ],
        "example_products": [
            "E1VFVN30 (VNFIN LEAD ETF)",
            "FUEVFVND (VNDiamond ETF)",
            "FUESSV50 (VN50 ETF)",
        ],
    },
    {
        "id": "EQUITY_FUND",
        "name": {"vi": "Quỹ mở cổ phiếu chủ động", "en": "Actively managed equity fund"},
        "risk_level": 2, "min_horizon": "LONG", "min_experience": "NONE",
        "liquidity": "MEDIUM",
        "why": {"vi": "Tiếp cận cổ phiếu VN không cần tự phân tích; phù hợp mục tiêu > 3 năm.",
                "en": "Equity exposure without stock-picking; suits >3-year goals."},
        "risks": {"vi": "Rủi ro thị trường cao + phí cao hơn ETF; hiệu suất tùy chất lượng quỹ.",
                  "en": "High market risk, fees above ETFs; performance varies by fund."},
        "cycle_back": {"vi": "Review mỗi quý; chốt lời theo mốc dự án SmartMoney.",
                       "en": "Quarterly review; take profit at SmartMoney project milestones."},
        "search_queries": [
            "VESAF quỹ cổ phiếu hiệu suất 2026",
            "DCDS quỹ Dragon Capital performance",
            "quỹ mở cổ phiếu Việt Nam top 2026",
        ],
        "example_products": [
            "VESAF (VinaCapital Equity Special Access)",
            "DCDS (Dragon Capital Equity Fund)",
            "SSIAM VNFIN LEAD",
        ],
    },
    {
        "id": "GOLD_SMALL",
        "name": {"vi": "Vàng miếng/nhẫn SJC (tỉ trọng nhỏ)", "en": "Physical gold (small allocation)"},
        "risk_level": 1, "min_horizon": "MEDIUM", "min_experience": "NONE",
        "liquidity": "HIGH",
        "why": {"vi": "Phòng thủ trước lạm phát/biến động; chỉ nên ≤ 10-15% danh mục.",
                "en": "Inflation/volatility hedge; keep to <=10-15% of the mix."},
        "risks": {"vi": "Chênh lệch mua-bán lớn, giá có thể lệch giá thế giới.",
                  "en": "Wide bid-ask spread; domestic price can decouple from global."},
        "cycle_back": {"vi": "Bán khi cần tất toán mục tiêu lớn → tiền quay về quỹ dự án.",
                       "en": "Sell when settling a big goal → cash returns to the project fund."},
        "search_queries": [
            "giá vàng SJC hôm nay",
            "giá vàng nhẫn 9999 so sánh",
            "xu hướng giá vàng Việt Nam 2026",
        ],
        "example_products": [
            "Vàng miếng SJC 1 chỉ",
            "Vàng nhẫn SJC 9999",
            "Vàng PNJ 9999",
        ],
    },
]

BLOCKLIST_NOTE = {
    "vi": "Không gợi ý: sàn forex quốc tế không phép, tiền mã hoá uỷ thác/đa cấp, "
          "trái phiếu doanh nghiệp riêng lẻ chào bán qua kênh không chính thống.",
    "en": "Never suggested: unlicensed offshore forex, custodial/MLM crypto schemes, "
          "privately-placed corporate bonds sold through informal channels.",
}

DISCLAIMER = {
    "vi": "Đây là gợi ý tham khảo dựa trên dữ liệu SmartMoney và thông tin thị trường "
          "tại thời điểm tra cứu, không phải tư vấn đầu tư được cấp phép.",
    "en": "This is reference information based on SmartMoney data and market info "
          "at time of lookup, not licensed investment advice.",
}