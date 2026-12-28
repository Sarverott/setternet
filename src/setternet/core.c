/* The core of setternet, its C part: built by CMake with the Rust part (lib.rs), whose
 * functions it calls through the C ABI of setternet.h. */
#include <stdio.h>

#include "setternet.h"

int setternet_banner(char *buf, size_t size)
{
	return snprintf(buf, size, "setternet core %s (C + Rust)", setternet_core_version());
}

const char *setternet_console_mode_name(int mode)
{
	switch (mode) {
	case SETTERNET_CONSOLE_SSH:
		return "ssh";
	case SETTERNET_CONSOLE_PASSWORD:
		return "password";
	default:
		return "unknown";
	}
}
