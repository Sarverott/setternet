# rebase it all - `2026-10-15 22:48`

postanowiłem wywalić wszystko i przekminić to raz jeszcze. rozważyłem rust i definitywnie go odrzucam - puki co wciąż wolę C i cmake niż rust i cargo. 

### założenia wstępne - draft preoperacyjny, brainstorm stage not todo yet

- warstwowanie implementacyjne
    - core 
        - w C jak można i w rust jeśli będzie to gdzieś wymagane
        - bibliotekuje podstawowe funkcje 
        - ma kolekcje z uniwersalną strukturyzacją
        - robi kryptografie, weryfikacje, bazę dla dalszych warstw
        - oblicza, przetwarza, przygotowuje i transformuje
    - nodeclient 
        - w js/ts i czasem z rust przy niekturych bibliotekach
        - robi za zarządce lokalnym dockerem i composami
        - zarządza łącznością i tunelami
        - klastruje wątki w rdzeniach procesora
        - operacje w shellu, ssh i ustanawia tunele
        - o weryfikacje prosi towerhost
        - łączy komputerowy hardware z sieciowym software
    - towerhost 
        - w pythonie management serwerem i w go kody specialistyczne
        - jest nodem i weryfikatorem dla sieci registerskich łącznych z  apokaliptium, priorytetyzuje tą która nosi jego configi
        - jest cyfrowym zonem federacyjnym
        - zawiera rekordy torzsamościowe userów którzy się rejestrowali w nodeclient podległym temu towerowi
       
        - z nim też łączą się gatewaye którym deleguje masywne bazy danych, backupowanie, webhooking etc.

    - gateway na ten moment to php, ma obsłużyć api i ewentualnie robić za proxy



- obsługa ważnych funkcjonalności 
    - tor
    - traefik
    - torrent
    - ftp
    - smtp
    - pop3
    - imap
    - s3 drive
    - dnsmasq
    - wireguard
    - ldap
    - ssh
    - nats.io
    - serialport
    - cosmos sdk
    - openai api (włącznie z proxy liteLLM)
    - rsyslog
    - rstp
    - webhooki
    - bazy danych: postgres, redis, mysql, mariadb, graphql, mongodb
    - web apis
    - mounting FSów
    - ipfs + ipns
    - git
    - gitea
    - sieć matrix
    - saml i sso
    - FIDO i YubiKey
    - oauth
    - arweave
    - evm
    - solana
    - cosmwasm
    - web3 i dapps
    - python adb
    - thorchain
    - multiversx
    - opentimestamps
    - ntp
    - totp
    - 


look at this dir and the repo here Joker, check that one "/home/sarverott/__WORKSHOP/forge/sarverott/github-repos/Sarverott" and as you originated from codex read also about BOS in here "/home/sarverott/__WORKSHOP/forge/blacksmith-organization-system/bos-skillset" and here "https://github.com/Sarverott/gitrecon" then tell me what do you think we should do at this state of project?