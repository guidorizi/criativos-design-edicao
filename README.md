# Criativos: design e edição

**Skill para o Claude produzir e revisar criativos de anúncio e Instagram com padrão de agência.**

![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue) ![Idioma](https://img.shields.io/badge/idioma-portugu%C3%AAs-orange)

A skill reúne fundamentos de design, procedimentos de edição testados, critérios de aprovação recorrentes e ferramentas de linha de comando para cada etapa da produção.

## Sumário
- [Escopo](#escopo)
- [Instalação](#instalação)
- [Requisitos](#requisitos)
- [Estrutura](#estrutura)
- [Uso](#uso)
- [Ferramentas](#ferramentas)
- [Padrão de vídeo com fala](#padrão-de-vídeo-com-fala)
- [Licenças](#licenças)

## Escopo

| Área | Conteúdo |
|---|---|
| Fluxo de trabalho | Briefing, leitura de referências, rodadas de ajuste, interpretação de feedback, registro de padrões |
| Design | Hierarquia, contraste, margens e áreas seguras, composição em bloco, tipografia, cor, fotografia |
| Peças estáticas | Produção em HTML/CSS, três formatos (stories, feed, quadrado), medição automática de margens |
| Vídeo | Gancho de abertura, cortes guiados pela transcrição, legenda palavra por palavra, chamada final, vídeo de produto, tratamento de imagem e LUTs |
| Motion | Motion de oferta, chamada fixa sobre vídeo, animação de arte estática, motion institucional |
| Camadas | Profundidade, segmentação e rastreamento: texto atrás da pessoa, parallax, desfoque seletivo |
| Qualidade | Lista de verificação obrigatória antes de cada entrega |

## Instalação

**Claude Code** — envie ao Claude:

> Instale a skill deste repositório: https://github.com/guidorizi/criativos-design-edicao

Alternativamente, copie a pasta `skills/criativos-design-edicao` para `~/.claude/skills/` ou utilize o instalador de skills:

```bash
npx skills add guidorizi/criativos-design-edicao
```

**Claude.ai** — compacte a pasta `skills/criativos-design-edicao` em `.zip` e envie em *Configurações → Skills*.

## Requisitos

| Componente | Uso |
|---|---|
| Python 3.9 ou superior | Ferramentas de linha de comando |
| FFmpeg | Corte, áudio e codificação |
| Google Chrome | Renderização e medição de peças estáticas |
| Whisper | Transcrição de fala |
| Remotion ou HyperFrames | Vídeo e motion graphics |
| pillow, numpy, opencv-python | `montagem.py` (gancho, legenda e chamada final) |
| PyTorch (opcional) | Ferramentas de camadas, em ambiente separado (`scripts/camadas/requisitos.txt`) |

## Estrutura

```
skills/criativos-design-edicao/
├── SKILL.md                         processo, princípios e índice
├── references/
│   ├── fluxo-de-trabalho.md
│   ├── fundamentos-de-design.md
│   ├── estaticos.md
│   ├── edicao-de-video.md
│   ├── motion.md
│   ├── camadas.md
│   └── controle-de-qualidade.md
├── assets/
│   └── modelos/                     diretrizes de estilo, briefing, instruções, peça estática e roteiro de vídeo
└── scripts/                         ferramentas de linha de comando (todas com --help)
    └── camadas/                     profundidade, recorte, texto atrás da pessoa e parallax
```

## Uso

A skill é acionada automaticamente quando o pedido envolve criativos, peças, Reels, legendas, motion ou ajustes de versão. Recomenda-se:

1. Copiar `assets/modelos/diretrizes-de-estilo.md` para a pasta de trabalho como `DIRETRIZES.md` e ajustá-lo ao padrão da equipe.
2. Iniciar cada cliente com o roteiro de `assets/modelos/briefing.md`.
3. Utilizar os textos de `assets/modelos/instrucoes.md` em cada etapa.
4. Registrar em `DIRETRIZES.md` toda correção aprovada que se aplique a outros trabalhos.

## Ferramentas

| Ferramenta | Função |
|---|---|
| `cortes.py` | Remove pausas e trechos sem fala, guiado pela transcrição, preservando consoantes |
| `montagem.py` | Alterna o enquadramento nas emendas e compõe gancho, legenda palavra por palavra e chamada final |
| `verificar_fala.py` | Aponta silêncio no início, pausas restantes e final longo demais |
| `shot.sh` | Renderiza HTML em PNG no tamanho exato |
| `medir.py` | Mede margens, sobreposições e assimetrias em peças HTML |
| `folha.sh` | Gera folha de quadros para revisão |
| `loudness.sh` | Normaliza o áudio para −14 LUFS e −1,5 dBTP |
| `camadas/*.py` | Profundidade, segmentação e rastreamento com modelos de licença comercial livre |

## Padrão de vídeo com fala

Todo vídeo com fala segue a mesma estrutura:

1. **Gancho:** o vídeo começa na primeira sílaba. A primeira frase de efeito aparece inteira, construída palavra por palavra no ritmo da fala, com a palavra-chave em degradê e brilho. Com recorte da pessoa, o texto fica atrás dela e a palavra-chave à frente.
2. **Corpo:** todas as pausas e trechos sem fala são cortados; a legenda em bloco justificado entra palavra por palavra.
3. **Chamada final:** bloco curto e botão coerentes com a fala, mantidos por 1 a 2 s.

```bash
whisper bruto.mov --model small --language pt --word_timestamps True --output_format json
python3 scripts/cortes.py bruto.mov --palavras bruto.json --saida cortado.mp4
whisper cortado.mp4 --model small --language pt --word_timestamps True --output_format json
python3 scripts/montagem.py enquadrar cortado.mp4 base.mp4 --emendas 2.6 10.1 13.7
python3 scripts/montagem.py legendar roteiro.json
bash scripts/loudness.sh legendado.mp4 final.mp4
python3 scripts/verificar_fala.py final.mp4
```

## Licenças

- **Código e documentação:** [MIT](LICENSE).
- **Modelos de IA das ferramentas de camadas:** Depth Anything V2 Small e SAM 2.1 (Apache-2.0). Consulte `references/camadas.md` antes de utilizar outros modelos.
- Fontes, fotografias, músicas e marcas utilizadas nas peças seguem as licenças de seus respectivos titulares.
