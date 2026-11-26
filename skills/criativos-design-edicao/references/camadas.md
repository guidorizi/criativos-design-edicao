# Composição em camadas: profundidade, segmentação e rastreamento

## Sumário
1. Técnicas e aplicações
2. Modelos e licenças
3. Instalação
4. Ferramentas
5. Procedimentos
6. Limitações e cuidados

## 1. Técnicas e aplicações

| Técnica | Questão que resolve | Aplicações |
|---|---|---|
| **Estimativa de profundidade** | O que está próximo e o que está distante na cena? | Texto atrás da pessoa em fotografia, parallax 2.5D, desfoque ou escurecimento seletivo do fundo |
| **Segmentação** | Qual é o contorno exato da pessoa ou do objeto? | Recorte, separação em camadas, efeitos aplicados apenas ao fundo ou ao produto |
| **Rastreamento** | Onde o objeto está em cada quadro? | Texto atrás da pessoa em vídeo, elementos que acompanham o produto, rotoscopia |

## 2. Modelos e licenças

Valores medidos em um computador Apple M4 com 16 GB de memória, sem placa de vídeo dedicada.

| Finalidade | Modelo | Licença | Desempenho medido |
|---|---|---|---|
| Profundidade em imagem e vídeo | Depth Anything V2 Small (`depth-anything/Depth-Anything-V2-Small-hf`) | Apache-2.0 | Imagem 4K em cerca de 4 s; vídeo 720p a cerca de 3,7 quadros/s |
| Profundidade estável em vídeos longos | Video Depth Anything Small | Apache-2.0 | Opcional; em trechos curtos, a suavização temporal de `profundidade.py` não apresenta cintilação |
| Segmentação e rastreamento em vídeo | SAM 2.1 (`facebook/sam2.1-hiera-small` ou `-tiny`), via `transformers` | Apache-2.0 | Cerca de 2,4 s por quadro; a variante `tiny` não apresentou ganho |
| Recorte refinado de imagem | BiRefNet | MIT | — |
| Detecção de rosto e pessoa | Vision (macOS), OpenCV | Do sistema / BSD | Praticamente instantânea |

**Modelos a evitar em trabalho comercial:** Depth Anything V2 Base, Large e Giant e Video Depth Anything Large (CC-BY-NC-4.0); CoTracker3 (CC-BY-NC-4.0); RMBG-2.0 (CC-BY-NC-4.0); Depth Pro da Apple (licença de pesquisa); YOLO da Ultralytics (AGPL-3.0 ou licença comercial paga). Verifique sempre o arquivo LICENSE e o cartão de cada modelo, pois a licença pode variar entre os tamanhos.

## 3. Instalação

Utilize um ambiente isolado:

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r scripts/camadas/requisitos.txt
```

As bibliotecas ocupam cerca de 850 MB, e cada modelo de 100 a 200 MB, baixados na primeira execução para `~/.cache/huggingface`. Em computadores com chip Apple, o PyTorch utiliza a GPU por meio do MPS.

## 4. Ferramentas

| Script | Função |
|---|---|
| `profundidade.py` | Gera o mapa de profundidade (tons de cinza, branco indica proximidade) e uma versão em mapa de calor para conferência. Em vídeo, fixa a escala entre quadros e aplica suavização temporal |
| `recorte_video.py` | Segmenta e rastreia um objeto em todo o vídeo a partir de pontos marcados no primeiro quadro |
| `texto_atras.py` | Compõe vídeo, texto e pessoa, nessa ordem de camadas |
| `parallax.py` | Gera movimento 2.5D a partir de uma fotografia e de seu mapa de profundidade |

Todos aceitam `--help`.

## 5. Procedimentos

### 5.1 Texto atrás da pessoa em vídeo (gancho)
1. Recorte o trecho do gancho (normalmente o primeiro trecho do corte) e reduza-o para 720p; a segmentação é a etapa mais demorada.
2. Execute `recorte_video.py` com dois a quatro pontos sobre a pessoa (rosto, tronco, cabelo, ombro) e pontos negativos sobre o que não deve ser incluído (mesa, caixa, parede).
3. Inspecione a máscara em folha de quadros. O primeiro quadro costuma sair com confiança parcial (cinza); as ferramentas aplicam limiar antes de compor. Mãos em movimento rápido, acessórios e objetos manuseados são os pontos mais frágeis.
4. O texto é a **frase de efeito inteira**, em bloco justificado no terço superior, palavra por palavra conforme a fala (`montagem.py legendar`, campo `gancho`). Uma palavra isolada atrás da pessoa perde o sentido.
5. As palavras comuns ficam atrás da pessoa; as palavras-chave (marcadas com `*` no roteiro) ficam à frente, em degradê e com brilho, para nunca serem encobertas pela cabeça. A cor do texto comum contrasta com a parede (por exemplo, uma cor escura da roupa ou da marca sobre fundo claro).
6. Mantenha o bloco abaixo da área da interface da plataforma (cerca de 11% da altura a partir do topo) e confira, em tamanho real, que nenhuma palavra-chave fique ilegível.
7. `texto_atras.py` atende ao caso simples de uma palavra fixa atrás da pessoa, sem animação.

### 5.2 Texto atrás da pessoa em fotografia
Utilize o mapa de profundidade ou um recorte refinado (BiRefNet) e posicione o texto entre o fundo e a pessoa. O processo é mais rápido e preciso do que em vídeo.

### 5.3 Parallax a partir de fotografia
1. Gere o mapa de profundidade com `profundidade.py`.
2. Execute `parallax.py` com intensidade de 3 a 4% e zoom de até 6%. Acima de cerca de 5%, bordas como orelhas, cabelo e braços começam a se deformar.
3. Utilize duração de cerca de 5 s com aceleração suave nas extremidades. Fotografias com fundo liso produzem resultado superior.
4. Para controle adicional de luz, desfoque e câmera, utilize a fotografia e o mapa em three.js, como plano deslocado pela profundidade.

### 5.4 Desfoque ou escurecimento seletivo do fundo
Utilize o mapa de profundidade invertido como máscara de mistura entre a imagem original e uma versão desfocada ou escurecida. É útil para destacar produto ou texto sobre fundos carregados.

## 6. Limitações e cuidados

- **Tempo de processamento:** a segmentação em vídeo consome alguns minutos por segundo de material em computadores sem placa de vídeo dedicada (6 s em 720p levaram cerca de 7 min). Limite o trecho, processe a 15 quadros por segundo replicando cada máscara no quadro seguinte ou utilize uma máquina com GPU NVIDIA.
- **Bordas:** confira em ampliação. Cabelo solto e objetos transparentes são os casos mais difíceis.
- **Entrada e saída de quadro:** quando a pessoa deixa e retorna à cena, marque novos pontos no quadro de retorno.
- **Material com problemas:** corrija espelhamento e textos gravados antes de iniciar (ver `edicao-de-video.md`).
- **Direitos:** além da licença do modelo, observe os direitos de imagem de pessoas e marcas.
