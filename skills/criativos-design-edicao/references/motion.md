# Motion graphics

## Sumário
1. Motion de oferta a partir de peças estáticas
2. Chamada para ação fixa sobre vídeo existente
3. Animação de arte estática
4. Motion institucional
5. Renderização e revisão

## 1. Motion de oferta a partir de peças estáticas

- Reaproveite as camadas das peças estáticas (logotipo e selos, fotografia, título, faixa de preço) e anime cada uma separadamente.
- Estrutura típica para 30 a 35 segundos: abertura de 3 s, apresentação geral de 3 s, produtos com cerca de 4 s cada e encerramento de aproximadamente 5 s com chamada para ação.
- A abertura apresenta o assunto desde o primeiro quadro (composição tipográfica ampla, palavra em destaque, contador de desconto).
- Transições com duração próxima de 1 s (barras diagonais, deslizamento suave). Transições de 0,4 s tendem a ser percebidas como apressadas.
- Um elemento sai antes de outro entrar; não há cruzamento de elementos.
- Elementos que não funcionam em movimento (anéis giratórios, recortes de baixa qualidade) são removidos da versão animada.
- Curvas de animação: entradas desaceleram (deslocamento rápido no início e cauda longa); saídas aceleram. No máximo um efeito de mola perceptível por peça.
- O texto anima apenas na entrada e na saída; durante a permanência, fica estático.

## 2. Chamada para ação fixa sobre vídeo existente

Quando o vídeo já foi editado e falta apenas a camada comercial:

- Não reedite o vídeo. Produza uma camada transparente (HTML e GSAP exportados em WebM com canal alfa, ou Remotion com fundo transparente) na resolução do vídeo, inclusive 4K, e componha com FFmpeg.
- Oferta e chamada para ação aparecem desde o primeiro quadro, pois parte relevante do público abandona o vídeo nos segundos iniciais.
- A chamada para ação fica isolada, maior e centralizada; desconto, cupom e parcelamento seguem em caixas de mesma largura logo abaixo.
- Posicione a camada abaixo do texto existente e acima da área de botões da plataforma.
- Movimento discreto: reflexo de luz a cada 2,5 s aproximadamente, seta pulsante, pulsos de 5% em momentos pontuais.
- Se o vídeo possuir encerramento próprio com chamada para ação, a camada adicional se retira nesse trecho, mantendo as caixas de informação.

## 3. Animação de arte estática

- Reconstrua a arte em camadas editáveis; o quadro final reproduz exatamente a arte aprovada.
- Revele os elementos na ordem de leitura: título com saída de desfoque, oferta, caixas de informação, cupom letra a letra e chamada para ação.
- Duração de 8 a 10 s, 60 quadros por segundo.

## 4. Motion institucional

- Linguagem recomendada: fundo claro e limpo, amplo respiro, cor concentrada nos objetos e em um único destaque.
- Ícones e cores oficiais das plataformas (WhatsApp, Instagram, Facebook) sempre que forem citadas, observando as regras de uso de marca de cada empresa em anúncios pagos.
- Objetos e interfaces tridimensionais com three.js (via `@remotion/three`).
- Tipografia e cores de texto seguem a identidade da marca; os objetos podem ter cores próprias.
- Evite fundos escuros texturizados e mascotes, salvo solicitação.
- Narração sintética: escreva o nome da marca conforme a pronúncia desejada no texto enviado ao gerador de voz e confira o resultado por transcrição; em tela, utilize a grafia oficial.

## 5. Renderização e revisão

- Para animações em HTML, uma função `seek(t)` desenha o instante `t`, e o Chrome captura cada quadro a 60 quadros por segundo. Grave um código de controle em pixels adicionais fora da área útil para confirmar que nenhum quadro foi perdido ou duplicado; remova essa faixa na codificação final.
- Revise quadros a cada 0,2 a 0,25 s em busca de sobreposições, textos cortados e elementos encostados.
- Relacione na entrega as correções feitas durante a revisão.
