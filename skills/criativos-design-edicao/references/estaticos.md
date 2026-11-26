# Produção de peças estáticas

## Fluxo

1. Um script Python gera um arquivo HTML por peça e formato (`peca1-st.html`, `peca1-fe.html`, `peca1-qu.html`), com folha de estilos comum (`base.css`) e fontes carregadas localmente por `@font-face` a partir da pasta `fonts/`.
2. `scripts/shot.sh` renderiza cada HTML no tamanho exato pelo Chrome em modo headless.
3. `scripts/medir.py` mede margens, textos fora da área útil, sobreposição de texto com imagens marcadas pela classe `.m` e assimetria de margens.
4. A peça renderizada é inspecionada visualmente antes da entrega.

Essa abordagem torna cada ajuste preciso, mantém os três formatos coerentes a partir do mesmo conteúdo e permite medir as margens objetivamente.

## Organização em camadas

Cada peça é estruturada em camadas, que também servem de base para o motion:

| Camada | Conteúdo |
|---|---|
| `hd` | Logotipo e selos |
| `art` | Fotografia, recorte e fundo |
| `tit` | Título e texto de apoio |
| `bar` | Faixa de preço e chamada para ação |

## Procedimentos técnicos

- **Título na largura exata:** o texto é inserido em um `span` dentro de um contêiner `.fit`; após `document.fonts.ready`, um script ajusta o `font-size` à largura do contêiner.
- **Fontes:** sempre arquivos locais na pasta do projeto. Fontes do sistema operacional não são redistribuídas.
- **Logotipo:** solicite o arquivo vetorial. Uma versão extraída de captura de tela deve ser identificada como provisória.
- **Fundos de luz:** gerados por código (rastros, anéis, grão), com ruído leve para evitar faixas de quantização.
- **Fotografias de baixa resolução:** ampliação por Lanczos com nitidez moderada, limitada a duas vezes.
- **Extensão de fundo:** ao ampliar a área acima da cabeça, estenda apenas as linhas sem cabelo; espelhar a imagem duplica fios.
- **Telas de dispositivos:** recrie o conteúdo em HTML e aplique-o em perspectiva sobre a tela.
- **Marcação para medição:** toda imagem ou forma que não pode encostar no texto recebe a classe `.m`. Fundos e fotografias sangradas não a recebem.

## Opções

- A primeira rodada é apresentada apenas no feed, com três a cinco composições distintas.
- Uma das opções segue o estilo já aprovado pelo cliente; as demais exploram alternativas.
- Todas contêm chamada para ação.
- Após a escolha, a peça é recomposta em stories e quadrado.

## Entrega

- Nomenclatura: `cliente - campanha - N - formato LARGURAxALTURA - vN.png`.
- Inclua uma visão geral com todas as peças lado a lado.
- Relacione os itens a confirmar: preço, prazo, uso de imagem (crianças, tatuagens, marcas de terceiros) e textos criados pelo assistente.
