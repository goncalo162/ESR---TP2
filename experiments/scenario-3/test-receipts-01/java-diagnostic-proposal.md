# Proposta separada de diagnóstico Java para V-027

Os carimbos do coletor não distinguem revogação por lease, troca de
caminho ou processamento de retirada. Se o diagnóstico técnico
prosseguir, a proposta é recolher dois grupos de eventos num JAR
diagnóstico, sujeito a autorização própria:

- Em `RoutingService.java`, no commit da autorização ou retirada de
  um filho, registar motivo, UUID, época, Session, requestId quando
  disponível, subscrição, revisão e prazo do lease. Para C3.2, a
  coincidência das duas autorizações seria ligada às chaves e aos
  tuplos captados em R2→C3 e R3→C3.
- Em `ClientRuntime.java`, na substituição ou revogação da
  autorização, registar motivo observado no ponto que decide a
  transição, UUID, época, consumidor, Session, revisão anterior e
  subsequente. Para C3.4, cruzar a transição de C4 com a confirmação
  de encaminhamento e as retiradas já observáveis.

Os eventos seriam limitados às transições e aos nós/streams do ensaio,
com instante captado no ponto de decisão. O JAR normal aprovado
continuaria a ser usado para V-027. A proposta não foi aplicada.
