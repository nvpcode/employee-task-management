#!/usr/bin/env bash
# Sao lưu MongoDB của EDTMS ra file nén trong backups/ (docs/spec.md §11.2).
#
# Dùng:   scripts/backup.sh            # chạy từ bất kỳ thư mục nào
#         BACKUP_KEEP=30 scripts/backup.sh
# Biến:   BACKUP_KEEP  số bản gần nhất được giữ (mặc định 14)
#         MONGODB_DB   tên database (mặc định lấy từ .env, không có thì employee_task_management)
#         COMPOSE_FILE dùng khi chạy production, ví dụ docker-compose.yml:docker-compose.prod.yml
# Cần Docker Compose đang chạy service `mongo`. Chưa kiểm chứng trên máy thật: hãy thử restore thật trước khi tin vào bản sao lưu.
set -euo pipefail

cd "$(dirname "$0")/.."

BACKUP_KEEP="${BACKUP_KEEP:-14}"
BACKUP_DIR="backups"

# Chỉ lấy đúng một biến từ .env (không đọc/in bí mật khác).
if [[ -z "${MONGODB_DB:-}" && -f .env ]]; then
  MONGODB_DB="$(grep -E '^MONGODB_DB=' .env | tail -n 1 | cut -d= -f2- | tr -d '\r"' || true)"
fi
MONGODB_DB="${MONGODB_DB:-employee_task_management}"

if ! [[ "$BACKUP_KEEP" =~ ^[0-9]+$ ]] || (( BACKUP_KEEP < 1 )); then
  echo "BACKUP_KEEP phải là số nguyên >= 1 (đang là '$BACKUP_KEEP')." >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"
stamp="$(date +%Y%m%d-%H%M%S)"
final="$BACKUP_DIR/edtms-${MONGODB_DB}-${stamp}.archive.gz"
partial="$final.partial"
# Nếu lỗi giữa chừng thì xóa file dở, tránh nhầm là bản sao lưu hợp lệ.
trap 'rm -f "$partial"' EXIT

echo "Đang sao lưu database '$MONGODB_DB' ..."
docker compose exec -T mongo mongodump --db="$MONGODB_DB" --archive --gzip > "$partial"

if [[ ! -s "$partial" ]]; then
  echo "LỖI: file sao lưu rỗng, bỏ qua." >&2
  exit 1
fi

mv "$partial" "$final"
echo "Đã tạo: $final ($(du -h "$final" | cut -f1))"

# Giữ BACKUP_KEEP bản mới nhất (tên chứa thời gian nên sắp xếp theo tên là theo thời gian).
mapfile -t old < <(ls -1 "$BACKUP_DIR"/edtms-*.archive.gz | sort -r | tail -n +"$((BACKUP_KEEP + 1))")
for f in "${old[@]}"; do
  rm -f -- "$f"
  echo "Đã xóa bản cũ: $f"
done
