#!/usr/bin/env python3
"""Depo tutarlılık denetimi. Kullanım: tutarlilik_denetle.py [--canli] [--kok KLASOR]

Yerel denetim ağa bağlanmaz. --canli, sema/ listelerini sunucunun yayımladığı
alet listesi ve hesap modlarıyla karşılaştırır.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

import yaml

BURASI = os.path.dirname(os.path.abspath(__file__))
SUNUCU = "imzala-musavir"
ADRES = "https://mcp.imzala.net/musavir/mcp"
# Antigravity alet adının önüne eklenti ve sunucu adını ekler; uzun ad 64 karakter sınırına takılır.
SUNUCU_ANTIGRAVITY = "musavir"
MANIFESTLER = ["plugin.json", ".cursor-plugin/plugin.json", ".codex-plugin/plugin.json",
               ".antigravity-plugin/plugin.json", "gemini-extension.json"]
YASAK = ["avu" "kat", "hukuki gö" "rüş", "danış" "manlık", "ücr" "et", "60 g" "ün", "14 g" "ün",
         "fiy" "at", "dene" "me", " t" "l", "\u20ba"]
METIN = (".md", ".mdc", ".json", ".yaml", ".yml", ".txt", ".py", ".ps1", ".sh")

hatalar = []


def hata(yer, ileti):
    hatalar.append(f"{yer}: {ileti}")


def liste(ad):
    with open(os.path.join(BURASI, "sema", ad), encoding="utf-8") as f:
        return [s.strip() for s in f if s.strip()]


class Yukleyici(yaml.SafeLoader):
    """cordis.patch.yml içindeki !!js etiketini metin olarak okur."""


Yukleyici.add_constructor("tag:yaml.org,2002:js", lambda y, d: y.construct_scalar(d))


def dosyalar(kok):
    for klasor, altlar, adlar in os.walk(kok):
        altlar[:] = [a for a in altlar if a not in (".git", "node_modules", "__pycache__")]
        for ad in adlar:
            if ad != ".git":
                yield os.path.relpath(os.path.join(klasor, ad), kok).replace("\\", "/")


def on_bilgi(metin):
    m = re.match(r"---\n(.*?)\n---\n(.*)", metin, re.S)
    return (yaml.safe_load(m.group(1)), m.group(2)) if m else (None, metin)


def denetle(kok):
    araclar, modlar = liste("araclar.txt"), liste("hesap-modlari.txt")
    cetveller, alanlar = liste("cetveller.txt"), liste("alanlar.txt")
    metin = {}

    # 1 ve 2: BOM ve sözdizimi
    for yol in dosyalar(kok):
        if not yol.endswith(METIN):
            continue
        with open(os.path.join(kok, yol), "rb") as f:
            ham = f.read()
        bom = 0
        while ham[bom * 3:bom * 3 + 3] == b"\xef\xbb\xbf":
            bom += 1
        beklenen = 1 if yol.endswith(".ps1") else 0
        if bom != beklenen:
            hata(yol, f"BOM sayısı {bom}, beklenen {beklenen}")
        if yol.endswith(".sh") and b"\r" in ham:
            hata(yol, "kabuk betiğinde CR satır sonu var")
        metin[yol] = ham[bom * 3:].decode("utf-8").replace("\r\n", "\n")
        try:
            if yol.endswith(".json"):
                json.loads(metin[yol])
            elif yol.endswith((".yaml", ".yml")):
                yaml.load(metin[yol], Loader=Yukleyici)
            elif yol.endswith(".py"):
                compile(metin[yol], yol, "exec")
        except (ValueError, SyntaxError, yaml.YAMLError) as e:
            hata(yol, f"ayrıştırılamadı: {e}")

    def oku(yol):
        if yol not in metin:
            hata(yol, "dosya yok")
        return metin.get(yol, "")

    # 3: sürüm ve açıklama
    kimlik = {}
    for yol in MANIFESTLER:
        try:
            kimlik[yol] = json.loads(oku(yol) or "{}")
        except ValueError:
            kimlik[yol] = {}
    surum = kimlik["plugin.json"].get("version")
    for yol, m in kimlik.items():
        if m.get("version") != surum:
            hata(yol, f"sürüm {m.get('version')}, plugin.json {surum}")
        if not yol.startswith(".anti") and m.get("description") != kimlik["plugin.json"].get("description"):
            hata(yol, "açıklama plugin.json ile aynı değil")
    if f"## {surum}\n" not in oku("CHANGELOG.md"):
        hata("CHANGELOG.md", f"{surum} başlığı yok")
    uzunluk = len(kimlik[".antigravity-plugin/plugin.json"].get("description", ""))
    if not 120 <= uzunluk <= 160:
        hata(".antigravity-plugin/plugin.json", f"açıklama {uzunluk} karakter, 120-160 olmalı")

    # 4: sunucu adı ve adresi
    for yol in ("mcp.json", ".mcp.json", "gemini-extension.json", "mcp_config.json"):
        try:
            sunucular = json.loads(oku(yol) or "{}").get("mcpServers", {})
        except ValueError:
            continue
        ad = SUNUCU_ANTIGRAVITY if yol == "mcp_config.json" else SUNUCU
        if list(sunucular) != [ad]:
            hata(yol, f"sunucu adı {list(sunucular)}, beklenen {ad}")
        for s in sunucular.values():
            if ADRES not in s.values():
                hata(yol, "sunucu adresi yanlış")
    for yol, t in metin.items():
        if yol != ".github/scripts/tutarlilik_denetle.py" and "mcp.imzala.net/mcp" in t:
            hata(yol, "hukuk hattının adresi geçiyor")

    # 5: ön bilgi
    beceriler = sorted({y.split("/")[1] for y in metin if y.startswith("skills/")})
    ajanlar = sorted(y[7:-3] for y in metin if y.startswith("agents/"))
    for yol, ad in [(f"skills/{b}/SKILL.md", b) for b in beceriler] + [(f"agents/{a}.md", a) for a in ajanlar]:
        try:
            bilgi, _ = on_bilgi(oku(yol))
        except yaml.YAMLError as e:
            hata(yol, f"ön bilgi ayrıştırılamadı: {e}")
            continue
        if not bilgi or bilgi.get("name") != ad:
            hata(yol, "ön bilgideki name dosya adıyla aynı değil")
        elif not 20 <= len(bilgi.get("description") or "") <= 1024:
            hata(yol, "description 20-1024 karakter olmalı")

    # 6: sayılar
    kalip = [(r"(?<!of )\b(\d+)[ `*]+(?:MCP )?(?:tools|alet\w*)\b(?! are)", len(araclar)),
             (r"\b\d+ of (\d+) tools", len(araclar)), (r"\b(\d+) of \d+ tools", len(araclar) - 1),
             (r"\b(\d+)[ `*]+(?:bundled )?(?:skills|beceri\w*)\b", len(beceriler)),
             (r"\b(\d+)[ `*]+(?:read-only )?(?:sub-)?agents\b", len(ajanlar)),
             (r"\b(\d+)[ `*]+alt ajan", len(ajanlar)),
             (r"\b(\d+) calculation modes", len(modlar)),
             (r"\b(\d+) (?:resmî rakam cetvel|official rate tables)", len(cetveller))]
    for yol, t in metin.items():
        if yol.startswith(".github/"):
            continue
        if yol == "CHANGELOG.md":
            t = t.split("\n## ")[1]
        t = re.sub(r"dışındaki \d+ alet", "", t)
        for k, dogru in kalip:
            for m in re.finditer(k, t):
                if int(m.group(1)) != dogru:
                    hata(yol, f"'{m.group(0)}' yazıyor, gerçek sayı {dogru}")
    kurallar = oku("rules/AGENTS.md")
    for ad in beceriler:
        for yol in ("README.md", "llms-install.md", "rules/AGENTS.md"):
            if f"`{ad}`" not in oku(yol):
                hata(yol, f"{ad} becerisi anılmıyor")
    for ad in ajanlar:
        if f"`{ad}`" not in kurallar:
            hata("rules/AGENTS.md", f"{ad} alt ajanı anılmıyor")

    # 7: alet, hesap modu, cetvel ve alan adları
    ilk = next((s for s in kurallar.split("\n") if s.startswith("Bu kurallar")), "")
    if [a for a in re.findall(r"`([a-z_]+)`", ilk) if a in araclar][:len(araclar)] != araclar:
        hata("rules/AGENTS.md", "başlıktaki alet listesi sema/araclar.txt ile aynı değil")
    if sorted(re.findall(r"^\| `([a-z_]+)` \|", oku("README.md"), re.M)) != sorted(araclar):
        hata("README.md", "alet tablosu sema/araclar.txt ile aynı değil")
    bilinen = set(araclar) | set(modlar) | set(alanlar)
    for yol, t in metin.items():
        if not yol.startswith(("skills/", "agents/", "rules/", "dev.kiro/", "deepseek-harness/")) \
                or not yol.endswith((".md", ".mdc")):
            continue
        for ad in re.findall(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+)+)(?:=[^`]*)?`", t):
            if ad not in bilinen:
                hata(yol, f"bilinmeyen alet, mod ya da alan adı: {ad}")
        # Rejim verilmezse 26.12.2026 öncesi sunucu HMK sayıp son günü geç gösteriyordu; yeni sunucu en erken günü verir. Rejim yine de yazılır.
        for satir in t.split("\n"):
            if "yeniden çağır" in satir and "usuli_rejim=" not in satir:
                hata(yol, "süre yeniden çağrısında usuli_rejim yok")
        for ad in re.findall(r'hesap_turu="([^"]+)"', t):
            if ad not in modlar:
                hata(yol, f"bilinmeyen hesap modu: {ad}")
        for ad in re.findall(r'(?:kod="|`)([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)["`]', t):
            if ad not in cetveller and ad != "IMZALA_ANAHTAR":
                hata(yol, f"bilinmeyen cetvel: {ad}")

    # 8: kural kopyaları
    try:
        bilgi, govde = on_bilgi(oku("rules/imzala-musavir.mdc"))
        if not bilgi or govde.strip() != kurallar.strip():
            hata("rules/imzala-musavir.mdc", "ön bilgi yok ya da gövde rules/AGENTS.md ile aynı değil")
    except yaml.YAMLError as e:
        hata("rules/imzala-musavir.mdc", f"ön bilgi ayrıştırılamadı: {e}")
    if not oku("deepseek-harness/AGENTS.md").startswith(kurallar.strip()):
        hata("deepseek-harness/AGENTS.md", "rules/AGENTS.md metniyle başlamıyor")
    if kurallar.strip() not in oku("dev.kiro/INSTRUCTIONS.md"):
        hata("dev.kiro/INSTRUCTIONS.md", "rules/AGENTS.md metnini içermiyor")

    # 9: anılan dosya yolları
    for yol, t in metin.items():
        if yol.startswith(".github/") or yol == "CHANGELOG.md":
            continue
        adaylar = re.findall(r"`((?:skills|agents|rules|deepseek-harness|dev\.kiro)/[\w./-]+)`", t)
        if yol.endswith("plugin.json"):
            adaylar += re.findall(r'"\./([\w./-]+)"', t)
        for a in adaylar:
            if not os.path.exists(os.path.join(kok, a)):
                hata(yol, f"anılan yol yok: {a}")

    # 10: yasak sözcükler ve uzun tire
    for yol, t in metin.items():
        kucuk = t.replace("İ", "i").replace("I", "ı" if yol.endswith((".md", ".mdc")) else "i").lower()
        for y in YASAK:
            if y in kucuk or y in t.lower():
                hata(yol, f"meslek çerçevesine aykırı sözcük: {y!r}")
        if yol.endswith((".md", ".mdc", ".json", ".yaml", ".yml")) and re.search("[\u2013\u2014]", t):
            hata(yol, "uzun ya da orta tire var")
    return len(metin), len(beceriler), len(ajanlar)


def getir(adres, govde=None):
    basliklar = {"Accept": "application/json, text/event-stream", "User-Agent": "plugin-ci"}
    if govde is not None:
        govde = json.dumps(govde).encode()
        basliklar["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(adres, govde, basliklar), timeout=30) as r:
        t = r.read().decode("utf-8")
    m = re.search(r"^data: (.*)$", t, re.M)
    return json.loads(m.group(1) if m else t)


def canli():
    kart = getir("https://mcp.imzala.net/.well-known/mcp/server-card.json")
    adlar = {a["name"] for a in kart.get("tools", [])}
    if adlar != set(liste("araclar.txt")):
        hata("canlı", f"alet farkı: {sorted(adlar ^ set(liste('araclar.txt')))}")
    yanit = getir("https://mcp.imzala.net/hesaplama",
                  {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    for a in yanit["result"]["tools"]:
        if a["name"] == "hukuk_hesapla":
            modlar = set(a["inputSchema"]["properties"]["hesap_turu"]["enum"])
            if modlar != set(liste("hesap-modlari.txt")):
                hata("canlı", f"hesap modu farkı: {sorted(modlar ^ set(liste('hesap-modlari.txt')))}")
            break
    else:
        hata("canlı", "hukuk_hesapla bulunamadı")
    print(f"canlı: {len(adlar)} alet karşılaştırıldı")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--canli", action="store_true")
    p.add_argument("--kok", default=os.path.join(BURASI, "..", ".."))
    secim = p.parse_args()
    if secim.canli:
        canli()
    else:
        print("%d metin dosyası, %d beceri, %d alt ajan" % denetle(secim.kok))
    for h in hatalar:
        print("HATA", h)
    print(f"{len(hatalar)} hata")
    sys.exit(1 if hatalar else 0)
