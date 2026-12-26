#!/usr/bin/env bash
# imzala Mali Müşavir & Vergi hattını DeepSeek Harness'a (~/.dsh) ekler: MCP girdisi, beceriler, çalışma kuralları.
# Yeniden çalıştırmak güvenlidir. imzala hukuk eklentisinin girdisine, becerilerine ve kurallarına dokunmaz.
# Kullanım: bash deepseek-harness/kur.sh [profil]
set -euo pipefail

PROFIL="${1:-desktop}"
BURASI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPO="$(cd "$BURASI/.." && pwd)"
DSH="${DSH_HOME:-$HOME/.dsh}"
DAMGA="$(date +%Y%m%d-%H%M%S)"

YAMA="$DSH/profiles/$PROFIL/cordis.patch.yml"
if [[ ! -f "$YAMA" ]]; then
  echo "Bulunamadı: $YAMA. DeepSeek Harness'ı bir kez açıp kapatın, sonra yeniden deneyin." >&2
  exit 1
fi
command -v python3 >/dev/null || { echo "python3 gerekli." >&2; exit 1; }

# 1) MCP yaması
cp "$YAMA" "$YAMA.yedek-$DAMGA"
python3 - "$YAMA" "$BURASI/cordis.patch.yml" <<'PY'
import re, sys
yama, parca = sys.argv[1], sys.argv[2]
metin = open(yama, encoding='utf-8').read()
ek = open(parca, encoding='utf-8').read().strip() + '\n'
kalip = r'(?m)^(?:#[^\n]*imzala-musavir[^\n]*\n)*- (?:insert:\n[ \t]+- )?id: mcp-imzala-musavir[ \t]*\n(?:[ \t]+[^\n]*(?:\n|$))*'
govde = re.sub(kalip, '', metin).rstrip('\n')
open(yama, 'w', encoding='utf-8', newline='\n').write((govde + '\n' if govde else '') + ek)
PY
echo "MCP yaması yazıldı: $YAMA"

# 2) Beceriler. Önek, hukuk eklentisindeki aynı adlı becerinin (get-started) üzerine yazmayı önler.
mkdir -p "$DSH/skills"
SAYI=0
for kaynak in "$DEPO"/skills/*/; do
  ad="imzala-musavir-$(basename "$kaynak")"
  rm -rf "${DSH:?}/skills/$ad"
  cp -R "${kaynak%/}" "$DSH/skills/$ad"
  python3 - "$DSH/skills/$ad/SKILL.md" "$ad" <<'PY'
import re, sys
yol, ad = sys.argv[1], sys.argv[2]
metin = open(yol, encoding='utf-8').read()
open(yol, 'w', encoding='utf-8', newline='\n').write(re.sub(r'(?m)^name:.*$', 'name: ' + ad, metin, count=1))
PY
  SAYI=$((SAYI + 1))
done
echo "Beceriler kopyalandı ($SAYI adet): $DSH/skills"

# 3) Çalışma kuralları (işaretler arasındaki bölüm her çalıştırmada yenilenir)
KURALLAR="$DSH/AGENTS.md"
if [[ -f "$KURALLAR" ]]; then cp "$KURALLAR" "$KURALLAR.yedek-$DAMGA"; fi
python3 - "$KURALLAR" "$BURASI/AGENTS.md" <<'PY'
import os, sys
hedef, kaynak = sys.argv[1], sys.argv[2]
bas, son = '<!-- imzala-musavir:baslangic -->', '<!-- imzala-musavir:bitis -->'
bolum = bas + '\n' + open(kaynak, encoding='utf-8').read().strip() + '\n' + son + '\n'
if os.path.exists(hedef):
    eski = open(hedef, encoding='utf-8').read()
    i, j = eski.find(bas), eski.find(son)
    if i >= 0 and j > i:
        yeni = eski[:i] + bolum + eski[j + len(son):].lstrip('\r\n')
    else:
        yeni = eski.rstrip() + '\n\n' + bolum
else:
    yeni = bolum
open(hedef, 'w', encoding='utf-8', newline='\n').write(yeni)
PY
echo "Çalışma kuralları yazıldı: $KURALLAR"

# 4) Anahtar
if [[ -z "${IMZALA_ANAHTAR:-}" ]]; then
  echo "IMZALA_ANAHTAR tanımlı değil. Anahtarı https://mcp.imzala.net/anahtar adresinden alıp kabuk profilinizde export edin."
fi
echo "Bitti. DeepSeek Harness'ı tamamen kapatıp yeniden açın; aletler mcp__imzala-musavir__ önekiyle görünür."
