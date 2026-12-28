# The core

The part of setternet written in C and Rust, in `src/setternet/`: one static library with a C ABI that every other language of the project can call. CMake builds it from the root, running cargo for the Rust part.

**Related:** [seiaic-techlab](seiaic-techlab.md)

**Where:** src/setternet/; CMakeLists.txt; Cargo.toml; docs/code/layout.md
