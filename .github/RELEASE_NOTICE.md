> [!WARNING]
> **Early prototype, not secured for real use.** The lab works and its kill-switch is
> tested, but it is a development demo: DNS leaves outside the tunnel unless
> configured, keys are unencrypted on disk, one SSH key opens every machine, and it was
> never checked against a real upstream. The serial consoles are protected
> (`LAB_CONSOLE_MODE`: ssh by default, or password). Run it only on a machine you
> trust, behind your own firewall. What is and is not protected:
> [docs/lab/security.md](https://github.com/Sarverott/setternet/blob/@TAG@/docs/lab/security.md)

