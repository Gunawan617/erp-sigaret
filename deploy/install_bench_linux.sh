#!/usr/bin/env bash
set -euo pipefail

# Installer Sigaret ERP ke Frappe Bench (ERPNext v15) di Ubuntu/Debian Linux
# Cara pakai:
#   chmod +x deploy/install_bench_linux.sh
#   ./deploy/install_bench_linux.sh /path/ke/frappe-bench sigaret.local

BENCH_DIR="${1:-$HOME/frappe-bench}"
SITE_NAME="${2:-sigaret.local}"
APP_SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ ! -d "$BENCH_DIR" ]; then
  echo "[ERROR] Direktori bench tidak ditemukan: $BENCH_DIR"
  echo "Silakan init bench ERPNext v15 terlebih dahulu."
  exit 1
fi

echo "==> Menyalin / menautkan app sigaret_erp ke $BENCH_DIR/apps/sigaret_erp"
if [ ! -e "$BENCH_DIR/apps/sigaret_erp" ]; then
  ln -s "$APP_SRC_DIR" "$BENCH_DIR/apps/sigaret_erp"
fi

cd "$BENCH_DIR"

echo "==> Memasang package Python sigaret_erp ke virtualenv bench"
./env/bin/pip install -e "$BENCH_DIR/apps/sigaret_erp"

if ! grep -q "^sigaret_erp$" sites/apps.txt 2>/dev/null; then
  echo "sigaret_erp" >> sites/apps.txt
fi

echo "==> Install app ke site: $SITE_NAME"
bench --site "$SITE_NAME" install-app sigaret_erp

echo "==> Migrate & Clear Cache"
bench --site "$SITE_NAME" migrate
bench --site "$SITE_NAME" clear-cache

echo "==> Selesai! Restart bench / supervisor untuk menerapkan perubahan."
