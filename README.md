# Mimir benchmark

Programs, configurations and results of the Mimir evaluation.

- `fse27/`: results of the FSE 2027 campaign (December 2026).
- `bench/`: the programs and the scripts that run them. Needs nothing outside this repository except Docker and Perses.
- `scripts/analyze.py`: compares two configurations.
- `demo/`: one small program per language, used in the walkthrough of the paper.

## Results

```shell
scripts/analyze.py --baseline perses=fse27/perses.csv --treatment fine=fse27/mimir_fine.csv
```

| Path in `fse27/` | Content |
|---|---|
| `<config>.csv` | one row per run: queries, seconds, tokens left |
| `<config>_r<repeat>/<language>/<program>/` | the reduced program |
| `config.json` | the flags of each configuration, and the checksum of the measured Perses jar |
| `language_server_requests.csv` | time, definitions and references of each language server analysis |
| `mechanism/<config>/<language>/<program>.txt.gz` | one line per query: accepted, milliseconds, compiles, why not |

31 C, 22 Java, 9 Rust and 23 Go programs, 3 repeats, except `mimir_fine_zeroed` (1 repeat, without the
18 multi-file Java programs and Go). HDD, `mimir_dag` and C-Reduce ran on C only. Of a multi-file Java
program, only the primary file is reduced. The complete reducer logs (1 GB) are not kept here.

The jar was built from the code now on the `mimir` branch of
[`xuhongxu96/perses`](https://github.com/xuhongxu96/perses/tree/mimir). Go ran later, with a jar that
adds support for `gopls`; `config.json` has both checksums.

The Go programs are regression tests of the Go compiler (`test/` at commit `371ba8d4f3f1`, license in
`bench/macrobenchmarks/go.LICENSE`). They are all the single-file tests that have at least 100 tokens,
crash one of 12 releases from 1.13 to 1.25.0, compile with another one, and still crash without
comments, which Perses drops.

## Running

```shell
cd bench
./install_perses.sh
./install_clangd.sh && ./install_jdk17.sh && ./install_jdk21.sh && ./install_jdtls.sh && ./install_rust_analyzer.sh && ./install_gopls.sh
docker/c_creduce/build_image.sh              # C-Reduce baseline
docker/go/build_image.sh                     # Go releases
(cd perses && ./scripts/build-binaries.sh)

./run_campaign.py --output benchmark_results/main
./run_campaign.py --output benchmark_results/java_projects --java-projects --jobs 5
./run_campaign.py --output benchmark_results/go --go
./run_campaign.py --output benchmark_results/mechanism --mechanism c
./run_campaign.py --output benchmark_results/mechanism_java --mechanism java
```

Rerunning a command resumes it. `--only-subjects` and `--only-configs` select a part. The large C
programs need up to 26 GB of memory each.

The scripts and programs in `bench/` come from ReductionBench at commit `3c7b9a2e8`.
