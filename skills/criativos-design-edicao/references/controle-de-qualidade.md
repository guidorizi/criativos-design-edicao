# Controle de qualidade

Execute cada item antes da entrega. Itens não verificados devem ser declarados como tal na mensagem de entrega.

## Composição
- [ ] A peça é coerente com a referência fornecida.
- [ ] Assunto e oferta são compreendidos em dois segundos, no tamanho de tela de um celular.
- [ ] Margens medidas com `scripts/medir.py` e iguais nos quatro lados.
- [ ] Nenhum conteúdo relevante sob a interface da plataforma.
- [ ] Nenhuma pessoa cortada; recortes sem halo; cores fiéis ao original.
- [ ] Nenhum elemento sobreposto (motion: quadros a cada 0,2 a 0,25 s; vídeo: folha de quadros).
- [ ] Textos compostos em bloco, sem palavras isoladas; preço legível.
- [ ] Formatos adicionais recompostos, e não recortados.

## Estrutura do vídeo com fala
- [ ] O primeiro quadro já mostra a primeira palavra do gancho, e a fala começa em até 0,15 s.
- [ ] O gancho apresenta a frase de efeito inteira, palavra por palavra no ritmo da fala, com a palavra-chave em destaque e legível.
- [ ] Nenhuma pausa acima de 0,35 s e nenhum trecho com som sem fala (`scripts/verificar_fala.py` sem apontamentos).
- [ ] Legenda palavra por palavra; nenhuma palavra aparece antes de ser dita.
- [ ] Chamada final presente, coerente com a fala, mantida por 1 a 2 s.

## Texto e áudio
- [ ] Vídeo final transcrito e comparado com a fala original, sem palavras truncadas no início ou no fim.
- [ ] Nomes, marcas, preços e cupons conferidos na legenda.
- [ ] Nível medido (−14 LUFS integrado, pico inferior a −1 dBTP) ou ausência de áudio confirmada.
- [ ] Trechos que exigem conferência por audição indicados com minutagem.

## Informações e direitos
- [ ] Preço, cupom, prazo, parcelamento, frete e estoque confirmados pelo cliente ou pelo site.
- [ ] Textos criados pelo assistente sinalizados.
- [ ] Uso de imagem de crianças, tatuagens e marcas de terceiros sinalizado.
- [ ] Licenças de trilha, voz e fontes compatíveis com uso publicitário.
- [ ] Versões obsoletas identificadas, para evitar publicação por engano.

## Mensagem de entrega
1. Arquivos entregues.
2. Alterações em relação à versão anterior.
3. Itens verificados, correções realizadas e itens não verificados.
