# Modelos de instrução

> Textos padronizados para cada etapa do trabalho. Substitua os campos entre colchetes.

## 1. Configuração inicial da pasta

```text
Esta pasta será utilizada para a produção de criativos. Crie as subpastas:
- brutos: gravações e fotografias originais
- referencias: peças e vídeos de referência
- clientes: uma subpasta por cliente
- projetos: código e insumos de cada trabalho
- exportacao: somente arquivos finais

Instale e teste as ferramentas gratuitas de edição (FFmpeg, Whisper e HyperFrames) e informe o resultado.
Utilize o arquivo DIRETRIZES.md como padrão em todas as peças.
```

## 2. Elaboração de diretrizes a partir de referências

```text
Analise os seguintes vídeos de referência: [links].
Para cada um, registre ritmo de cortes, enquadramento, tipografia, cores, animações, legendas e áudio.
Consolide as conclusões em DIRETRIZES.md e adote-as como padrão para os próximos vídeos.
```

## 3. Novo cliente

```text
Novo cliente: [nome]. Segmento: [produtos].
Site: [link]. Instagram: [perfil].
Público: [descrição]. Tom: [ex.: elegante e sofisticado].
Anexos: logotipo, fontes, fotografias e capturas do perfil.

Antes de produzir:
1. Consulte DIRETRIZES.md.
2. Levante cores, tipografia, padrão fotográfico e tom de comunicação da marca.
3. Apresente um resumo da identidade e das suposições adotadas.
4. Registre o resultado em clientes/[nome]/identidade.md.

Não infira preços, prazos, números ou depoimentos.
```

## 4. Indicação de referências

```text
Referência 1: reproduzir [tipografia, degradê, legenda]; desconsiderar [fotografia, cor, trilha].
Referência 2: reproduzir [...]; desconsiderar [...].
Parta da linguagem das referências e varie apenas a composição.
```

## 5. Peças estáticas

```text
Produza [quantidade] opções de peça estática para [campanha].
Mensagem: [texto]. Oferta: [valor, cupom, validade]. Chamada para ação: [texto].
Utilize as fotografias anexas. Estilo: [referência e elementos a reproduzir].

As opções devem ter composições distintas, com a mesma tipografia e as mesmas cores.
Apresente primeiro apenas o formato de feed; após a aprovação, recomponha em stories e quadrado.
Relacione os itens que dependem de confirmação do cliente.
```

## 6. Edição de vídeo

```text
Edite os vídeos anexos para [anúncio ou conteúdo orgânico], formato 9:16.
Material principal: [arquivos]. Material de apoio: [arquivos].
Estilo: [ex.: legenda dinâmica, linguagem premium]. Áudio: [apenas voz, com trilha ou sem áudio].

O vídeo começa na primeira sílaba da fala; corte todas as pausas e trechos sem fala, preservando as consoantes.
Abra com um gancho chamativo: a primeira frase de efeito inteira, palavra por palavra no ritmo da fala,
com a palavra-chave em destaque. Legenda palavra por palavra e chamada final coerente com a fala.
Suprima vícios de linguagem da legenda.
Antes da versão final, apresente o roteiro com a frase do gancho, os blocos de legenda, a chamada final e a duração.
Ao final, verifique o ritmo com verificar_fala.py, transcreva o vídeo editado e compare-o com a fala original.
```

## 7. Motion

```text
Produza um motion de [duração] com as peças aprovadas, no formato [formato].
Sequência: [cenas]. Abertura de impacto nos três primeiros segundos.
Transições suaves e tempo adequado de leitura. Áudio: [sem áudio, trilha, efeitos].

Nenhum elemento deve entrar antes de o anterior sair.
Apresente um quadro de cada cena antes do vídeo completo e revise a versão final quadro a quadro.
```

## 8. Rodada de testes

```text
Produza [3 ou 4] testes com estilos distintos, um por opção, e descreva em uma linha a diferença de cada um.
Não avance para a produção completa antes da escolha.
```

## 9. Solicitação de ajuste

```text
Manter: [elementos aprovados].
Alterar: [elemento], em [local], [medida], porque [justificativa].
Não altere os demais elementos.
```

## 10. Adaptação de formatos

```text
Versão aprovada. Recomponha em stories (1080 × 1920), feed (1080 × 1350) e quadrado (1200 × 1200).
Não recorte: recomponha o layout e mantenha margens iguais, ainda que o texto precise ser reduzido.
```

## 11. Revisão final

```text
Execute a revisão final: sobreposições, margens, textos cortados, cores, fala e preços.
Relacione o que foi verificado, o que foi corrigido e o que não pôde ser verificado.
```

## 12. Registro do padrão aprovado

```text
Versão aprovada. Registre como padrão de [cliente]: cores, fontes e tamanhos utilizados; decisões aprovadas e rejeitadas, com justificativa; código que gera a peça; nome do arquivo final.
Atualize DIRETRIZES.md com as regras aplicáveis a todos os clientes.
A próxima peça deste cliente deve partir deste padrão.
```
