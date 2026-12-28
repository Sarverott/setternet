//! The core of setternet, its Rust part: what the C part (and later every other language
//! of the project) calls through a C ABI, declared in `include/setternet.h`.
//!
//! Nothing here may panic across the boundary: functions take raw pointers from C, check
//! them, and answer with plain values.

use std::ffi::{CStr, c_char, c_int};

/// The version, the same as every other file of the project (`.github/bos.json`).
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

const VERSION_C: &CStr = match CStr::from_bytes_with_nul(concat!(env!("CARGO_PKG_VERSION"), "\0").as_bytes()) {
    Ok(v) => v,
    Err(_) => panic!("the version holds a NUL byte"),
};

/// The core's version, a static NUL-terminated string (never freed).
#[unsafe(no_mangle)]
pub extern "C" fn setternet_core_version() -> *const c_char {
    VERSION_C.as_ptr()
}

/// The modes of the lab's serial consoles (LAB_CONSOLE_MODE, #33), as the core knows them.
#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ConsoleMode {
    Unknown = -1,
    Ssh = 0,
    Password = 1,
}

/// A mode's name to its value, in Rust: blanks around it and case do not matter; empty is ssh.
pub fn console_mode(name: &str) -> ConsoleMode {
    match name.trim().to_ascii_lowercase().as_str() {
        "" | "ssh" => ConsoleMode::Ssh,
        "password" => ConsoleMode::Password,
        _ => ConsoleMode::Unknown,
    }
}

/// A mode's name to its value, for C: NULL or not UTF-8 is Unknown (-1).
///
/// # Safety
/// `name` is NULL or points to a NUL-terminated string that stays valid for the call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn setternet_console_mode(name: *const c_char) -> c_int {
    if name.is_null() {
        return ConsoleMode::Unknown as c_int;
    }
    // SAFETY: not NULL, and NUL-terminated by the caller's promise
    match unsafe { CStr::from_ptr(name) }.to_str() {
        Ok(text) => console_mode(text) as c_int,
        Err(_) => ConsoleMode::Unknown as c_int,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn version_is_major_minor_patch() {
        assert_eq!(VERSION.split('.').filter(|n| n.parse::<u32>().is_ok()).count(), 3);
        let c = unsafe { CStr::from_ptr(setternet_core_version()) };
        assert_eq!(c.to_str().unwrap(), VERSION);
    }

    #[test]
    fn console_modes() {
        assert_eq!(console_mode(""), ConsoleMode::Ssh);
        assert_eq!(console_mode(" SSH "), ConsoleMode::Ssh);
        assert_eq!(console_mode("Password"), ConsoleMode::Password);
        assert_eq!(console_mode("open"), ConsoleMode::Unknown);
        assert_eq!(unsafe { setternet_console_mode(std::ptr::null()) }, -1);
        assert_eq!(unsafe { setternet_console_mode(c"password".as_ptr()) }, 1);
    }
}
