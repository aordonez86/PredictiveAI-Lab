# CUSTODIA

CUSTODIA is a defensive research prototype for evaluating caution signals in
Spanish-language messages. It never contacts a sender, opens a link or decides
that a person committed fraud.

## Reproduce

    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    python -m unittest -v
    python evaluate.py
    python classify.py "Mensaje de prueba"

Open `index.html` for the dark accessible summary. The generator creates 1,000
original synthetic messages across ten scenario families. Delivery, family
impersonation and government-message families are excluded from model fitting
and used only for final evaluation. Results include PR-AUC, precision, recall,
F1 and selective accuracy at a documented abstention confidence.

Inputs passed to the CLI remain local. Basic redaction replaces URLs, email
addresses and long digit sequences before classification. The research model
can miss harmful messages and flag legitimate ones. Its output is a prompt to
verify through a separately obtained official channel.

## Evidence scope

The scenario taxonomy is informed by official preventive guidance from
[MinTIC](https://www.mintic.gov.co/portal/inicio/Sala-de-prensa/Noticias/442657:Que-el-Black-Friday-no-le-salga-caro-MinTIC-alerta-sobre-estafas-digitales),
[CAI Virtual](https://caivirtual.policia.gov.co/) and Colombia's
[CRC Resolution 8308 of 2026](https://normograma.mintic.gov.co/mintic/compilacion/docs/resolucion_crc_8308_2026.htm).
No official incident reports, private messages, phone numbers, bank details or
personal data are redistributed. The synthetic benchmark cannot establish
field effectiveness. A real pilot requires consent, a representative sample,
human review, accessibility testing and current escalation channels.
