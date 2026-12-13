# Liderar na Complexidade · Workbook digital da Turma dos GTs da VIGOV

Workbook digital da turma on-line dos Grupos de Trabalho da VIGOV (CAIXA), conduzida por Gino Terentim · Rethinking Learning.

- O site é gerado por `python3 build.py` a partir de `conteudo.json` e de `src/`, e publicado pelo GitHub Pages a partir de `docs/`.
- `python3 build.py professor` gera a versão do professor, que não entra no repositório.
- O serviço de registro e dúvidas roda no Google Apps Script (`modelo/servico/Codigo.gs`, com os campos da turma em branco); o endereço da implantação fica em `api.txt`.
- Nenhum dado de participante entra no repositório: e-mails, códigos, respostas e dúvidas ficam só na planilha privada da turma.
- Os slides em PDF de cada encontro entram em `src/materiais/` só depois do encontro.
