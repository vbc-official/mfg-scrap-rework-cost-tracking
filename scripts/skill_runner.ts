import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
