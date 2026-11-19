#!/usr/bin/env bash
# Khôi phục MongoDB từ bản sao lưu của scripts/backup.sh (docs/spec.md §11.2).
#
# CẢNH BÁO: các collection trong bản sao lưu sẽ GHI ĐÈ (xóa rồi nạp lại) dữ liệu hiện có. Không hoàn tác được.
#
# Dùng:   scripts/restore.sh backups/edtms-<db>-<thời gian>.archive.gz
#         scripts/restore.sh --yes backups/<file>     # bỏ qua bước xác nhận (dùng trong script tự động)
# Mặc định phải gõ lại đúng tên database để xác nhận. Nên dừng backend/worker/beat trước khi restore.
set -euo pipefail

cd "$(dirname "$0")/.."

assume_yes=false
file=""
for arg in "$@"; do
  case "$arg" in
    --yes) assume_yes=true ;;
    -*) echo "Cờ không hợp lệ: $arg" >&2; exit 1 ;;
    *) file="$arg" ;;
  esac
done

if [[ -z "$file" ]]; then
  echo "Thiếu đường dẫn file. Ví dụ: scripts/restore.sh backups/edtms-...archive.gz" >&2
  echo "Các bản hiện có:" >&2
  ls -1 backups/edtms-*.archive.gz 2>/dev/null | sort -r >&2 || echo "  (chưa có)" >&2
  exit 1
fi
if [[ ! -s "$file" ]]; then
  echo "File không tồn tại hoặc rỗng: $file" >&2
  exit 1
fi

if [[ -z "${MONGODB_DB:-}" && -f .env ]]; then
  MONGODB_DB="$(grep -E '^MONGODB_DB=' .env | tail -n 1 | cut -d= -f2- | tr -d '\r"' || true)"
fi
MONGODB_DB="${MONGODB_DB:-employee_task_management}"

echo "==================== CẢNH BÁO ===================="
echo "Sẽ GHI ĐÈ dữ liệu của database '$MONGODB_DB' bằng nội dung file:"
echo "  $file"
echo "Dữ liệu thay đổi sau thời điểm sao lưu sẽ MẤT."
echo "=================================================="

if [[ "$assume_yes" != true ]]; then
  read -r -p "Gõ đúng tên database ('$MONGODB_DB') để tiếp tục: " answer
  if [[ "$answer" != "$MONGODB_DB" ]]; then
    echo "Không khớp, đã hủy."
    exit 1
  fi
fi

# --drop: xóa collection hiện có trước khi nạp, để kết quả đúng bằng bản sao lưu.
# --nsInclude: chỉ nạp namespace của DB này, không đụng database khác trên cùng MongoDB.
docker compose exec -T mongo mongorestore --archive --gzip --drop --nsInclude="${MONGODB_DB}.*" < "$file"
echo "Khôi phục xong. Khởi động lại backend/worker/beat nếu đã dừng: docker compose up -d"
