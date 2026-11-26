# Fundamentos de design

## Sumário
1. Hierarquia
2. Contraste
3. Margens e áreas seguras
4. Proximidade e composição em bloco
5. Tipografia
6. Cor
7. Fotografia e recorte
8. Consistência e variação
9. Campanhas de varejo e datas promocionais
10. Linguagem premium

## 1. Hierarquia

A leitura de um anúncio segue a ordem **assunto → oferta → produto → preço → chamada para ação**.

- Um único elemento domina a composição. Quando dois disputam atenção, um deles deve ser reduzido.
- A cor de destaque é reservada à oferta. Os demais elementos permanecem neutros.
- Preço: numeral grande, com o símbolo da moeda e os centavos em tamanho menor; preço anterior riscado, acima e menor.
- Uma única chamada para ação, curta, com o maior contraste da peça.
- **Teste dos dois segundos:** observe a peça por dois segundos e desvie o olhar. Se o elemento lembrado for um ornamento, a hierarquia está incorreta.
- Com várias informações comerciais (desconto, cupom, parcelamento), a chamada para ação fica isolada e maior; as informações seguem em caixas de mesma largura logo abaixo, separadas do texto principal por um espaçamento claro.

## 2. Contraste

- O produto deve ter cor oposta à do fundo.
- Texto claro sobre fundo escuro, ou o inverso. Meios-tons comprometem a leitura.
- Sobre fotografia, utilize um degradê escuro ascendente (transparente até cerca de 45% da altura e praticamente opaco em torno de 85%).
- Texto preto em peso elevado sobre laranja ou vermelho saturado gera vibração visual. Utilize texto branco ou escureça a cor de fundo.
- Prefira uma faixa sólida para o preço a texto solto sobre a imagem.
- Contraste mínimo: 4,5:1 para texto pequeno; 3:1 para títulos e botões.

## 3. Margens e áreas seguras

| Formato | Dimensões | Margem | Observação |
|---|---|---|---|
| Stories | 1080 × 1920 | 80 px laterais | Texto e logotipo entre y 270 e 1500 |
| Feed | 1080 × 1350 | 90 px | |
| Quadrado | 1200 × 1200 | 100 px | |
| Vídeo vertical | 1080 × 1920 | 60 px laterais | Evitar os 250 px superiores e os 420 px inferiores |

- As margens devem ser iguais nos quatro lados. Se o texto não couber, reduza o texto, não a margem.
- Em anúncios de Reels, a interface pode cobrir até 35% da parte inferior. Mantenha o conteúdo essencial acima dessa faixa e confira na pré-visualização da plataforma.
- Ao mudar de formato, recomponha o layout (por exemplo, texto ao lado do produto no quadrado e empilhado no stories). Recortar a peça de outro formato não é aceitável.
- Meça as margens com `scripts/medir.py`; a verificação visual não é suficiente.

## 4. Proximidade e composição em bloco

- Elementos de uma mesma ideia permanecem próximos; ideias distintas recebem espaçamento.
- Textos de duas ou três linhas são compostos em bloco: larguras iguais, entrelinha entre 0,84 e 1,0 e espaçamento entre letras de −0,03 a −0,07 em.
- A palavra-chave determina a largura do bloco; as linhas de apoio ajustam-se a ela.
- Não há palavras isoladas em uma linha nem linhas muito mais largas que as demais.
- Cada bloco contém de duas a cinco palavras. Frases longas são divididas em duas telas.

## 5. Tipografia

- Utilize duas famílias por peça, no máximo três.
- Prefira a fonte da marca. Na ausência, utilize fontes de licença aberta (Google Fonts, Fontshare). Fontes do sistema operacional servem apenas para uso local e não podem ser redistribuídas.
- Combinações recomendadas:
  - mesma família em pesos contrastantes (linguagem elegante);
  - sem serifa com manuscrita ou serifa itálica (linguagem sofisticada);
  - condensada pesada com sem serifa de texto (linguagem de varejo).
- Poucos tamanhos: título, apoio e, se houver, preço. Cinco tamanhos distintos geram ruído.
- Destaque por peso: negrito no destaque, médio ou seminegrito no texto corrente.
- Numerais sempre em fonte legível, nunca em manuscrita ou serifa decorativa.
- Degradês, brilhos e texturas não são aplicados à letra.
- Ajuste o corpo do título por código à largura exata da coluna (ver `assets/modelos/estatico-base.html`).

## 6. Cor

- Proporção de partida: cerca de 60% de fundo, 30% de apoio e 10% de destaque, concentrado na oferta e na chamada para ação.
- Utilize o código exato da marca e registre sua origem.
- Em campanhas com várias peças, alterne esquemas dentro da paleta (preto e branco, cor e branco, cor escura e branco) para evitar repetição no feed.
- O fundo não deve ser chapado e inerte: grão leve, vinheta, luz difusa ou fotografia. A textura não pode alterar a cor da marca em mais de cerca de 2%.

## 7. Fotografia e recorte

- Pessoas inteiras no quadro, sem cortes laterais; expressão viva; produto visível e nítido.
- A fotografia ocupa toda a área prevista, sem faixas vazias.
- Cor fiel ao original, sem filtros que alterem o produto. Fotografias HEIC/HDR exigem conversão de perfil de cor e comparação com o original.
- Recorte: máscara automática, faixa de transição ampliada no cabelo, refinamento por matting e correção da cor da borda. Confira em ampliação; halo claro é motivo de reprovação.
- Não combine fotografias com iluminação ou fundo distintos.
- Texto gravado na fotografia é removido seguindo a direção da textura ou encoberto por degradê.

## 8. Consistência e variação

- A identidade (tipografia, cor, oferta, chamada para ação) permanece constante; o layout varia.
- Layouts de base: fotografia em tela cheia com degradê; arco ou moldura sobre fundo claro; mosaico (look completo e detalhes); metade fotografia e metade cor; produto ultrapassando a moldura.
- Peças sem fotografia: numeral ampliado como elemento principal; arco ou bloco de cor contendo o título; divisão entre cor escura e clara com um ícone na transição; forma da marca ampliada e cortada pela borda; tipografia em bloco ocupando toda a área.
- "Estilo semelhante, propostas diferentes" significa preservar a tipografia e a construção da referência e variar fotografia e composição.

## 9. Campanhas de varejo e datas promocionais

- Fundo preto real, título amplo em cor chapada (branco combinado com um bloco de cor).
- Efeitos de luz restritos às bordas, preservando o centro para o texto.
- Numeral de destaque, faixa de preço sólida, botão contrastante.
- Pessoas ou produtos podem ultrapassar a moldura.
- Preços, grades e prazos são conferidos no site antes da produção; divergências são relatadas.

## 10. Linguagem premium

- Poucos elementos e alto nível de acabamento, com amplo respiro.
- Sem serifa leve combinada a serifa itálica ou manuscrita em um único detalhe.
- Cor da marca restrita à faixa de oferta e ao botão; botão apenas com contorno é uma boa alternativa.
- Selos giratórios, tremores, excesso de faixas e flashes são incompatíveis com essa linguagem.
