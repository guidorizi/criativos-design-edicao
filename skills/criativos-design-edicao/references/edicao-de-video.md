# Edição de vídeo

## Sumário
1. Estrutura obrigatória: gancho, corpo e chamada final
2. Fluxo de edição de vídeo com fala
3. Corte
4. Legenda dinâmica
5. Vídeo de produto sem fala
6. Tratamento de imagem e LUTs
7. Áudio
8. Formato de entrega

## 1. Estrutura obrigatória: gancho, corpo e chamada final

Todo vídeo com fala segue esta estrutura, qualquer que seja o cliente ou o material. Ela concentra o que decide o desempenho de um anúncio: prender a atenção no primeiro segundo e terminar com uma ação clara.

**Gancho (primeira frase de efeito)**
- O vídeo começa na primeira sílaba da fala. Nenhum quadro de silêncio, sorriso ou preparação antes dela.
- A frase de efeito aparece **inteira**, e não apenas uma palavra solta: uma palavra isolada perde o sentido.
- O texto é construído **palavra por palavra, no instante em que cada palavra é dita**. O primeiro quadro já mostra a primeira palavra; nenhuma palavra aparece antes de ser falada.
- O gancho é chamativo: corpo grande, em bloco justificado no terço superior, com as palavras-chave em degradê, com brilho e uma faixa de luz que as atravessa. As cores do degradê vêm do produto ou da identidade da marca, e a cor do restante do texto contrasta com o fundo.
- Com recorte da pessoa (`references/camadas.md`), as palavras comuns ficam atrás dela e as palavras-chave à frente, para nunca serem encobertas.
- Durante o gancho não há legenda embaixo repetindo a mesma frase.

**Corpo**
- Legenda dinâmica em bloco, palavra por palavra (seção 4).
- Destaque em degradê reservado ao que vende: preço, desconto e a palavra-chave da oferta. Os demais destaques usam peso ou serifa itálica, em branco.

**Chamada final (CTA)**
- Todo vídeo termina com uma chamada para ação coerente com o que a pessoa disse (por exemplo, se ela fala em "link da bio", o botão diz "link na bio" e a linha acima retoma a oferta).
- Bloco curto acima de um botão na mesma largura, mantidos por 1 a 2 s após a última palavra, sobre a imagem da pessoa ainda no quadro (sorriso, gesto final). O trecho em que ela se move para encerrar a gravação é descartado.

A ferramenta `scripts/montagem.py` aplica essa estrutura a partir de um roteiro em JSON (modelo em `assets/modelos/roteiro-video.json`). Campos do roteiro:

| Campo | Conteúdo |
|---|---|
| `video`, `transcricao`, `saida` | Vídeo cortado e enquadrado, transcrição dele com tempos por palavra e arquivo de saída |
| `fontes` | Arquivos de fonte para os estilos `leve`, `negrito`, `preco`, `serifa` e `gancho` |
| `degrade` | Duas cores do destaque, tiradas do produto ou da marca |
| `gancho` | `linhas` da frase de efeito (palavras-chave marcadas com `*`), `fim` (normalmente a primeira emenda), `topo`, `largura`, `cor` e `mascara` opcional |
| `cartoes` | Blocos de legenda: `inicio` e `linhas` no formato `[estilo, texto]` ou `[estilo, texto, instante]` para fixar o tempo à mão |
| `cta` | `inicio` (logo após a última palavra), `linhas` e texto do `botao` |
| `legenda` | `base_y` e `largura` do bloco, em pixels de um quadro 1080 × 1920 |

## 2. Fluxo de edição de vídeo com fala

1. Analise o material bruto com `ffprobe` e uma folha de quadros (`scripts/folha.sh`): orientação, espelhamento, faixa dinâmica (HDR) e textos gravados na imagem.
2. Transcreva palavra a palavra com Whisper (`small` ou `turbo`, `--language pt --word_timestamps True`). Revise nomes, marcas, preços e termos técnicos.
3. Gere os cortes com `scripts/cortes.py --palavras transcricao.json`. O resultado informa as emendas.
4. Transcreva novamente o vídeo cortado, com tempos por palavra; esses tempos sincronizam gancho e legenda.
5. Submeta o roteiro à aprovação: frase do gancho, blocos de legenda, chamada final e duração.
6. Alterne o enquadramento nas emendas (`scripts/montagem.py enquadrar`) e componha gancho, legenda e chamada final (`scripts/montagem.py legendar`), ou monte em Remotion ou HyperFrames com os mesmos tempos.
7. Normalize o áudio (`scripts/loudness.sh`).
8. Verifique o ritmo com `scripts/verificar_fala.py` e transcreva o vídeo final, comparando com a fala original. Nenhuma palavra pode estar ausente ou truncada.

## 3. Corte

- **Toda pausa é cortada**, inclusive trechos com som mas sem fala: manuseio de produto, embalagem, respiração. A energia sozinha não os distingue da voz; por isso os trechos são definidos pela transcrição (`cortes.py --palavras`) e apenas as bordas são ajustadas pela energia.
- **O vídeo começa na primeira sílaba.** Depois de uma pausa, o Whisper costuma marcar o início da palavra de 0,15 a 0,5 s antes da voz; `cortes.py` localiza o início real pela energia da voz.
- **Preserve as consoantes.** O fim de palavra do Whisper é impreciso, e a energia em banda cheia não detecta fricativas ("s", "ch"). A borda final avança enquanto houver som na banda acima de 3 kHz, com limite de 0,12 s.
- Pausas residuais de até cerca de 0,35 s (vírgulas, respiração curta entre frases) são aceitáveis; acima disso, corte. `verificar_fala.py` aponta as que restarem.
- Emendas que removeriam menos de 0,1 s não são feitas, pois apenas criariam um salto de imagem.
- Aplique fade de áudio de 8 a 14 ms somente onde uma pausa foi removida. Mudanças de enquadramento em fala contínua não recebem fade.
- Fala acelerada com muita movimentação corporal pede plano contínuo, sem imagens de apoio na abertura. Excesso de cortes fatiga o espectador.
- Fala pausada: remova as pausas e alterne o enquadramento (1,00 e aproximadamente 1,06) a cada corte, com avanço lento.
- Trechos sem fala (manuseio de produto, giro) são removidos, não acelerados. A única exceção é o trecho final que sustenta a chamada para ação.
- Vícios de linguagem ("ó", "né", "tá?", bordões) são suprimidos da legenda; do áudio, apenas quando o corte resultar limpo.
- Evite redução de ruído intensa, que degrada as consoantes.

