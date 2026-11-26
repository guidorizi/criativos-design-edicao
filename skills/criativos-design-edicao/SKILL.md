---
name: criativos-design-edicao
description: Produção e revisão de criativos para anúncios e Instagram com padrão profissional de agência. Abrange peças estáticas (stories, feed e quadrado), edição de vídeo com fala (cortes, gancho de abertura, legenda dinâmica palavra por palavra e chamada final), vídeo de produto, motion graphics e composição em camadas (profundidade, recorte e rastreamento). Utilize sempre que houver pedido de criativo, arte, banner, post, Reels, legenda dinâmica, decupagem, motion de oferta, campanha sazonal, ajuste de versão ou definição de padrão visual para um novo cliente, ainda que a palavra "design" não seja mencionada.
---

# Criativos: design e edição

Esta skill orienta a produção de peças publicitárias para redes sociais com qualidade de agência. Ela reúne fundamentos de design, procedimentos de edição testados, critérios de aprovação recorrentes e ferramentas de apoio.

A experiência indica que a maioria das reprovações não decorre de falhas técnicas, mas de quatro causas: desvio da identidade do cliente, afastamento da referência fornecida, excesso de elementos e ausência de verificação antes da entrega. O processo descrito a seguir existe para evitá-las.

## 1. Preparação

1. **Diretrizes de estilo.** Procure `DIRETRIZES.md` (ou um guia de estilo equivalente) na pasta de trabalho. Na ausência, copie `assets/modelos/diretrizes-de-estilo.md` para a pasta e siga-o. As diretrizes devem ser atualizadas a cada correção aprovada.
2. **Identidade do cliente.** Reúna logotipo, cores (com código exato), tipografia, tom de comunicação, tipo de fotografia, oferta e formatos de entrega. Utilize `assets/modelos/briefing.md` como roteiro. Registre o resultado em `clientes/<nome>/identidade.md`.
3. **Referências.** Identifique o que deve ser reproduzido de cada referência (tipografia, cor, ritmo, legenda, composição) e o que deve ser ignorado. Uma referência fornecida pelo próprio cliente prevalece sobre qualquer proposta original.
4. **Informações comerciais.** Preço, cupom, prazo, parcelamento, frete, estoque, números e depoimentos nunca devem ser inferidos. Utilize apenas o que consta do material recebido ou do site do cliente e relacione os pontos pendentes de confirmação.

Quando uma suposição afetar a identidade da peça (cor, tipografia ou tom), confirme antes de produzir. Nos demais casos, apresente o resumo da identidade junto com a primeira rodada de testes.

**Hierarquia de decisão em caso de conflito:** identidade do cliente → referência do pedido → correções já aprovadas → diretrizes de estilo → esta skill.

## 2. Método de trabalho

- **Testar antes de produzir.** Estáticos: apresente as opções apenas no formato de feed. Vídeo: apresente o roteiro (trecho da fala, elementos em tela e duração) ou quadros-chave. Motion: um quadro de cada cena. Os demais formatos são produzidos somente após a aprovação.
- **Opções distintas.** Cada opção deve representar uma ideia de composição diferente, mantendo tipografia, cores, oferta e chamada para ação.
- **Rodadas de ajuste delimitadas.** Converta cada feedback em uma lista com quatro campos: o que se mantém, o que muda, onde e em que medida. Altere exclusivamente esses pontos.
- **Produção por código.** Estáticos em HTML/CSS renderizados pelo Chrome; vídeo e motion em Remotion ou HyperFrames; corte e áudio em FFmpeg. O código é mantido no projeto, e não em pastas temporárias, para que cada ajuste seja preciso e reproduzível.
- **Versionamento.** `cliente - campanha - N - formato LARGURAxALTURA - vN.png` e `AAAA-MM-DD_cliente-peca_vN.mp4`. Versões já apresentadas não são sobrescritas; versões obsoletas são identificadas como tal.

## 3. Princípios essenciais

O detalhamento e os valores de referência constam dos documentos da seção 4.

