# Atribuição ao AuraDE

O Cros deriva do [AuraDE](https://github.com/Cam396/aurade), de Cam396 e
AuraDE Contributors (licença BSD-3-Clause). Todo repo com código, patches
ou receitas vindos do AuraDE carrega `LICENSE` (BSD-3, "Cros Contributors")
e `NOTICE` com o texto BSD-3 original do AuraDE na íntegra.

Regras:

- Patches herdados preservam o cabeçalho `From:`/autor original.
- Variáveis de ambiente usam o prefixo `CROS_`; D-Bus `org.cros.*`.
- Pacotes binários instalam as licenças em `/usr/share/licenses/cros*/`.
- Nenhum nome ou ícone usa marcas Google/ChromeOS/Chrome.

Verificação: `tools/check-attribution.sh` (neste repo) e `tools/brand-gate.sh`.
