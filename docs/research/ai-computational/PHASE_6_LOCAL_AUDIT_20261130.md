# Phase 6 — independent audit of local run 20261130-010457

Local execution 2026-11-30 WIB (start UTC 2026-11-29T18:08:06Z). Original user ZIP SHA-256: 0d97641e0be2c024e2408daa39ecb8d242218fe3cc01f2e6c974fa7c6244181f. Instrument commit eeca629f7b8b8e901b837b681452c0ba8447df1e; baseline 8d99545be7039e97cc3778b356276efe4f5f1281. Original archive transfer is pending; audit completed on uploaded bytes, not a new run. The expected archive is research/ai_computational/results/phase6/local-20261130-010457/20261130-010457.zip.

Independent Python audit checked ZIP CRC, 85 files, four main checksums, 26 individual batch CSV SHA-256 values, 26 unique PIDs, archived Phase 3 replay source hash f2176359a9872d229d31bece46fc03481b9a16123858bc3d80f0af34758f1cc7, D4 dataset hash 4aa742f75ef5ee764d53f782fb83b35f0775e882beb8dda860f142b2c29a79b5 from source manifest, per-batch profile order and alternating positions, raw aggregation identity, 26,520 unique observation keys, 20,000 measured + 6,000 warmup + 520 process prewarm, actual algorithm versions/config and fixture hashes, decisions/target/reason/fuzzy centroid/selected output/fired rule IDs against D4 archived observations, 0 errors and 0 mismatches, all 26 batch statistics and both pooled summaries recomputed. No fresh engine re-execution or independent thermal validation. Execution gate PASS.

MacBookPro18,3 Apple M1 Pro, 8 logical CPUs, 16 GiB RAM, macOS 26.6.2 arm64, PHP 8.4.28, Laravel 13.31.0, SQLite 3.54.1, Python 3.11.18, CLI OPcache 0, JIT disabled, Xdebug absent. AC and low power off before/after; one-minute load averages 2.68 and 3.21. No continuous load/thermal record or explicit idle attestation. This is a local protocol run with documented power state, not proof of exclusive CPU. Keep extremes, avoid p-values and platform-independent claims.

| Metric | Rule-Based | Fuzzy |
|---|---:|---:|
| Measured calls | 10000 | 10000 |
| Mean ms | 1.0886941921 | 1.361258103 |
| Median ms | 1.0829795 | 1.351417 |
| Sample SD ms | 0.4096915452 | 0.5329167413 |
| IQR ms | 0.134104 | 0.1854475 |
| P95 ms | 1.4133771 | 1.67922885 |
| Min ms | 0.705083 | 1.019458 |
| Max ms | 25.861459 | 51.097083 |
| Calls/engine-second | 918.5315833 | 734.6145436 |
| Peak allocated bytes | 52953088 | 52953088 |
| Peak used bytes | 52377096 | 52470728 |

Fuzzy mean overhead 25.035856%; throughput 20.022941% lower; Rule-Based lower median in all 10 paired measured rounds. Timing includes decide() registry and DB queries, not setup or rollback; allocator memory includes whole PHP process. Shared CI remains preliminary and separate; different CPU, OS and SQLite. No pedagogical claims. No changes to production source/config, main/R5/R6 or merge.

Original data checksums:
- benchmark_results.csv d6bbc6150605b466c03285571f6c60f1d7d47cf15af96076af7e35413971b3d2
- benchmark_batch_metrics.csv cd77bf830979b7989d787edcb9aecc0f91ba361c99261847d136fda550af9751
- batch_manifests.json 5f30aaeed352c7d8ca9d996b57adc8234eca4e4bdfd6a7ce7aa486bb7f763d72
- environment.json c5f453eb13edb0a9f12695a8ee5225084ba7418d4c8278eb3566dd2d3b5ba6a9
