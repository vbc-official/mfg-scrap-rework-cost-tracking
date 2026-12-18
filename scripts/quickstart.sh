#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="293"
SKILL_SLUG="mfg-scrap-rework-cost-tracking"
REPO_URL="https://github.com/vbc-official/mfg-scrap-rework-cost-tracking.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Dữ liệu sản lượng lỗi hằng ngày" "Số lượng hàng loại bỏ hoàn toàn (Scrap) và số lượng hàng cần sửa lại (Rework) theo từng công đoạn, mã lỗi."
  printf '  - %s: %s\n' "Định mức giá thành bán thành phẩm" "Giá trị nguyên vật liệu và chi phí chế biến lũy kế tính đến công đoạn phát sinh lỗi."
  printf '  - %s: %s\n' "Nhật ký giờ công sửa hàng (Rework Hours)" "Số giờ công nhân, giờ máy tiêu tốn thêm để tháo dỡ, phân loại, sửa chữa và kiểm tra lại hàng lỗi."
  printf '  - %s: %s\n' "Doanh thu thu hồi từ bán phế liệu" "Giá trị bán thanh lý phế liệu (nhựa, kim loại, giấy) thu hồi được."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Quy trình Kiểm soát sản phẩm không phù hợp (NCR) và hướng dẫn phân biệt Scrap / Rework."
  printf '%s\n' "2. [ ] Biểu mẫu Phiếu ghi nhận Scrap & Giờ công Rework hằng ngày theo từng chuyền và mã lỗi."
  printf '%s\n' "3. [ ] Bảng tính Chi phí chất lượng kém (COPQ Report) hằng tháng quy đổi thành tiền cụ thể."
  printf '%s\n' "4. [ ] Quy trình kiểm tra lại 100% đối với hàng Rework và biên bản hủy phế phẩm có xác nhận liên phòng ban."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
