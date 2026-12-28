/* The core of setternet: one header for its C part (core.c) and its Rust part (lib.rs),
 * which exports these functions through a C ABI. Link with libsetternet_core.a, which
 * CMakeLists.txt builds with the Rust static library. */
#ifndef SETTERNET_H
#define SETTERNET_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* the modes of the lab's serial consoles (LAB_CONSOLE_MODE) */
enum setternet_console_mode {
	SETTERNET_CONSOLE_UNKNOWN = -1,
	SETTERNET_CONSOLE_SSH = 0,
	SETTERNET_CONSOLE_PASSWORD = 1,
};

/* --- Rust (src/setternet/lib.rs) --- */

/* the core's version, a static string (do not free) */
const char *setternet_core_version(void);
/* a mode's name to its value; NULL or unknown names give SETTERNET_CONSOLE_UNKNOWN */
int setternet_console_mode(const char *name);

/* --- C (src/setternet/core.c) --- */

/* "setternet core <version> (C + Rust)" into buf; the length it needs, as snprintf */
int setternet_banner(char *buf, size_t size);
/* a mode's value to its name, a static string ("unknown" for anything else) */
const char *setternet_console_mode_name(int mode);

#ifdef __cplusplus
}
#endif

#endif /* SETTERNET_H */