1. **Hierarquia:** assunto, oferta, produto, preço e chamada para ação, nessa ordem. Apenas um elemento domina a composição; apenas um botão.
2. **Contraste:** produto em cor oposta ao fundo; texto claro sobre fundo escuro ou o inverso; contraste mínimo de 4,5:1 em texto pequeno e 3:1 em títulos.
3. **Margens e áreas seguras:** stories com texto entre y 270 e 1500 e margem lateral de 80 px; feed com margem de 90 px; quadrado com margem de 100 px. Margens iguais nos quatro lados.
4. **Texto em bloco:** linhas com a mesma largura, entrelinha reduzida e espaçamento entre letras negativo. Nenhuma palavra isolada.
5. **Tipografia:** no máximo duas famílias; poucos tamanhos; numerais sempre em fonte legível.
6. **Fotografia:** pessoas inteiras no quadro, produto nítido, cor fiel ao original, recorte sem halo.
7. **Estrutura de vídeo com fala:** todo vídeo abre com um gancho chamativo e termina com uma chamada para ação. O gancho é a primeira frase de efeito inteira, construída palavra por palavra no ritmo da fala, com a palavra-chave em degradê e brilho; a chamada final é coerente com o que a pessoa disse e fica 1 a 2 s na tela.
8. **Corte de fala:** o vídeo começa na primeira sílaba; toda pausa e todo trecho com som sem fala são cortados, guiados pela transcrição, com bordas ajustadas pela energia para preservar consoantes.
9. **Legenda em anúncio vertical:** logo abaixo do centro, em bloco justificado, palavra-chave entre 70 e 98 px; cada palavra entra quando é dita.
10. **Motion:** um elemento sai antes de outro entrar; entradas desaceleram.
11. **Sobriedade:** o destaque (degradê, brilho) é reservado à palavra-chave do gancho, ao preço e ao botão final; o restante se resolve com hierarquia e contraste.

## 4. Documentação de referência

Consulte apenas o documento pertinente à tarefa.

| Documento | Conteúdo |
|---|---|
| `references/fluxo-de-trabalho.md` | Estrutura de pastas, novo cliente, leitura de referências, rodadas de ajuste, interpretação de feedback |
| `references/fundamentos-de-design.md` | Hierarquia, contraste, margens, tipografia, cor, fotografia, consistência e variação |
| `references/estaticos.md` | Produção em HTML/CSS, formatos, camadas, recortes e entrega |
| `references/edicao-de-video.md` | Estrutura obrigatória (gancho, corpo, chamada final), corte, legenda dinâmica, vídeo de produto, imagem, LUTs, áudio e entrega |
| `references/motion.md` | Motion de oferta, chamada fixa sobre vídeo, arte estática animada, motion institucional |
| `references/camadas.md` | Mapa de profundidade, segmentação e rastreamento: texto atrás da pessoa, parallax, desfoque seletivo |
| `references/controle-de-qualidade.md` | Lista de verificação obrigatória antes de cada entrega |

## 5. Ferramentas

Todas as ferramentas aceitam `--help`.

| Ferramenta | Função |
|---|---|
| `scripts/cortes.py` | Remove pausas e trechos sem fala (com `--palavras`, guiado pela transcrição), preservando consoantes; informa as emendas |
| `scripts/montagem.py` | Alterna o enquadramento nas emendas e compõe gancho, legenda palavra por palavra e chamada final a partir de um roteiro JSON |
| `scripts/verificar_fala.py` | Aponta silêncio no início, pausas restantes e final longo demais |
| `scripts/shot.sh` | Renderiza HTML em PNG no tamanho exato |
| `scripts/medir.py` | Mede margens reais, sobreposições e desalinhamentos em peças HTML |
| `scripts/folha.sh` | Gera folha de quadros para revisão de vídeo |
| `scripts/loudness.sh` | Normaliza o áudio para −14 LUFS e −1,5 dBTP |
| `scripts/camadas/` | Profundidade, recorte em vídeo, texto atrás da pessoa e parallax (ambiente PyTorch separado) |

**Dependências:** Python 3.9 ou superior, FFmpeg e Google Chrome. Whisper para transcrição. `montagem.py` e as ferramentas de camadas usam pillow, numpy e opencv-python (ambiente de `scripts/camadas/requisitos.txt`). Remotion ou HyperFrames para motion.

## 6. Entrega

Antes de qualquer envio, execute `references/controle-de-qualidade.md`. A mensagem de entrega contém: os arquivos, as alterações em relação à versão anterior e uma relação objetiva do que depende de confirmação ou não pôde ser verificado. Como o áudio não pode ser ouvido pelo assistente, indique os trechos que devem ser conferidos por audição.

## 7. Registro de aprendizado

Correções e aprovações que se aplicam a outras peças devem ser registradas em `DIRETRIZES.md`, com data, regra e justificativa. Padrões específicos de um cliente são registrados em `clientes/<nome>/padrao.md`. A peça seguinte do mesmo cliente parte desse padrão.
