# Demonstration of Mimir

```shell
docker load --input mimir-demo.tar.gz
docker run --rm -it mimir-demo
./compare.sh c        # or java, rust, go, gcc-71626
```

`compare.sh` reduces a program with Perses alone and with Mimir, and prints the number of queries,
the time and the final size. `results/<program>/<perses or mimir>/` then holds the reduced program,
the log, and every candidate in `progress.txt`. The number of queries can differ by one or two
between runs. The image needs no network access.

`c`, `java`, `rust` and `go` contain the same small program. `gcc-71626` is a program that crashes
GCC 4.9.0 ([bug 71626](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=71626)).

To watch a reduction in the browser, start the container with `--network host`, pass
`--enable-web-ui true` to `compare.sh`, and open <http://127.0.0.1:9000>.

## Software in the image

| Software | License | Source |
|---|---|---|
| Perses with Mimir | GPL-3.0 | <https://github.com/xuhongxu96/perses/tree/mimir> |
| GCC 4.9.0 | GPL-3.0 with GCC Runtime Library Exception | <https://ftp.gnu.org/gnu/gcc/gcc-4.9.0/> |
| clangd 18.1.3 | Apache-2.0 with LLVM exceptions | <https://github.com/clangd/clangd> |
| Eclipse JDT LS 1.33.0 | EPL-2.0 | <https://github.com/eclipse-jdtls/eclipse.jdt.ls> |
| rust-analyzer 2026-12-21, Rust 1.75.0 | MIT or Apache-2.0 | <https://github.com/rust-lang> |
| gopls 0.25.0, Go 1.27.5 | BSD-3-Clause | <https://go.googlesource.com> |

The rest comes from the Ubuntu 22.04 packages. The image is built by `demo/build_image.sh` in
<https://github.com/xuhongxu96/mimir-benchmark>.
