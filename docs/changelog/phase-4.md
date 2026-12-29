# Phase 4: the services VM (milestone 1, phase 2 of ROADMAP)

The owner's words, word for word.

## 2026-12-29, the ninth order

> Yea, sure! Go ahead, make some openspec planning for phase 2

**Decision:** four OpenSpec changes, built in this order: `add-services-vm`,
`add-lab-ingress`, `add-ai-gateway`, `add-lab-git`; questions Q9-Q11 in BRAINSTORM (#68,
landed through #72).

## 2026-12-29, the tenth order

> yes, land it. also check orders

**Decision:** the plan landed in `development` (#72, v0.2.2); the answers below were
committed as written on `dev/Sarverott` and landed first (#71, v0.2.1).

## 2026-12-29, ORDERS: the answers to Q9-Q11

Word for word from ORDERS.md (committed on `dev/Sarverott`, #71):

> # Q10
>
> anthropics-compatible, openai-compatible, ollama and huggingface models compatibility please
>
> # Q11
>
> well, let's make it solid compound controlled by webservers api and with web ui to access it from outside (noVNC, xterm)
>
> additional developer and admin gate will be ssh
>
> only these two will be open ports, other are accessible by minimalistic dev or full dev machine
>
> - grab some code from that project and use it as reference with Vue instead of react and  **NO JSX** https://github.com/Sarverott/Laufeison
> - this one is also for inspiration https://github.com/Sarverott/shakespeare-gui
> - this one is inspiration for Astro that will be also nice to have here https://github.com/SilesiaMakerSpace/FRONTEND-www.sms.ngo
>
> # Q9
>
> you're right, bake on the host and add `libguestfs-tools` to `task setup`

### Q9. Baking the services VM's image on the host

**Decision:** the image is baked on the host with `virt-customize`; `libguestfs-tools`
joins `task setup` (Sett runs it, sudo). Change `add-services-vm` as planned.

**Changed while building (#83):** libguestfs runs in a container on the host instead of
`libguestfs-tools` in `task setup`: Ubuntu's kernels are 0600 and libguestfs needs to read
one, so the host way needed sudo and a looser `/boot`; the container brings its own kernel.
Still baked on the host, as decided.

### Q10. The corporate AI upstream

**Decision:** the AI gateway serves models from four kinds of upstream: OpenAI-compatible,
Anthropic-compatible, Ollama and Hugging Face, each upstream named in `.env` with its own
key file, each model listed. Clients may speak either API to the gateway (OpenAI's
`/v1/chat/completions` or Anthropic's `/v1/messages`), and `seiaic-techlab ai` speaks both.
Change `add-ai-gateway` reshaped (#73).

### Q11. How the host reaches the services

**Decision:** the lab is one compound with two gates, the only open ports: the **web gate**
(the lab's API and a web UI with terminals (xterm.js) and desktops (noVNC), in Vue without
JSX) and the **SSH gate** for developers and admins. Everything else (`ai`, `git`, the
other services) is reached from inside the lab, from a minimal or a full dev machine.
Laufeison is the reference for the UI's parts (its views and its terminal bridge, without
its local shell and file routes), shakespeare-gui for the layout of Vue components; Astro
is nice to have, later. New changes `add-web-gate` and `add-ssh-gate`; the loopback forward
of `add-lab-ingress` is dropped, since the SSH gate carries forwards for admins (#73).

## 2026-12-29, the eleventh order

> answers was delivered

**Decision:** the answers below committed as written on `dev/Sarverott` and landed first
(#76, v0.2.4), then acted on (#77).

## 2026-12-29, ORDERS: the answers to Q12-Q15

Word for word from ORDERS.md (committed on `dev/Sarverott`, #76):

> # Q12
>
> wireguard openes optional, localhost is default accessing
>
> other than these two are open only if it depends on what we do with it from inside
>
> # 13
>
> every device has own name
>
> - my PC is `setternet-H1`
> - my current phone is `setternet-P19` because previous ids was assigned to old android farm to test out apps
> - my oldest working laptop is `setternet-L1` and current casual thinkpad is `setternet-L5`
> - 3d printer is `setternet-M1`
> - paper printer is `setternet-C4`
> - routers and other networking are `R`
> - discs, drives and other storage units are `A`
>
> and yes, each should be fingerprinted, receives own key to wireguard and security encryption keys etc.
>
> TOTP and fido solutions sounds awsome, but for authentication let's wait with high level authentications, for now passwords and ssh keys are enought
>
> but do not forget it, we will be back to it in later future
>
> # Q14
>
> yep, do the lean
>
> # Q15
>
> huh, let's use alpine linux and it will also collect all possible logs from all of that by rsyslog to deliver it out. also make it default ntp if we can do it like that. connection with that serial console is through it, every ssh reaching is through it (ssh router) and we want it to store our produced secrets
>
> once we enter through this gateway by webapp, webapi or ssh we are authorised, but still keep test the security.

### Q12. Where the gates listen

**Decision:** the gates listen on `127.0.0.1` of the host by default; the host's WireGuard
address is an option a member turns on (`LAB_GATE_WIREGUARD=1`). Any other port is opened
only when work inside the lab needs it, by the change that needs it.

### Q13. How the gates know it is you

**Decision:** every device has its own name, `setternet-<kind><number>`: `H` a PC or host,
`P` a phone, `L` a laptop, `M` a maker machine (the 3D printer), `C` a paper printer, `R`
routers and other networking, `A` discs, drives and other storage. Every device is
fingerprinted and gets its own keys: a WireGuard key pair and a device certificate (change
`add-device-registry`). For now the web gate asks for the device's certificate and a
password, the SSH gate for SSH keys. TOTP and FIDO wait, and are kept in TODO under *Later*
so they are not forgotten.

### Q14. An Ollama on the host for the lab

**Decision:** as leaned: one rule on the gateway from the services VM to the host's Ollama,
behind `LAB_AI_HOST_OLLAMA=0` (off) by default, as change `add-host-ollama`.

### Q15. The minimal dev machine

**Decision:** an Alpine Linux machine, `lab-bastion`, is the minimal dev machine and the
lab's entry: every SSH passes through it (the SSH router), the web gate (UI and API) and the
SSH gate run on it, the serial consoles are reached through it, rsyslog collects the logs of
every machine and delivers them out, it is the lab's NTP server, and it keeps the secrets
the lab produces. Who enters through it by the web app, the web API or SSH is authorised
inside; red-team tests keep checking it. Change `add-bastion`; the gates' changes move onto it.

**Changed while building (#86):** the host reaches the bastion directly on its own network,
`virbr-ctl`, so the gateway is no jump any more; it stays reachable from the host as the way
in when the bastion is down. The bastion takes SSH from the host only. Its consoles are opened
with a small `lab-console` script until `seiaic-techlab` comes to the bastion with the gates.
doas, Alpine's own, replaces sudo there. The host needs rules of its own for `virbr-ctl`
(`task setup:firewall`, sudo): without them the host answered for the consoles' address on
every network. Forwarding the logs over TLS waits for the lab CA (TODO, *Later*).
