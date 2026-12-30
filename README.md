# Mimir benchmark

Programs, configurations and results of the Mimir evaluation.

- `fse27/`: results of the FSE 2027 campaign (December 2026).
- `bench/`: the programs and the scripts that run them. Needs nothing outside this repository except Docker and Perses.
- `scripts/analyze.py`: compares two configurations.

The April 2026 scripts and results behind the ICSE-NIER submission are in the history, at commit `a0f01a4`.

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

31 C, 22 Java and 9 Rust programs, 3 repeats, except `mimir_fine_zeroed` (1 repeat, without the
18 multi-file Java programs). HDD, `mimir_dag` and C-Reduce ran on C only. Of a multi-file Java
program, only the primary file is reduced. The complete reducer logs (1 GB) are not kept here.

The jar was built from the code now on the `mimir` branches of `xuhongxu96/perses` and
`xuhongxu96/perses-private`.

## Running

```shell
cd bench
./install_perses.sh
./install_clangd.sh && ./install_jdk17.sh && ./install_jdk21.sh && ./install_jdtls.sh && ./install_rust_analyzer.sh
docker/c_creduce/build_image.sh              # C-Reduce baseline
(cd perses && ./setup_overlay.sh && cd public && ./scripts/build-binaries.sh)

./run_campaign.py --output benchmark_results/main
./run_campaign.py --output benchmark_results/java_projects --java-projects --jobs 5
./run_campaign.py --output benchmark_results/mechanism --mechanism c
./run_campaign.py --output benchmark_results/mechanism_java --mechanism java
```

Rerunning a command resumes it. `--only-subjects` and `--only-configs` select a part. The large C
programs need up to 26 GB of memory each.

The scripts and programs in `bench/` come from ReductionBench at commit `3c7b9a2e8`.
