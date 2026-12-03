---
bolt: "036-overlay"
adr: "ADR-037"
created: "2026-12-03T12:08:23Z"
status: "accepted"
replaces_parts_proposed: ["ADR-034", "ADR-035"]
---
# ADR-037 — Aprendizagem após perda confirmada de redundância

**Proposta para aprovação própria.** Não está incorporada como aceite no ADD;
não satisfaz G-EXTRA-ADR por si só. Model/Q-C-61/62 e Design aprovados não
equivalem a aprovação desta revisão temporal ou das resoluções Q-C-63/64.

## Contexto e drivers

REQ-025/IMP-036 adiam a aquisição de candidatos novos até uma perda corrente
reduzir o grau direto ACTIVE de≥2 para1. O isolamento continua o gatilho da
reparação. As ADR-034/035 e evidências históricas descrevem aprendizagem
anterior às falhas; a substituição necessária é limitada a esse momento.
As APIs reais e o delta estão documentados em [A01–A08](adr-review.md).

## Decisão proposta

1. Aplicar o contexto local de perda no mesmo owner do gestor. Inclui perdas
   correntes confirmadas/NODE_LEAVE remoto, exclui shutdown local, suspeita,
   tentativa nunca ativa e callbacks de sessão antiga. Up0→1 não abre contexto.
2. Autorizar consultas novas e refresh só enquanto a sessão sobrevivente exata
   for a única ACTIVE. Capturar contexto, SourceKey/requestId e início efetivo
   pós-perda na query. Respostas antigas não ganham autorização retroativa.
3. Fechar a janela em redundância, isolamento, substituição da Session ou
   shutdown. Conservar Peer/watermark e provas já aceites até TTL original;
   não usar up/retire/close como cancelamento de política. Responder a QUERY
   continua independente de poder aprender e anuncia só adjacências diretas.
4. Preservar query2 s, TTL 60 s desde início, refresh 5 s, saída 250 ms,
   entrada 1 s/sessão, falha 30 s, cache 128×4, quotas 2+2/tickets 4 e FIFO comum.
   Não reiniciar geração, backoff ou quota por janela; não libertar recurso físico
   por cancelamento lógico. Reusar tick/recovery/lifecycle existentes.
5. Reusar a prova original de RepairAttempt e OverlayRecovery.eligible. Acrescentar
   no gestor a guarda ausente após DNS e imediatamente antes da admissão de
   connect, só para finalidade reparadora. Preservar guardas HELLO/ACTIVE,
   contexto vencedor, orçamento 10 s limitado pelo TTL e reconexão configurada.
6. **Q-C-63, recomendação ainda por aprovar:** validar snapshot completo antes
   de processar os filtros herdados da cache; manter watermark de snapshot
   validamente aceito mesmo se nenhum candidato passa os filtros. Não exigir
   transação de claims nem alterar CandidateCache.accept void.
7. **Q-C-64, recomendação ainda por aprovar:** acrescentar evento local limitado
   DiscoveryAccepted, nos mesmos dois ficheiros, para provar a aceitação e os
   alvos AVAILABLE entre mortes nas JVMs App reais. API aditiva e imutável,
   sem mensagem/CLI/fila/thread nova; generic Observer/Console atuais.
   Apresentam-se também três testes adicionais diretamente afetados em A08;
   não se alteram sem resolução e autorização de Implement.

## Substituição parcial proposta

| Referência histórica | Delta apenas para IMP-036 | Preservado |
| --- | --- | --- |
| ADR-034 e contrato IMP-034 de aprendizagem saudável/prévia | Admissão de consultas/snapshots de aprendizagem condicionada a perda elegível e contexto corrente | Descoberta obrigatória, responder saudável, identidade/conteúdo, TCP v2, cache/TTL, quotas, FIFO e ciclo de vida. |
| Contexto/driver de ADR-035 «candidatos aprendidos antes das falhas» | Aprender após primeira perda elegível e antes da perda do último sobrevivente | Q-C-20, isolamento local, origem unilateral, REPAIR_HELLO20/HELLO_OK6, mesmo TCP, sem reciprocidade, desempate e preservação de ACTIVE. |
| Critérios temporais dos ensaios V-033/V-034 e consumidores | Preparar aprendizagem entre perdas e provar o iniciador local; assimetria não exige cache recíproca | Validações originais, D07e, limites, sessão saudável, limpeza, prazos, codecs/fixtures e resultados históricos. |

Não reescrever os relatórios aceites antigos nem os negativos. O fecho de
PHASE-02/PHASE-05 mantém o âmbito histórico entregue. A correção futura será
um novo resultado, não uma afirmação de que o comportamento novo já existia.

## Alternativas e razões

- Continuar a aprender saudável/pré-perda: contraria o novo limiar aprovado.
- Uma consulta por perda: substituída pela recomendação Q-C-62 já aprovada,
  que mantém refresh limitado na mesma janela.
- Recriar Peer/Session para gerir janela: reseta watermark e retira fonte/cache,
  contrariando identidade/TTL. Não é um cancelamento local correto.
- Alterar CandidateCache para transação estrita: amplia produção e semântica
  sem necessidade do objetivo; alternativa de Q-C-63, não recomendada.
- Nova CLI/App, transporte, proxy ou serviço de estado: desnecessário se for
  aprovada a observação local limitada proposta em Q-C-64.
- Inferir aprendizagem por vídeo, sleep ou aresta final: não prova o alvo
  disponível, a consulta posterior à perda ou o iniciador; não serve de evidência.

## Consequências e validação futura

Menos aprendizagem saudável; mais dependência de uma resposta válida entre
mortes. Quotas, cooldown ou perda da adjacência ao alvo podem impedir esse
intervalo: produzir isolamento explícito em vez de fabricar sucesso/consultar
bootstrap. O TTL continua a limitar alcance temporal, não a garantir alcance IP.

A observação Q-C-64 deve limitar e copiar IDs, publicar depois do commit e
distinguir lista vazia de alvo efetivamente aprendido. Falha de Observer conserva
o tratamento fatal herdado. Falta de evidência no log não se converte em verde.

V-035/D01–D24, V-033/V-034 e consumidores pertinentes, regressão Java21,
manual humano com mortes reais antes de aprovar Test, revisão final e integração
continuam futuros. JAR/79 hashes foram apenas conferidos/javap nesta revisão;
nenhum teste Java foi executado. R17 e recusa original sem causa exata estabelecida.
Sem Implement, fecho, commits, push ou início de outro IMP.

## Aprovação própria — 2026-12-03T12:21:17Z

Utilizador aprovou ADR-037/A01–A08 e recomendações Q-C-63/64; apenas Implement.
As propostas acima preservam a preparação histórica. Contrato e oito caminhos
Java serão formalizados no ADD/Design/docs07 antes de qualquer alteração Java.
Manual humano, revisão final e integração continuam obrigatórios; sem Test/fecho/commits/push.
