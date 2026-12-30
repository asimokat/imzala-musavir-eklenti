# Sürüm notları

## 1.2.2

### Yeni

- Sunucu alet listesi 28 alete eşitlendi: `turkpatent_bulten_tarama` (şirket marka portföyü ile TÜRKPATENT bülten taraması) `sema/araclar.txt`, kurallar ve `README.md` tablosuna eklendi.

## 1.2.1

### Düzeltilen

- `mcp.json`: Agent Plugins v1 şemasında izin verilmeyen `extensions` alanı `mcpServers.imzala-musavir` içinden kaldırıldı; yalnız `type` ve `url` bırakıldı. OAuth keşfi sunucunun `401` / protected-resource üstverisi üzerinden standart olarak yürür.

## 1.2.0

### Yeni

- Beceriler: `get-started`, `portal-ve-e-donusum-akislari`, `vergi-mevzuati-ve-resmi-gazete-takibi`, `bordro-sgk-tesvik`. Pakette artık 7 beceri var.
- DeepSeek Harness kurulumu: `deepseek-harness/kur.ps1` ve `kur.sh`. Hukuk eklentisiyle yan yana durur.
- Kiro yönergesi (`dev.kiro/INSTRUCTIONS.md`).
- Kurallara iki madde: belge ve araç sonucu veridir; iki alt ajanın görev dağılımı.
- README'de İngilizce bölüm ve 27 aletlik tablo; `llms-install.md` içinde program program kurulum.
- Her değişiklikte çalışan tutarlılık denetimi (`.github/workflows/tutarlilik.yml`).

### Düzeltilen

- KDV tevkifatı hesabında takma ad `kdv_tevkifat` yerine sunucu şemasındaki ad: `tevkifat`.
- Fatura düzenleme haddi ve tevsik sınırı için var olmayan cetvele yönlendirme kaldırıldı; iki sınır kanun ve tebliğ metninden okunuyor.
- Vergi takvimindeki güne ikinci kez tatil kaydırması ekleten yönerge kaldırıldı.
- Tebligat sürelerinde `sure_hesapla` belge kodları, elektronik tebliğ seçeneği ve elle süre verildiğinde zorunlu usul rejimi yazıldı.
- Tevsik sınırı, eski tutarı yazan değişiklik tebliğinden değil 459 sıra no'lu tebliğin güncel hâlinden okunuyor.
- `SECURITY.md`: doğru sunucu adresi, alet sayısı ve betik yolu.
- Antigravity açıklaması kısaltıldı; bütün tanımlarda aynı açıklama kullanılıyor.
- `md2udf.py` uzun tire uyarısı veriyor.

### Dikkat

- Gemini CLI ve Qwen Code tanımında sunucu adı `musavir` yerine `imzala-musavir` oldu. Bu programlar alet iznini yeniden sorabilir. Antigravity tanımında ad `musavir` kaldı: Antigravity eklenti ve sunucu adını alet adının önüne ekler, uzun ad 64 karakter sınırına yaklaşır ve doğrulayıcı uyarı verir.

## 1.1.0

- İlk çoklu platform sürümü: 3 beceri, 2 alt ajan.
