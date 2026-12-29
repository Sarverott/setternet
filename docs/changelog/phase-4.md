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
