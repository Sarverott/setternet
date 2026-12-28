# The core of setternet: its C part (src/setternet/*.c) and its Rust part (src/setternet/*.rs,
# built by cargo from Cargo.toml), linked into one static library, libsetternet_core.a.
#
#   cmake -S . -B build && cmake --build build && ctest --test-dir build   (task core:test)
#
# The version is read from .github/bos.json (versioning.numbers), the project's one source;
# the C test checks that the Rust part (Cargo.toml) says the same.
cmake_minimum_required(VERSION 3.25)

file(READ "${CMAKE_CURRENT_SOURCE_DIR}/.github/bos.json" BOS_JSON)
string(JSON V_MAJOR GET "${BOS_JSON}" versioning numbers 0)
string(JSON V_MINOR GET "${BOS_JSON}" versioning numbers 1)
string(JSON V_PATCH GET "${BOS_JSON}" versioning numbers 2)
project(setternet VERSION ${V_MAJOR}.${V_MINOR}.${V_PATCH} LANGUAGES C)
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS .github/bos.json)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

# --- the Rust part: cargo builds it into the build tree --------------------------------
find_program(CARGO cargo REQUIRED)
set(CORE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/src/setternet")
set(CARGO_TARGET_DIR "${CMAKE_CURRENT_BINARY_DIR}/cargo")
set(RUST_LIB "${CARGO_TARGET_DIR}/release/${CMAKE_STATIC_LIBRARY_PREFIX}setternet${CMAKE_STATIC_LIBRARY_SUFFIX}")
file(GLOB RUST_SOURCES CONFIGURE_DEPENDS "${CORE_DIR}/*.rs")

add_custom_command(
  OUTPUT "${RUST_LIB}"
  COMMAND "${CARGO}" build --release --lib --manifest-path "${CMAKE_CURRENT_SOURCE_DIR}/Cargo.toml"
          --target-dir "${CARGO_TARGET_DIR}"
  DEPENDS ${RUST_SOURCES} "${CMAKE_CURRENT_SOURCE_DIR}/Cargo.toml"
  COMMENT "cargo: the Rust part of the core"
  VERBATIM)
add_custom_target(setternet_rust DEPENDS "${RUST_LIB}")

add_library(setternet_rust_static STATIC IMPORTED GLOBAL)
set_target_properties(setternet_rust_static PROPERTIES IMPORTED_LOCATION "${RUST_LIB}")
add_dependencies(setternet_rust_static setternet_rust)
# what Rust's standard library needs from the system (cargo rustc -- --print native-static-libs)
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  target_link_libraries(setternet_rust_static INTERFACE gcc_s util rt pthread m dl c)
endif()

# --- the C part, and the core as one library ------------------------------------------
file(GLOB C_SOURCES CONFIGURE_DEPENDS "${CORE_DIR}/*.c")
add_library(setternet_core STATIC ${C_SOURCES})
target_include_directories(setternet_core PUBLIC "${CORE_DIR}/include")
target_compile_options(setternet_core PRIVATE -Wall -Wextra -Wpedantic -Werror)
target_link_libraries(setternet_core PUBLIC setternet_rust_static)

# --- tests ------------------------------------------------------------------------------
include(CTest)
if(BUILD_TESTING)
  add_executable(test_core tests/core/test_core.c)
  target_compile_options(test_core PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_definitions(test_core PRIVATE SETTERNET_EXPECTED_VERSION="${PROJECT_VERSION}")
  target_link_libraries(test_core PRIVATE setternet_core)
  add_test(NAME core COMMAND test_core)
endif()
