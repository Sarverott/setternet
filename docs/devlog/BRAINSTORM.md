# BRAINSTORM: open questions

Questions for the owner, `## Q<n>. <title>`, each with a *Lean:* (what the
agent would pick). Answer in [ORDERS.md](ORDERS.md) (or in the chat).

Q1-Q7 were answered (changelog phase 1).

## Q8. What SEIAIC stands for

`src/seiaic-techlab/` holds the lab's control in Python (#32). The glossary page
`docs/glossary/seiaic-techlab.md` says what it does, but not what the name means.

*Lean:* write its expansion and its story (technomancy) into that glossary page.

## Q9. Baking the services VM's image on the host

Change `add-services-vm` bakes Podman and the users into the Debian cloud image with
`virt-customize`, so the machine boots ready, with no network. It needs `libguestfs-tools`
on the host (sudo; one more line in `task setup`). The other way, cloud-init installing
packages at first boot, needs the tunnel and the upstream's mirrors to work on the first
boot, and two builds can differ.

*Lean:* bake on the host; add `libguestfs-tools` to `task setup`.

## Q10. The corporate AI upstream

Change `add-ai-gateway` points LiteLLM at `LAB_AI_UPSTREAM_BASE_URL` with a key in
`secrets/ai-upstream.key`. Which upstream is it (an OpenAI-compatible URL? Azure? an
Ollama on the corporate side?), and which models should the lab allow?

*Lean:* until it is known, test end to end against a stub upstream (an OpenAI-compatible
echo container on the services VM); the real upstream is two settings and a key file.

## Q11. How the host reaches the services before the dev VM

`virbr-lab` gives the host no address (phase 1). Change `add-lab-ingress` adds
`seiaic-techlab ssh forward services 443` on `127.0.0.1` of the host, through the gateway,
and the member maps the names in `/etc/hosts` themselves.

*Lean:* the forward, and no host address on the lab network, until the dev VM (phase 3)
becomes the place to use the services from.
