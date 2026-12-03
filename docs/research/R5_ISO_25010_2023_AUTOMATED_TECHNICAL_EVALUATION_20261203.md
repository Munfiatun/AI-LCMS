# R5 — Evaluasi Teknis Pendahuluan ISO/IEC 25010:2023 (Tanpa Responden)

**Tanggal penyusunan:** 3 Desember 2026 (WIB)  
**Objek:** AI-LCMS, branch dasar `research/r5-ui-ux-simplification`  
**Jenis evaluasi:** verifikasi teknis parsial, dengan pengujian otomatis (*automated feature/HTTP tests*) pada data sintetis  
**Status hasil evaluasi awal:** PASS untuk **enam skenario teknis otomatis yang dipilih** (69 PHPUnit tests, 409 assertions); **BELUM DITETAPKAN** untuk kelayakan keseluruhan ISO 25010; **NOT TESTED** untuk ISO 25019 dan validitas pedagogis.

## 1. Tujuan, ruang lingkup dan standar

Studi ini mengambil *bagian yang dapat diotomatisasi* dari kisi-kisi [Kisi-Kisi Instrumen ISO 2023 AI-LCMS R5](Kisi_Kisi_Instrumen_ISO_25010_25019_2023_AI_LCMS_R5.docx).

- **ISO/IEC 25010:2023 — Product Quality Model:** fokus pada bukti implementasi fitur, autentikasi, integritas dan isolasi treatment. Tidak mengklaim telah menguji semua sembilan karakteristik.
- **ISO/IEC 25019:2023 — Quality-in-Use Model:** **NOT TESTED**. Kualitas dalam penggunaan oleh guru dan siswa tidak dapat diturunkan semata dari hasil PHPUnit atau simulasi operator. Kuesioner, pengalaman, penerimaan dan dampak belum dinilai.
- Evaluasi bukan sertifikasi ISO, bukan hasil uji responden, bukan validasi pedagogis Rule-Based versus Fuzzy, dan bukan eksperimen peningkatan hasil belajar.

Istilah karakteristik mengikuti dokumen kisi-kisi R5, tetapi dua salinan ISO berlisensi belum menjadi lampiran yang dapat diverifikasi; sebelum publikasi akademik cocokkan rujukan dan klausul terhadap salinan resmi.

## 2. Metodologi

1. Gunakan commit penelitian yang dibekukan dan jalankan GitHub Actions pada PR terpisah. Jangan melakukan merge ke `main`.
2. Batasi environment `APP_ENV=testing`, database SQLite `:memory:`, tanpa `DB_URL`, menggunakan fixture sintetis Laravel; jangan menggunakan database penelitian nyata, data pribadi, atau provider AI produksi.
3. Jalankan *existing feature tests* secara aktual untuk masing-masing kasus yang dipetakan dari instrumen `TC01–TC20`. Script menghitung jumlah tes lulus/skipped dan exit code, lalu mengeluarkan JSON, CSV, dan Markdown yang hanya berisi ringkasan teknis.
4. Nilai **PASS** jika suite terpilih selesai dengan kode 0, setidaknya satu tes dinyatakan lulus, dan tidak ada skipped. **FAIL** jika exit code tidak nol/timeout. **BLOCKED** jika suite hilang, seluruhnya skipped, atau tidak ada kasus uji yang dapat dikonfirmasi.
5. **PASS berlaku untuk batas skenario otomatis tersebut saja**, bukan keseluruhan karakteristik/subkarakteristik ISO. Untuk bukti di luar cakupan, status tetap NOT TESTED/BLOCKED dan harus dijelaskan.
6. Tinjau hasil Quality Gate, MySQL acceptance, browser readiness, dan migrasi historis terpisah sebagai *supporting engineering evidence* dengan run ID dan commit masing-masing; jangan menggantikannya dengan hasil responden.

## 3. Pemetaan uji otomatis dan indikator

| Kode instrumen | Karakteristik terpilih | Bukti dan aturan pengujian | Metode | Status evaluasi |
| --- | --- | --- | --- | --- |
| TC01 | Functional Suitability | `R5PilotDemoReadinessTest`: provisioning teacher, adaptive/control demo, role-specific journeys | Laravel fixture/HTTP test | **PASS — CI skenario terpilih** |
| TC02 | Functional Suitability → Functional correctness | `QuizEngineTest`: oracle 1 dari 2 jawaban benar = 10/20 poin = 50% | Automated scoring oracle + HTTP | **PASS — CI skenario terpilih** |
| TC03 | Functional Suitability / Security | `ExperimentAssignmentRecommendationIsolationTest`: non-adaptive tidak mendapat rekomendasi aktif atau direct workspace exposure | Feature/isolation test | **PASS — CI skenario terpilih** |
| TC13 | Security → Confidentiality | `PhaseZeroSecurityTest`: akses tidak sah antarperan dan kursus harus ditolak | Negative/authorization HTTP test | **PASS — CI skenario terpilih** |
| TC14 | Security → Integrity | `ResearchEventIdempotencyIntegrityTest`: UUID dan snapshots historis, idempotensi, repeatable events | Database-level feature test (SQLite) | **PASS — CI skenario terpilih** |
| TC16 | Security → Authenticity | `FoundationAuthAndRoleTest`: login valid, invalid, inactive, dan proteksi dashboard | Authentication HTTP test | **PASS — CI skenario terpilih** |

