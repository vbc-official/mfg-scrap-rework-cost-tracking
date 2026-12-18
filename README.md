# Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi

> **Nhóm chuyên môn:** Sản xuất, Chất lượng, ISO & An toàn | **Kho độc lập:** `vbc-official/mfg-scrap-rework-cost-tracking` | **Giấy phép:** MIT

Thiết lập quy trình khoanh vùng, phân loại hàng hỏng (Scrap) và hàng sửa chữa tái chế (Rework), tính toán đầy đủ Chi phí chất lượng kém (COPQ) và kiểm soát tỷ lệ hao hụt vật tư thực tế.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Tỷ lệ phế phẩm và hàng phải sửa lại tại xưởng cao nhưng báo cáo kế toán không phản ánh hết chi phí nhân công, giờ máy mất thêm cho việc sửa hàng.
- Phát sinh tình trạng công nhân tự ý giấu hàng lỗi hoặc tự sửa chui mà không báo QC, dẫn đến lọt lỗi ra ngoài hoặc mất kiểm soát tồn kho.
- Ban giám đốc cần báo cáo Chi phí chất lượng kém (COPQ) để thấy rõ số tiền đang bị 'đốt' do lỗi sản xuất và ưu tiên nguồn lực cải tiến.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `mfg-scrap-rework-cost-tracking` để thực hiện: Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Mô hình Chi phí chất lượng (COQ - Cost of Quality / PAF Model: Prevention, Appraisal, Internal Failure, External Failure) chuẩn ASQ.
- Thông tư 200/2014/TT-BTC về hạch toán sản phẩm hỏng trong định mức, sản phẩm hỏng ngoài định mức và giá trị phế liệu thu hồi.
- Tiêu chuẩn ISO 9001:2015 điều khoản 8.7 (Kiểm soát đầu ra không phù hợp).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Dữ liệu sản lượng lỗi hằng ngày** | Số lượng hàng loại bỏ hoàn toàn (Scrap) và số lượng hàng cần sửa lại (Rework) theo từng công đoạn, mã lỗi. |
| **Định mức giá thành bán thành phẩm** | Giá trị nguyên vật liệu và chi phí chế biến lũy kế tính đến công đoạn phát sinh lỗi. |
| **Nhật ký giờ công sửa hàng (Rework Hours)** | Số giờ công nhân, giờ máy tiêu tốn thêm để tháo dỡ, phân loại, sửa chữa và kiểm tra lại hàng lỗi. |
| **Doanh thu thu hồi từ bán phế liệu** | Giá trị bán thanh lý phế liệu (nhựa, kim loại, giấy) thu hồi được. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Dữ liệu sản lượng lỗi hằng ngày": "<Số lượng hàng loại bỏ hoàn toàn (Scrap) và số lư>",
  "Định mức giá thành bán thành phẩm": "<Giá trị nguyên vật liệu và chi phí chế biến lũy >",
  "Nhật ký giờ công sửa hàng (Rework Hours)": "<Số giờ công nhân, giờ máy tiêu tốn thêm để tháo >",
  "Doanh thu thu hồi từ bán phế liệu": "<Giá trị bán thanh lý phế liệu (nhựa, kim loại, g>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Thiết lập khu vực cách ly (Red Bin/Quarantine) và thẻ nhận diện hàng lỗi
  - Bố trí thùng đỏ hoặc khu vực cách ly có khóa/vạch đỏ tại mỗi chuyền; nghiêm cấm để hàng lỗi lẫn vào hàng đạt hoặc vứt trực tiếp vào thùng rác.
  - Gắn Phiếu hàng không phù hợp (NCR Tag) ghi rõ: Mã hàng, Số lô, Số lượng, Tên lỗi, Công đoạn phát hiện.

### Bước 2: Thành lập hội đồng xử lý hàng lỗi (MRB) để quyết định Scrap hay Rework
  - Phân quyền quyết định xử lý: Trả về NCC (nếu lỗi vật tư), Sửa chữa/Tái chế (Rework - phải có quy trình sửa được phê duyệt), Hạ cấp (Downgrade) hoặc Hủy bỏ (Scrap).
  - Bắt buộc hàng sau khi Rework phải qua kiểm tra QC 100% lại từ đầu theo đúng tiêu chuẩn sản phẩm mới và ghi nhận mã lô sửa.

