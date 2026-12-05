#!/usr/bin/env bash
# PROPOSAL ONLY. Not executed by the agent. Requires explicit user approval.
set -euo pipefail
if [[ "${1:-}" != "--authorized" ]]; then
  printf '%s\n' 'Proposta não autorizada para execução. Ler download-proposal.md.' >&2
  exit 2
fi
for ott_tool in curl tar ar awk shasum file python3; do
  command -v "$ott_tool" >/dev/null || { printf 'Ferramenta ausente: %s; não instalar.\n' "$ott_tool" >&2; exit 2; }
done
test -d CORE/volume || { printf '%s\n' 'Executar da raiz do repositório,com CORE/volume existente.' >&2; exit 2; }
python3 - <<'PY_SPACE'
import shutil
if shutil.disk_usage('CORE/volume').free < 2 * 1024**3:
    raise SystemExit('Menos de2GiB livres;parar sem modificar infraestrutura.')
PY_SPACE
mkdir -p CORE/volume/ott
ott_linux_root=$(mktemp -d "$PWD/CORE/volume/ott/imp025-linux-XXXXXXXX")
mkdir "$ott_linux_root/downloads" "$ott_linux_root/runtime"
mkdir "$ott_linux_root/runtime/jdk" "$ott_linux_root/runtime/libxtst6"
printf 'Pasta nova preservada: %s\n' "$ott_linux_root"
ott_jdk_name='OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz'
ott_lib_name='libxtst6_1.2.3-1ubuntu0.22.04.1_amd64.deb'
ott_jdk_url='https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz'
ott_lib_url='https://security.ubuntu.com/ubuntu/pool/main/libx/libxtst/libxtst6_1.2.3-1ubuntu0.22.04.1_amd64.deb'
# No insecure TLS,system package manager,persistent config or image operations.
curl --fail --location --proto '=https' --tlsv1.2 --max-time 600 --max-filesize 207869899 \
  "$ott_jdk_url" --output "$ott_linux_root/downloads/$ott_jdk_name"
curl --fail --location --proto '=https' --tlsv1.2 --max-time 120 --max-filesize 13436 \
  "$ott_lib_url" --output "$ott_linux_root/downloads/$ott_lib_name"
printf '%s  %s\n' \
  'bb8a93f9ae6e7a693b2b721e85dbeff26ae1a77447985a8d7afcdd9c7cf6222e' "$ott_jdk_name" \
  '1cda20d06d364fbe534755cfbe60e387fcecac537e7ab5b8c7a9e83bffd911f8' "$ott_lib_name" \
  > "$ott_linux_root/downloads/expected.SHA256SUMS"
(cd "$ott_linux_root/downloads" && LC_ALL=C shasum -a 256 -c expected.SHA256SUMS)
python3 - "$ott_linux_root/downloads/$ott_jdk_name" "$ott_linux_root/downloads/$ott_lib_name" <<'PY_SIZES'
import sys
from pathlib import Path
for p,n in zip(sys.argv[1:],[207869899,13436]):
    if Path(p).stat().st_size != n:
        raise SystemExit('Tamanho divergente:'+p)
PY_SIZES
# Only after both exact archive hashes match;no Java/native execution on macOS.
tar -tzf "$ott_linux_root/downloads/$ott_jdk_name" > "$ott_linux_root/jdk-members.txt"
tar -xzf "$ott_linux_root/downloads/$ott_jdk_name" \
  --strip-components=1 --no-same-owner -C "$ott_linux_root/runtime/jdk"
ar -t "$ott_linux_root/downloads/$ott_lib_name" > "$ott_linux_root/deb-members.txt"
ott_data_member=$(awk '/^data\.tar(\.(gz|xz|zst))?$/ {print}' "$ott_linux_root/deb-members.txt")
case "$ott_data_member" in
  data.tar|data.tar.gz|data.tar.xz|data.tar.zst) ;;
  *) printf '%s\n' 'Membro data.tar ausente/ambíguo;não extrair.' >&2;exit 2 ;;
esac
ar -p "$ott_linux_root/downloads/$ott_lib_name" "$ott_data_member" \
  > "$ott_linux_root/downloads/$ott_data_member"
# If local tar lacks this compression codec,stop;never install a decompressor.
tar -tf "$ott_linux_root/downloads/$ott_data_member" > "$ott_linux_root/libxtst-members.txt"
tar -xf "$ott_linux_root/downloads/$ott_data_member" --no-same-owner \
  -C "$ott_linux_root/runtime/libxtst6"
test -f "$ott_linux_root/runtime/jdk/bin/java"
test -f "$ott_linux_root/runtime/jdk/lib/libawt_xawt.so"
test -f "$ott_linux_root/runtime/libxtst6/usr/lib/x86_64-linux-gnu/libXtst.so.6"
for ott_binary in \
  "$ott_linux_root/runtime/jdk/bin/java" \
  "$ott_linux_root/runtime/jdk/lib/libawt_xawt.so" \
  "$ott_linux_root/runtime/libxtst6/usr/lib/x86_64-linux-gnu/libXtst.so.6"; do
  case "$(file -Lb "$ott_binary")" in
    *ELF*64-bit*x86-64*) ;;
    *) printf 'Binário incompatível: %s\n' "$ott_binary" >&2;exit 2 ;;
  esac
  file -L "$ott_binary"
done
find "$ott_linux_root/runtime" -type f -exec shasum -a 256 '{}' \; \
  > "$ott_linux_root/extracted-files.SHA256SUMS"
python3 - "$ott_linux_root" "$ott_jdk_url" "$ott_lib_url" <<'PY_RECEIPT'
import sys,json,hashlib,datetime
from pathlib import Path
root=Path(sys.argv[1])
paths=[root/'runtime/jdk/bin/java',root/'runtime/jdk/lib/libawt_xawt.so',
       root/'runtime/libxtst6/usr/lib/x86_64-linux-gnu/libXtst.so.6']
d={'prepared_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
   'sources':sys.argv[2:], 'scope':'Files extracted only;no installation or binary execution',
   'historical_binary_identity':'not established',
   'binary_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
   'CORE_session_started':False,'image_rebuilt':False}
(root/'preparation-receipt.json').write_text(json.dumps(d,indent=2)+'\n')
PY_RECEIPT
printf '%s\n' 'Ficheiros preparados;não foi executado JavaLinux,ldd,CORE ou instalação.'
printf '%s\n' 'Compatibilidade/dlls/display aguardam LinuxCORE reposto e autorização própria.'