Catatan kasus:
- TC01 pada harness hanya membuktikan *test setup dan cakupan kasus internal*; jalur browser real tetap membutuhkan workflow Chromium terpisah.
- TC02 oracle hanya mencakup contoh tipe/konfigurasi kuis yang diuji.
- TC13 bukan audit penetrasi, vulnerability scan, atau verifikasi keamanan seluruh aplikasi.
- TC14 bukan migrasi historis MySQL staging penuh; [PR #38](https://github.com/Munfiatun/AI-LCMS/pull/38) memiliki bukti MySQL sintetis tersendiri.
- TC16 bukan bukti autentikasi multi-faktor atau pengujian semua ancaman sesi.

## 4. Status indikator lain dari kisi-kisi

| Kode | Sasaran | Status pada evaluasi ini | Alasan |
| --- | --- | --- | --- |
| TC04 | p95/20 concurrent users | **NOT TESTED** | Perlu pengukuran beban terkontrol, mesin, dataset dan target jelas |
| TC05 | Pengguna baru mempelajari menu | **NOT TESTED** | Perlu observasi pengguna baru atau penilaian inspeksi yang dipisahkan |
| TC06 | Keyboard / kontrol Slidebook | **NOT FULLY TESTED** | Chromium smoke tidak setara audit keyboard seluruh alur |
| TC07 | Input tidak valid dan publish gate | **NOT MAPPED YET** | Tes di repository ada, tetapi tidak ditelusuri dalam harness ini |
| TC08 | Assistive accessibility | **NOT TESTED** | Perlu target alat bantu dan prosedur audit |
| TC09 | Pesan empty/error | **NOT MAPPED YET** | Perlu tes indikator yang cocok |
| TC10 | Reliability repeated operations | **NOT MAPPED YET** | Perlu jumlah siklus, definisi fail, dan metrik |
| TC11 | AI provider fault injection | **NOT MAPPED YET** | Tes independen mungkin tersedia, belum dijalankan sebagai kasus ISO ini |
| TC12 | Backup dan restore | **SUPPORTING CI ONLY** | Bukti audit MySQL historis sintetis pada PR #38; bukan staging riil |
| TC15 | Accountability audit trail | **NOT TESTED** | Perlu definisi daftar aksi kritis dan pemeriksaan log |
| TC17 | Incident tracing | **NOT MAPPED YET** | Perlu bukti log tersanitasi per insiden |
| TC18 | Full regression / reproducibility | **SUPPORTING CI ONLY** | Quality Gate terpisah, bukan satu indikator lengkap |
| TC19 | Lintas browser dan viewport | **PARTIAL BROWSER CI** | Chromium desktop + 375px tersedia, belum matriks Chrome/Firefox/Safari lengkap |
| TC20 | Installability | **SUPPORTING CI ONLY** | Setup sementara CI, belum target deployment target |
 
**Kriteria 20 VU, p95 3 detik, atau completion 85% dalam kisi-kisi adalah usulan peneliti; bukan ambang yang ditetapkan ISO.**

## 5. Pengolahan hasil

- **Per-skenario otomatis:** `PASS/FAIL/BLOCKED` disertai nama kelas PHPUnit, jumlah tes, dan ringkasan eksekusi.
- **Ringkasan yang sah:** `jumlah skenario teknis yang PASS / jumlah skenario teknis terpilih yang dieksekusi`, dengan penyebut dilaporkan eksplisit; angka ini **bukan skor persentase kualitas ISO**.
- **Indikator belum diuji:** `NOT TESTED`, tidak diberi nilai PASS, tidak diganti nol atau dipakai untuk konklusi kelayakan umum.
- **Kegagalan keamanan kritis:** hentikan klaim readiness produk sampai diperbaiki dan diulang pengujiannya; jangan merata-ratakan dengan indikator lain.

## 6. Bukti pelaksanaan yang wajib dilampirkan

- Github Actions **R5 ISO 25010 Technical Evidence (no respondents)** pada commit PR: berkas `results.json`, `results.csv`, `summary.md`.
- Github Actions **Quality Gate**, **R5 Real Browser Readiness**, **R5 MySQL Concurrency Acceptance** pada commit yang sama, ketika berhasil.
- Untuk klaim migrasi data historis, gunakan bukti pada commit/run PR #38 secara terpisah; jangan dianggap sudah merge.

## 7. Kesimpulan dan keterbatasan

**Keputusan awal: PASS UNTUK SKENARIO TERPILIH, BUKAN PEMENUHAN ISO MENYELURUH**. Evaluasi bertujuan menyediakan **bukti teknis awal yang bisa dipresentasikan pada 4 Desember 2026**, tanpa merekrut guru/siswa. Kesimpulan akhir harus diperbarui berdasarkan log run nyata.

Bahkan setelah suite PASS, klaim yang diizinkan hanya bahwa **skenario terpilih menunjukkan hasil implementasi yang diharapkan dalam lingkungan pengujian sintetis**. Status kelayakan sistem berdasarkan seluruh ISO/IEC 25010:2023 masih **belum dapat ditetapkan**; ISO/IEC 25019:2023 tetap **belum dievaluasi secara empiris**.


## 8. Hasil empiris aktual (3 Desember 2026)

**Baseline evaluasi:** commit `1ee595fed15746da3b21ac4dbeb17cac87c42e17` pada PR penelitian `test/r5-iso-25010-technical-evaluation`.

**Workflow yang benar-benar berjalan:**
- [ISO Technical Evidence #47137711440](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137711440) — **PASS**, enam kelompok kasus; hasil numerik di bawah berasal dari output PHPUnit aktual.
- [Quality Gate #47137711505](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137711505) — **PASS**: 574 passed / 3.827 assertions; **3 skipped** karena khusus MySQL dalam suite SQLite; Vite frontend build PASS.
- [MySQL 8.4 Concurrency #47137711082](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137711082) — **PASS**: 3 tests / 14 assertions pada database sementara.
- [ISO Instrument Validation #47137711374](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137711374) — **PASS**, 5 internal tests; **bukan validasi oleh ahli atau responden**.
- [Real Browser Readiness #47137711098](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137711098) — bukti lintasan browser terpisah; tidak dipakai menggantikan task-based usability testing manusia.

### 8.1 Hasil terpilih dari 20 kasus instrumen

| Kasus | PHPUnit suite yang dijalankan | Tes passed | Assertions | Status scoped |
| --- | --- | ---: | ---: | --- |
| TC01 | R5PilotDemoReadinessTest | 3 | 33 | **PASS** |
| TC02 | QuizEngineTest | 1 | 11 | **PASS** |
| TC03 | ExperimentAssignmentRecommendationIsolationTest | 13 | 133 | **PASS** |
| TC13 | PhaseZeroSecurityTest | 38 | 169 | **PASS** |
| TC14 | ResearchEventIdempotencyIntegrityTest | 4 | 19 | **PASS** |
| TC16 | FoundationAuthAndRoleTest | 10 | 44 | **PASS** |
| **Total** | **6 mapped suites** | **69** | **409** | **6 PASS, 0 FAIL, 0 BLOCKED** |

**Penyebut yang tepat:** 6/6 *skenario teknis yang dipilih* lulus dalam CI. Ini **bukan** berarti 6/20 indikator ISO tervalidasi secara penuh, karena setiap kelas tes hanya memverifikasi sebagian indikator operasional dan konteks. Semua 14 kasus lainnya tetap tidak boleh otomatis dinilai lulus.

### 8.2 Transparansi kegagalan awal dan koreksi

Dua run pertama [#47137135332](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137135332) dan [#47137477020](https://github.com/Munfiatun/AI-LCMS/actions/runs/47137477020) **FAIL** pada 5 dari 6 suite; log diagnostik menegaskan exception `Vite manifest not found at public/build/manifest.json` saat HTTP tests merender halaman Blade. Itu merupakan kekurangan **lingkungan workflow evaluasi ISO baru**, bukan bukti bahwa perhitungan skor kuis atau security production salah. Koreksi dilakukan **hanya pada workflow**: instal Node.js 22, `npm ci`, `npm run build` dan pemeriksaan keberadaan manifest. Pada run final, 6 suite PASS. Bukti gagal awal dipertahankan, tidak dihapus.

### 8.3 Keputusan untuk presentasi

**Dapat dinyatakan:** `Pengujian teknis pendahuluan dengan enam kelompok kasus terpetakan dari kisi-kisi Product Quality ISO/IEC 25010:2023 berhasil lulus pada 69 pengujian PHPUnit dan 409 assertions di lingkungan sintetis GitHub Actions. Pengujian regresi penuh juga telah lulus.`

**Tidak boleh dinyatakan:** `AI-LCMS telah dinyatakan memenuhi ISO 25010:2023 dan ISO 25019:2023 secara keseluruhan`, `algoritma telah divalidasi ahli`, atau `guru/siswa puas dengan aplikasi`. Belum ada observasi responden, hasil kuesioner, benchmark 20 concurrent virtual users/p95 yang didedikasikan untuk indikator TC04, ataupun audit aksesibilitas asistif lengkap.

**Langkah kelanjutan:** tinjau hasil bersama pembimbing, lengkapi TC04/TC06/TC08 dan indikator kritis lainnya bila diperlukan, serta putuskan secara metodologis apakah pengujian ISO 25019:2023 akan menjadi studi terpisah.