### Bước 3: Ghi nhận và cân đo phế phẩm thực tế cuối mỗi ca
  - Cuối mỗi ca, QC và Tổ trưởng cùng kiểm đếm số lượng (hoặc cân trọng lượng) phế phẩm từng mã lỗi, đối chiếu với lượng vật tư đã xuất vào chuyền.
  - Nhập số liệu vào bảng theo dõi Scrap/Rework theo từng chuyền và từng mã lỗi để tính tỷ lệ % lỗi.

### Bước 4: Tính toán Chi phí chất lượng kém (COPQ) định kỳ hằng tháng
  - Tính Tổng chi phí phế phẩm (Giá trị NVL + Nhân công + Sản xuất chung đến công đoạn hỏng - Giá trị phế liệu thu hồi).
  - Cộng thêm Chi phí Rework (Giờ công sửa hàng x Đơn giá công + Vật tư phụ dùng để sửa + Chi phí kiểm tra lại) và Chi phí lỗi bên ngoài (bảo hành, trả hàng, đền bù) để ra tổng COPQ.

### Bước 5: Phân tích xu hướng và hạch toán chuẩn kế toán
  - Phối hợp Kế toán hạch toán tách biệt thiệt hại sản phẩm hỏng trong định mức và ngoài định mức (không đẩy chi phí sửa hàng bất thường vào giá vốn bình thường để che giấu).
  - Báo cáo Top 3 mã lỗi tốn nhiều tiền COPQ nhất trong cuộc họp giao ban tháng để lập dự án Kaizen/CAPA.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Tỷ lệ phế phẩm (Scrap Rate %) = (Số lượng hoặc Giá trị phế phẩm / Tổng sản lượng sản xuất hoặc Tổng giá trị đầu vào) x 100%.
- Tỷ lệ đạt ngay lần đầu (FTY - First Time Yield %) = (Tổng đầu vào - Phế phẩm - Hàng phải Rework) / Tổng đầu vào x 100%.
- Chi phí thất bại nội bộ (Internal Failure Cost) = Giá trị ròng của Scrap + Tổng chi phí nhân công/vật tư/máy cho Rework + Chi phí phân loại sàng lọc (Sorting).

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chỉ tính tiền nguyên liệu bỏ đi mà quên tính chi phí nhân công và giờ máy đã bỏ ra để chế biến bán thành phẩm đến công đoạn đó (Sunk Manufacturing Cost).
- [!] Không tính FTY (đạt ngay lần đầu), chỉ tính tỷ lệ đạt sau khi đã sửa lại (Final Yield), tạo ảo giác chuyền làm việc rất tốt trong khi tốn rất nhiều công nhân ngồi sửa hàng.
- [!] Cho phép công nhân tự ý sửa hàng tại chỗ mà không ghi nhận vào sổ Rework, làm mất dấu vết nguyên nhân lỗi.

### Checklist đầu ra bắt buộc
- [ ] Quy trình Kiểm soát sản phẩm không phù hợp (NCR) và hướng dẫn phân biệt Scrap / Rework.
- [ ] Biểu mẫu Phiếu ghi nhận Scrap & Giờ công Rework hằng ngày theo từng chuyền và mã lỗi.
- [ ] Bảng tính Chi phí chất lượng kém (COPQ Report) hằng tháng quy đổi thành tiền cụ thể.
- [ ] Quy trình kiểm tra lại 100% đối với hàng Rework và biên bản hủy phế phẩm có xác nhận liên phòng ban.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/mfg-scrap-rework-cost-tracking.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\mfg-scrap-rework-cost-tracking` (Windows) hoặc `~/.gemini/config/plugins/mfg-scrap-rework-cost-tracking` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/mfg-scrap-rework-cost-tracking/` vào `.agents/skills/mfg-scrap-rework-cost-tracking` hoặc `.claude/skills/mfg-scrap-rework-cost-tracking`.

### Cấu trúc tệp trong Repository
```text
mfg-scrap-rework-cost-tracking/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/mfg-scrap-rework-cost-tracking/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
