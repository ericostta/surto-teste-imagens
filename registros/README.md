# Registros oficiais do @surtodelucidez

Decisão de Eri em 08/12/2026: esta pasta é a ÚNICA fonte de verdade da numeração e do estado de todas as séries.
A memória do Claude não guarda mais contadores. As cópias de registro dentro das skills são só exemplo.
`frases/registro-series.md` e `frases/registro.md` ficam como histórico detalhado (texto, insight, notas técnicas), mas o número oficial é o daqui.

## Uma planilha por série
circulo, permissao, cartaz, citacao, bomdia, porqueimporta, cenacortada, ninguemlegenda, frases (X e Threads),
cenaboteriana, confessa, acervodouso, cenacotidiana. Séries futuras ganham a sua planilha no mesmo formato.

Colunas: `numero, data, estado, arquivo, texto, origem, observacao`
- `data`: AAAAMMDD do dia de publicação previsto.
- `arquivo`: caminho no repositório (fila/, publicadas/, arquivo/fila-vencida/). Vazio quando a publicação é manual fora da fila.
- `texto`: resumo curto (frase, manchete ou tema). O texto completo continua no registro detalhado da série.

## Estados
| Estado | Significado |
|---|---|
| RESERVADA | número reservado, arquivo na fila esperando o horário |
| PUBLICADA | arquivo apareceu em publicadas/ ou Eri confirmou a postagem manual |
| NAO_PUBLICADA | número antigo (até 08/12/2026) de edição que não saiu; fica registrado e NÃO é reaproveitado, nada é renumerado |
| VERIFICAR | situação incerta herdada da migração; Eri confirma |
| APROVADA_SEM_CONFIRMACAO | série manual aprovada por Eri sem confirmação de postagem |
| SEM_ARQUIVO | publicação manual sem arquivo no repositório (frase do X, por exemplo) |

## Regra de numeração (todas as séries, a partir de 08/12/2026)
1. Ao gerar, reservar o próximo número = maior número da planilha + 1 e gravar a linha como RESERVADA.
2. No início de cada execução da tarefa diária, rodar `python3 scripts/registros/verificar_registros.py --corrigir`: ele passa para PUBLICADA o que o n8n já moveu para publicadas/ e LIBERA o número da reserva que venceu sem publicar (a linha sai e o número volta a ser o próximo).
3. Número só com publicação (decisão de Eri, 08/12/2026): daqui para frente, edição que não sai devolve o número. Números já publicados nunca são renumerados, e os pulos antigos ficam registrados como NAO_PUBLICADA. Se uma reserva vencer quando já existe número maior depois dela, ela vira NAO_PUBLICADA e o caso vai para Eri (não se renumera nada).
4. Arquivo vencido na fila vai para arquivo/fila-vencida/ com o nome da pasta de origem como prefixo. Nada é apagado.
5. Postagem manual (feita por Eri fora da fila) é registrada assim que ela confirmar.

## Exceções conhecidas
`excecoes.csv` lista publicações que não têm número e aguardam decisão de Eri. O verificador não as acusa de novo.

## Scripts
- `scripts/registros/verificar_registros.py`: conferência diária (relata; com `--corrigir`, aplica só as transições seguras).
- `scripts/registros/migrar_registros.py`: migração única de 08/12/2026, guardada para auditoria. Não rodar de novo depois que as planilhas passarem a ser editadas diretamente.

## Postagem manual
Arte postada à mão por Eri fica em `publicadas-manual/AAAAMMDD_HHMM_serie.png` (ou sem arquivo, quando não houver) e a linha da planilha vai para PUBLICADA com a observação "postagem manual". O n8n não lê essa pasta.
