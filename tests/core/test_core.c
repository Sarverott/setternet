/* The core's C test (ctest, task core:test): C calls Rust, and the Rust part's version
 * (Cargo.toml) is the project's (.github/bos.json, read by CMake). */
#include <stdio.h>
#include <string.h>

#include "setternet.h"

static int failures;

#define CHECK(cond)                                                             \
	do {                                                                    \
		if (!(cond)) {                                                  \
			fprintf(stderr, "%s:%d: failed: %s\n", __FILE__, __LINE__, #cond); \
			failures++;                                             \
		}                                                               \
	} while (0)

int main(void)
{
	const char *version = setternet_core_version();
	CHECK(version != NULL);
	CHECK(strcmp(version, SETTERNET_EXPECTED_VERSION) == 0);

	char banner[64];
	int need = setternet_banner(banner, sizeof banner);
	CHECK(need > 0 && (size_t)need < sizeof banner);
	CHECK(strstr(banner, version) != NULL);

	char tiny[8];
	CHECK(setternet_banner(tiny, sizeof tiny) == need); /* truncated, as snprintf */
	CHECK(strlen(tiny) == sizeof tiny - 1);

	CHECK(setternet_console_mode("ssh") == SETTERNET_CONSOLE_SSH);
	CHECK(setternet_console_mode("") == SETTERNET_CONSOLE_SSH);
	CHECK(setternet_console_mode(" Password ") == SETTERNET_CONSOLE_PASSWORD);
	CHECK(setternet_console_mode("open") == SETTERNET_CONSOLE_UNKNOWN);
	CHECK(setternet_console_mode(NULL) == SETTERNET_CONSOLE_UNKNOWN);
	CHECK(strcmp(setternet_console_mode_name(setternet_console_mode("password")), "password") == 0);
	CHECK(strcmp(setternet_console_mode_name(42), "unknown") == 0);

	if (failures == 0)
		printf("%s: ok\n", banner);
	return failures != 0;
}