## 4. Legenda dinâmica

- **Posição** em anúncio vertical: logo abaixo do centro, com linha de base próxima a y 1330. Posições mais baixas conflitam com os botões; posições centrais competem com o rosto.
- **Tamanho:** palavra-chave entre 70 e 98 px; texto de apoio entre 46 e 68 px. Corpos acima de 150 px são excessivos; corpos próximos de 50 px são insuficientes.
- **Composição:** bloco justificado de 480 a 570 px de largura, espaçamento entre letras de −0,05 a −0,07 em, entrelinha reduzida.
- **Estilos recomendados:** linha leve com palavra-chave em negrito; linha curta com palavra em serifa itálica ou manuscrita logo abaixo; caixa clara com texto escuro para datas e ofertas; preço em corpo grande e peso leve, com o símbolo da moeda reduzido.
- **Ritmo:** de duas a cinco palavras por bloco. **Cada palavra entra no instante em que é dita**, já na posição final do bloco justificado (a composição não se reorganiza), com subida de cerca de 12 px, desfoque e opacidade em 0,2 s. O bloco sai inteiro quando o seguinte começa.
- **Tempos:** vêm da transcrição do vídeo já cortado. Números falados por extenso ("trezentos e noventa e nove") costumam ter o tempo deslocado na transcrição; confira preços e números e informe o instante à mão quando necessário.
- **Destaque em degradê:** preço, desconto e palavra-chave da oferta recebem o degradê da campanha, com aura suave, faixa de brilho e sombra escura por baixo, para manter o contraste sobre fundos claros. Use com parcimônia: um destaque por bloco, no máximo.
- Sem pontuação final, sem emoji e sem sobreposição entre blocos.
- Sombra suave apenas atrás do bloco. Sobre fundos com texto, um desfoque localizado neutraliza a interferência.
- A legenda não cobre rosto nem produto; nessas cenas, desloque o bloco.
- Para público de faixa etária mais elevada, utilize corpo maior e maior destaque.

## 5. Vídeo de produto sem fala

- O texto em tela descreve o produto: nome, material e preço, com espaçamento claro entre eles.
- Corte seco na batida da música do próprio material. Sem variação de zoom entre cortes, salvo solicitação.
- Quando o material já contiver texto gravado, posicione o novo texto longe dele.
- Em compilações, cada peça recebe o mesmo tempo, com nome e preço em cantos alternados, sem cobrir o produto.
- Um selo de campanha pode permanecer durante todo o vídeo, longe dos rostos, com chamada para ação ao final.

## 6. Tratamento de imagem e LUTs

- Vídeos gravados com a câmera frontal podem estar espelhados: confira textos e logotipos e corrija.
- Corrija dominantes de cor com moderação; nunca aplique filtros que alterem a cor do produto.
- Material HDR/HEVC de iPhone deve ser convertido para SDR (bt709) e comparado ao original no mesmo instante.
- Vídeos extraídos de redes sociais estão comprimidos: solicite o arquivo original.
- **LUT conforme o perfil de gravação.** Vídeo convencional (SDR, Rec.709): LUT para Rec.709. Apple Log: LUT de conversão de Apple Log seguida do look desejado. HDR (HLG ou PQ): conversão para SDR antes do look. Identifique o perfil com `ffprobe -show_entries stream=color_transfer,color_primaries` (`bt709` indica SDR; `arib-std-b67` ou `smpte2084` indicam HDR). Uma LUT de Apple Log aplicada a vídeo convencional deixa a pele alaranjada e satura os pretos.
- LUTs de look (filme, quente, frio) são aplicadas com intensidade entre 30 e 70%. Pele e produto não podem mudar de cor: compare com o original no mesmo quadro.

## 7. Áudio

- Confirme previamente o formato do áudio: apenas voz (a trilha será inserida pelo solicitante), voz com trilha ou peça sem áudio.
- Voz: filtro passa-altas entre 70 e 80 Hz, de-esser leve, compressão próxima de 3:1.
- Nível final: −14 LUFS integrado, pico abaixo de −1 dBTP, medido no arquivo final.
- Trilha musical entre 18 e 20 dB abaixo da voz.
- Vozes e músicas geradas por IA exigem plano com licença comercial para uso em anúncio. Músicas de terceiros não são utilizadas.
- O assistente não ouve o áudio. Verifique por transcrição e medição e indique os trechos que devem ser conferidos por audição.

## 8. Formato de entrega

- 1080 × 1920, H.264 High, yuv420p, CRF 18, `+faststart`; áudio AAC 48 kHz, 192 kbps.
- 30 quadros por segundo para vídeos com pessoas; 60 para motion graphics.
- Nomenclatura: `AAAA-MM-DD_cliente-peca_vN.mp4`. Versões sem trilha recebem sufixo explícito.
