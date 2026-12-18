#!/usr/bin/env python3
"""Python runner and input validator for mfg-scrap-rework-cost-tracking."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "293",
  "slug": "mfg-scrap-rework-cost-tracking",
  "title": "Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi",
  "description": "Thiết lập quy trình khoanh vùng, phân loại hàng hỏng (Scrap) và hàng sửa chữa tái chế (Rework), tính toán đầy đủ Chi phí chất lượng kém (COPQ) và kiểm soát tỷ lệ hao hụt vật tư thực tế.",
  "category": "Sản xuất, Chất lượng, ISO & An toàn",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Dữ liệu sản lượng lỗi hằng ngày",
      "detail": "Số lượng hàng loại bỏ hoàn toàn (Scrap) và số lượng hàng cần sửa lại (Rework) theo từng công đoạn, mã lỗi."
    },
    {
      "field": "Định mức giá thành bán thành phẩm",
      "detail": "Giá trị nguyên vật liệu và chi phí chế biến lũy kế tính đến công đoạn phát sinh lỗi."
    },
    {
      "field": "Nhật ký giờ công sửa hàng (Rework Hours)",
      "detail": "Số giờ công nhân, giờ máy tiêu tốn thêm để tháo dỡ, phân loại, sửa chữa và kiểm tra lại hàng lỗi."
    },
    {
      "field": "Doanh thu thu hồi từ bán phế liệu",
      "detail": "Giá trị bán thanh lý phế liệu (nhựa, kim loại, giấy) thu hồi được."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Thiết lập khu vực cách ly (Red Bin/Quarantine) và thẻ nhận diện hàng lỗi",
      "actions": [
        "Bố trí thùng đỏ hoặc khu vực cách ly có khóa/vạch đỏ tại mỗi chuyền; nghiêm cấm để hàng lỗi lẫn vào hàng đạt hoặc vứt trực tiếp vào thùng rác.",
        "Gắn Phiếu hàng không phù hợp (NCR Tag) ghi rõ: Mã hàng, Số lô, Số lượng, Tên lỗi, Công đoạn phát hiện."
      ]
    },
    {
      "stepTitle": "Thành lập hội đồng xử lý hàng lỗi (MRB) để quyết định Scrap hay Rework",
      "actions": [
        "Phân quyền quyết định xử lý: Trả về NCC (nếu lỗi vật tư), Sửa chữa/Tái chế (Rework - phải có quy trình sửa được phê duyệt), Hạ cấp (Downgrade) hoặc Hủy bỏ (Scrap).",
        "Bắt buộc hàng sau khi Rework phải qua kiểm tra QC 100% lại từ đầu theo đúng tiêu chuẩn sản phẩm mới và ghi nhận mã lô sửa."
      ]
    },
    {
      "stepTitle": "Ghi nhận và cân đo phế phẩm thực tế cuối mỗi ca",
      "actions": [
        "Cuối mỗi ca, QC và Tổ trưởng cùng kiểm đếm số lượng (hoặc cân trọng lượng) phế phẩm từng mã lỗi, đối chiếu với lượng vật tư đã xuất vào chuyền.",
        "Nhập số liệu vào bảng theo dõi Scrap/Rework theo từng chuyền và từng mã lỗi để tính tỷ lệ % lỗi."
      ]
    },
    {
      "stepTitle": "Tính toán Chi phí chất lượng kém (COPQ) định kỳ hằng tháng",
      "actions": [
        "Tính Tổng chi phí phế phẩm (Giá trị NVL + Nhân công + Sản xuất chung đến công đoạn hỏng - Giá trị phế liệu thu hồi).",
        "Cộng thêm Chi phí Rework (Giờ công sửa hàng x Đơn giá công + Vật tư phụ dùng để sửa + Chi phí kiểm tra lại) và Chi phí lỗi bên ngoài (bảo hành, trả hàng, đền bù) để ra tổng COPQ."
      ]
    },
    {
      "stepTitle": "Phân tích xu hướng và hạch toán chuẩn kế toán",
      "actions": [
        "Phối hợp Kế toán hạch toán tách biệt thiệt hại sản phẩm hỏng trong định mức và ngoài định mức (không đẩy chi phí sửa hàng bất thường vào giá vốn bình thường để che giấu).",
        "Báo cáo Top 3 mã lỗi tốn nhiều tiền COPQ nhất trong cuộc họp giao ban tháng để lập dự án Kaizen/CAPA."
      ]
    }
  ],
  "rules": [
    "Tỷ lệ phế phẩm (Scrap Rate %) = (Số lượng hoặc Giá trị phế phẩm / Tổng sản lượng sản xuất hoặc Tổng giá trị đầu vào) x 100%.",
    "Tỷ lệ đạt ngay lần đầu (FTY - First Time Yield %) = (Tổng đầu vào - Phế phẩm - Hàng phải Rework) / Tổng đầu vào x 100%.",
    "Chi phí thất bại nội bộ (Internal Failure Cost) = Giá trị ròng của Scrap + Tổng chi phí nhân công/vật tư/máy cho Rework + Chi phí phân loại sàng lọc (Sorting)."
  ],
  "pitfalls": [
    "Chỉ tính tiền nguyên liệu bỏ đi mà quên tính chi phí nhân công và giờ máy đã bỏ ra để chế biến bán thành phẩm đến công đoạn đó (Sunk Manufacturing Cost).",
    "Không tính FTY (đạt ngay lần đầu), chỉ tính tỷ lệ đạt sau khi đã sửa lại (Final Yield), tạo ảo giác chuyền làm việc rất tốt trong khi tốn rất nhiều công nhân ngồi sửa hàng.",
    "Cho phép công nhân tự ý sửa hàng tại chỗ mà không ghi nhận vào sổ Rework, làm mất dấu vết nguyên nhân lỗi."
  ],
  "checklist": [
    "Quy trình Kiểm soát sản phẩm không phù hợp (NCR) và hướng dẫn phân biệt Scrap / Rework.",
    "Biểu mẫu Phiếu ghi nhận Scrap & Giờ công Rework hằng ngày theo từng chuyền và mã lỗi.",
    "Bảng tính Chi phí chất lượng kém (COPQ Report) hằng tháng quy đổi thành tiền cụ thể.",
    "Quy trình kiểm tra lại 100% đối với hàng Rework và biên bản hủy phế phẩm có xác nhận liên phòng ban."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
