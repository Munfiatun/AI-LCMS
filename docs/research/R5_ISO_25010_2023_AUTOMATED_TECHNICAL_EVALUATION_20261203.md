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


---

## 9. Ekstensi evaluasi seluruh kisi-kisi TC01–TC20 (3 Desember 2026)

**Baseline bukti nyata:** `7b8f420e0a03ccc58f8c233fc15f70b01b553beb` (PR #39), [GitHub Actions #47140506469](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506469). Dua job baru **success** dalam menjalankan evaluasi; ini tidak berarti hasil metrik semuanya lulus.

Dokumen lengkap tetap menggunakan isi kisi-kisi Word awal dan standar **Product Quality ISO/IEC 25010:2023**, tanpa menyamakan `Quality-in-Use ISO/IEC 25019:2023` dengan tes otomatis. Seluruh **20 kasus** telah diaudit status buktinya, tetapi tidak semuanya sudah bisa diuji sepenuhnya tanpa pengguna atau lingkungan khusus.

### 9.1 Hasil pemetaan 20 kasus instrumen (suite otomatis dan cakupan)

| Kode | Ruang lingkup utama | Status bukti di runner PHP | Pembatas interpretasi |
| --- | --- | --- | --- |
| TC01 | Login/peran fixture demo | **PASS_SCOPED** | Alur browser diuji terpisah |
| TC02 | Oracle nilai kuis | **PASS_SCOPED** | Sebagian konfigurasi kuis |
| TC03 | Isolasi adaptif/kontrol | **PASS_SCOPED** | Tidak ada pengambilan data siswa |
| TC04 | Stress query/dashboard | **PARTIAL** | 20-VU HTTP smoke terpisah, bukan produksi |
| TC05 | Pengenalan dan learnability pengguna baru | **NOT_TESTED** | Tidak ada peserta pemula |
| TC06 | Kontrol keyboard dan UI | **PARTIAL** | Keyboard dasar browser diperiksa, bukan semua tugas |
| TC07 | Penolakan input/kuis belum layak | **PASS_SCOPED** | Semua form lain belum tercakup |
| TC08 | Aksesibilitas | **PARTIAL** | Ditemukan masalah axe; audit manual/assistive belum ada |
| TC09 | Pesan status/empty/error | **PARTIAL** | Bahasa UI diuji pada kode; pemahaman nyata tidak diobservasi |
| TC10 | Keandalan operasional | **PARTIAL** | Stabilitas fixture demo, bukan field uptime |
| TC11 | Failure injection AI quiz | **PASS_SCOPED** | Sebagian kegagalan provider disimulasikan |
| TC12 | Backup dan restore | **NOT_TESTED dalam runner ini** | Bukti pendukung MySQL historis sintetis ada di PR #38 |
| TC13 | Proteksi akses | **PASS_SCOPED** | Bukan penetration test |
| TC14 | Integritas event/snapshot | **PASS_SCOPED** | SQLite fixture; bukan staging historis nyata |
| TC15 | Pelacakan aktor/event | **PARTIAL** | Belum mengaudit semua tindakan kritis |
| TC16 | Login dan role authorization | **PASS_SCOPED** | Bukan penilaian semua ancaman autentikasi |
| TC17 | Penanganan error/diagnosis | **PARTIAL** | Logging privat lengkap belum diperiksa |
| TC18 | Pengujian regresi | **PASS_SCOPED** | 3 tes MySQL khusus skipped dalam SQLite, CI MySQL terpisah |
| TC19 | Cross-browser/mobile | **NOT_TESTED dalam runner PHP** | Diukur *terpisah* di 9 browser×viewport dan ditemukan masalah aksesibilitas |
| TC20 | Setup instalasi/seed | **PARTIAL** | Lingkungan disposable CI, bukan target produksi |

**Ringkasan pemetaan runner PHP (bukan jumlah karakteristik ISO yang lulus):** **9 PASS_SCOPED; 8 PARTIAL; 3 NOT_TESTED**. Semua kelas yang dipilih berhasil dieksekusi tanpa FAIL/BLOCKED dalam runner PHP. **14 kelas tes PHPUnit unik terpilih = 156 tests PASS dan 871 assertions**. Full regression seluruh aplikasi pada runner tersebut = **574 tests PASS / 3.827 assertions, 3 MySQL-only skipped**. Jangan menjumlahkan lagi subset dengan keseluruhan karena terjadi tumpang tindih.

**Bukti unduh:** pada [GitHub Actions #47140506469](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506469), artefak `r5-iso-25010-expanded-php-evidence`: `expanded_results.json`, `expanded_results.csv`, `expanded_summary.md`, dan keluaran enam kasus awal.

### 9.2 Pengujian TC04 — HTTP performance smoke 20 virtual users

**Konfigurasi:** GitHub Actions Ubuntu, Laravel 13 `php artisan serve` **satu worker pengembangan**, PHP 8.4, SQLite demo sementara, `AI_PROVIDER=mock`; target `127.0.0.1:8000`, tanpa koneksi luar, tanpa data riil. **20 concurrent virtual users × 4 batch = 80 HTTP GET** ke endpoint publik `/login` dan `/courses`, setelah warmup. Tidak mengukur request terautentikasi atau provider AI.

| Metrik aktual | Hasil |
| --- | ---: |
| Jumlah VU simultan | 20 |
| Jumlah request terukur | 80 |
| Median waktu respons | **92,753 ms** |
| Persentil ke-95 / p95 | **162,963 ms** |
| Maksimum | **181,947 ms** |
| Error HTTP/transport | **0** |
| Error rate | **0,0%** |
| Penilaian terhadap ambang usulan `p95 ≤ 3.000 ms` dan error rate `<1%` | **PASS_PROVISIONAL (lingkungan smoke khusus)** |

**Interpretasi:** ini bukti numerik terukur yang sah **untuk 80 request publik pada server CI satu worker**, bukan bukti bahwa 20 sesi pengguna penuh/kuis simultan bisa beroperasi dengan kecepatan tersebut pada infrastruktur sekolah atau produksi. Ambang usulan bukan nilai yang ditetapkan ISO. **TC04 tetap PARTIAL** sampai uji pada target hosting, dataset, dan proses yang relevan.

### 9.3 Pengujian TC06 / TC08 / TC19 — browser dan aksesibilitas otomatis

**Pengukuran aktual:** Chromium, Firefox, dan WebKit Linux; viewport 375, 768, dan 1280 piksel; **9 kombinasi** dengan **18 halaman** `/student/courses` dan `/student/adaptive-recommendations` (akun demo adaptif). Pengecekan keyboard dasar dan **axe-core 4.10.3** menggunakan tag WCAG A/AA.

| Hasil | Bukti |
| --- | --- |
| Seluruh 9 browser×viewport dapat dijalankan | **9/9**; 0 execution error |
| Focus email → password dengan Tab | **9/9** dalam skenario login |
| Horizontal overflow > 12px pada 18 halaman | **0** |
| Axe `aria-progressbar-name`, impact serious | **9/9** kondisi halaman kursus (masing-masing 1 node) |
| Axe `color-contrast`, impact serious | **16 dari 18** page scans; jumlah node berbeda per browser/layout |
| Ringkasan 9 konteks | **ISSUES_DETECTED: 9**, bukan `PASS` aksesibilitas |

**Temuan terkonfirmasi:** `aria-progressbar-name` perlu accessible name yang bermakna; `color-contrast` membutuhkan perbaikan token atau style warna yang didasarkan pada elemen temuan. Detail *rule IDs*, jumlah node dan konteks ada pada JSON artifact. Telah dibuat [Issue #40](https://github.com/Munfiatun/AI-LCMS/issues/40) sebagai pencatatan perbaikan yang perlu uji ulang.

**Status kesimpulan:** lintas-browser untuk dua halaman dan ukuran layar tersebut telah **dijalankan**, namun aksesibilitas **belum lulus** (temuan serious). Axe otomatis tidak membuktikan WCAG seluruh aplikasi; belum ada inspeksi screen reader dengan pengguna, atau penggunaan Safari fisik/iOS. Browser WebKit Linux bukan pengganti penuh Safari pada perangkat Apple.

**Bukti unduh:** artefak `r5-iso-25010-browser-load-evidence`, file `tc04_load_smoke.json`, `tc06_08_19_browser_matrix.json`, dan ringkasan MD, di [GitHub Actions #47140506469](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506469).

### 9.4 Gerbang CI dan kesimpulan presentasi

Pada commit `7b8f420e...` tercatat **lima workflow GitHub Actions berhasil dieksekusi**:
- [ISO technical evidence #47140506469](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506469) — eksekusi regresi, load probe, browser/axe *success*; **issue aksesibilitas terdeteksi di output**, bukan seluruh kriteria PASS.
- [Quality Gate #47140506470](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506470) — success.
- [MySQL Concurrency #47140506518](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506518) — success.
- [R5 Real Browser Readiness #47140506556](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506556) — success.
- [ISO Instrument Validation #47140506501](https://github.com/Munfiatun/AI-LCMS/actions/runs/47140506501) — success; **ini pengujian instrumen secara teknis**, bukan penilaian ahli atau pengguna.

**Kesimpulan yang sah untuk presentasi:** hasil pengujian Product Quality berbasis standar 2023 sudah memiliki bukti komputasional yang diperluas, termasuk skor kuis, kontrol akses, historis data, regresi, metrik p95 eksperimental, dan pemeriksaan lintas browser. **Ditemukan isu aksesibilitas yang harus diperbaiki dan diuji ulang**, sementara sejumlah karakteristik/indikator belum memiliki pengukuran yang cukup. **Belum dapat diklaim ISO/IEC 25010:2023 terpenuhi secara menyeluruh**, dan ISO/IEC 25019:2023 *Quality-in-Use* **belum diteliti empiris terhadap pengguna**. Semua temuan negatif dipertahankan, tidak diubah menjadi skor kelayakan.

**Rencana tindak lanjut:** review pembimbing atas kriteria, perbaiki Issue #40 pada branch terpisah dan retest, uji keamanan/aksesibilitas serta performa pada lingkungan representatif, lakukan audit manual bila dibutuhkan, dan putuskan apakah penelitian Quality-in-Use dengan pengguna menjadi tahap berikutnya. **Tidak ada data asli siswa dan tidak ada perubahan algoritma produksi dalam evaluasi ini.**
