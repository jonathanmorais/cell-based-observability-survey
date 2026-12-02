Vou transformar meu paper em uma Revisão Sistemática da Literatura (RSL / systematic literature review) seguindo PRISMA 2020 e usar as skills ARS deste projeto (.claude/skills) do começo ao fim. O paper final deve ser em inglês, com referências no estilo IEEE numérico.

Materiais:
- Draft atual (metodologia experimental, que será abandonada): `Network Observability for Cell-Based Architectures Measuring Istio Traffic by Ce.md`
- Estratégia de busca (rascunho) e strings: `search/SEARCH_STRATEGY.md`
- Exportações das bases (RIS) e log da busca: `search/database_exports/` (Semantic Scholar e arXiv já rodados; OpenAlex, IEEE Xplore, ACM DL e Scopus eu vou adicionar)

Tema da RSL: observabilidade de rede em arquiteturas de microsserviços com service mesh (Istio/Envoy), com foco em como a literatura mede isolamento, contenção de falhas e blast radius (arquiteturas cell-based/bulkhead) e como trata a cardinalidade da telemetria. O argumento do draft (o "cell" como dimensão de primeira classe, métricas de vazamento entre cells) passa a ser a lacuna que a revisão confirma ou refuta, e entra como agenda de pesquisa, não como contribuição experimental.

Execute nesta ordem e PARE para minha confirmação ao fim de cada etapa:

1. **Protocolo** — `sr-screener` modo `protocol`: a partir do draft e de `search/SEARCH_STRATEGY.md`, proponha as questões de pesquisa (RQs), os critérios de inclusão/exclusão com códigos ordenados, o período e o idioma, e grave `screening_protocol.md` + `screening_config.json`. Ajuste as strings se achar lacunas.
2. **Piloto** — `sr-screener` modo `pilot` em uma amostra, para calibrar os critérios.
3. **Triagem de título/resumo** — `sr-screener` modo `ta-screen` (dupla revisão cega + adjudicação), com deduplicação de todas as exportações em `search/database_exports/`.
4. **Texto completo** — `sr-screener` modo `ft-screen` nos incluídos. Diga quais PDFs eu preciso baixar e onde colocá-los.
5. **Relatório** — `sr-screener` modo `report`: contagens PRISMA 2020, diagrama, rascunho da seção de métodos e o handoff `literature_corpus`.
6. **Extração e síntese** — `deep-research` modo `systematic-review` sobre o corpus incluído: tabela de extração por RQ, avaliação de qualidade e síntese temática.
7. **Reescrita do paper** — `academic-paper` (modo `full`, usando o corpus): reestruture como RSL (Introduction, Background, Review Method, Results por RQ, Discussion/Research Agenda, Threats to Validity, Conclusion). Aproveite o texto bom do draft em Background e Discussion. Salve como novo arquivo `paper_slr.md`, sem sobrescrever o draft.
8. **Revisão simulada** — `/ars-reviewer` (modo `full`) sobre `paper_slr.md`.
9. **Revisão do texto** — `/ars-revision` incorporando os pareceres, com resposta ponto a ponto.
10. **Finalização** — `/ars-citation-check`, depois `/ars-format-convert` para LaTeX (template IEEE) e `/ars-disclosure` para a declaração de uso de IA (o venue eu informo nessa etapa).

Regras: não invente referências. Toda citação precisa vir do corpus triado ou das fontes do draft. Se uma etapa depender de algo que só eu posso fornecer (PDFs, exportações, venue), pare e peça.
