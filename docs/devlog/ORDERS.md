# ORDERS: the owner's decisions

The owner's answers to `Q<n>` of [BRAINSTORM.md](BRAINSTORM.md), each under
`### Q<n>`, written below the line. Agents move them word for word into the
changelog and leave this file with its header only.

---


# Q12 

wireguard openes optional, localhost is default accessing

other than these two are open only if it depends on what we do with it from inside

# 13

every device has own name

- my PC is `setternet-H1`
- my current phone is `setternet-P19` because previous ids was assigned to old android farm to test out apps
- my oldest working laptop is `setternet-L1` and current casual thinkpad is `setternet-L5`
- 3d printer is `setternet-M1`
- paper printer is `setternet-C4`
- routers and other networking are `R`
- discs, drives and other storage units are `A`

and yes, each should be fingerprinted, receives own key to wireguard and security encryption keys etc.

TOTP and fido solutions sounds awsome, but for authentication let's wait with high level authentications, for now passwords and ssh keys are enought

but do not forget it, we will be back to it in later future

# Q14

yep, do the lean

# Q15

huh, let's use alpine linux and it will also collect all possible logs from all of that by rsyslog to deliver it out. also make it default ntp if we can do it like that. connection with that serial console is through it, every ssh reaching is through it (ssh router) and we want it to store our produced secrets

once we enter through this gateway by webapp, webapi or ssh we are authorised, but still keep test the security.