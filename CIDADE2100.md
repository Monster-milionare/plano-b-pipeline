# CIDADE 2100 — a série do Plano B (desde 20/12/2026)

> No ano 2100, as leis da cidade são votadas nos comentários. Se ninguém votar, o PREFEITO ROBÔ decide sozinho. E ele sempre escolhe o pior.
> O plano A do mundo é o Robô. O Plano B é você.

## Por que esse formato (dados de 20/12/2026)
- No Plano B, **futuro** é o único formato bem acima da média: 229 views/dia contra 135 da média do canal. Os maiores vídeos (1.053, 998, 934) são todos "você, estudante, no dia a dia de 2090/2100".
- Os vídeos distantes da vida do público (marinheiro de Colombo, Cabral, Alexandria) ficaram entre 74 e 93 views/dia.
- No Mata Adentro, o que explode (900 a 1.858 views) é **algo estranho acontecendo na SUA casa, com a SUA família, + uma regra + A ou B**, e a Parte 2 por voto.
- O problema do Plano B: **só 14 comentários em 56 vídeos**. Ninguém vota, então a continuação nunca acontece. A Cidade 2100 resolve isso com uma ameaça: se ninguém votar, o Robô decide.

## Elenco fixo (não trocar)
- **prot: `estudante`** = VOCÊ. Sempre o mesmo. Reage no 1º segundo (gancho).
- **`robo`** = O PREFEITO ROBÔ. Sempre o mesmo. Frio, lógico, engraçado sem querer. Fala em números ("Eu calculei. Três vezes.").
- Apoio (um por episódio, variar): `cidada-futuro` (sua mãe), `entregador` (o vizinho), `cientista` (laboratório), `dino` (quando o assunto pedir).
- Cenários: `cidade-futuro` (rua, casa, escola) e `laboratorio` (= gabinete do Prefeito Robô). Use `elenco.amb` + `"exato": true` como nos episódios 141–148.

## Estrutura de todo episódio (7 cenas, 70 a 100 palavras, 30 a 40 s)
1. **prot**: a lei absurda, em uma frase, reagindo. ("O Prefeito Robô quer trocar a merenda por uma pílula!")
2. **narrador**: o ritual, com palavras diferentes a cada vez: "Ano 2100. Na Cidade 2100, toda lei é votada por vocês, nos comentários."
3. **robô**: justifica a lei com lógica de máquina (a piada).
4. **prot** ou apoio: a objeção do mundo real, de criança/adolescente.
5. **narrador**: **um FATO REAL de hoje** ligado ao tema (a "História" do Plano B). Conferir antes de escrever; dúvida = "segundo fulano"/"contam que".
6. **narrador**: "A: ... B: ..." (A = o que o Robô quer).
7. **narrador**: "Comenta A ou B. Se ninguém votar, o Robô decide." + uma ameaça engraçada e DIFERENTE a cada episódio.

Campos: `formato: "futuro"`, `perfil: "futuro"`, `motor: "3d"`, tema = o assunto (escola, comida, dino, celular, sono, dinheiro...), `votacao` A/B, `cidade2100: {lei, proposta, robo_escolhe: "A"}`. Títulos: `titulo_curto: "LEI Nº N: ASSUNTO"`, `titulo_youtube` com a palavra-chave em MAIÚSCULAS e "Você vota A ou B?".

## Parte 2 (o motor do crescimento) — TODO episódio tem Parte 2
- Ler os comentários do episódio 24 a 48 h depois (state/votos.json ou o DOM do vídeo).
- **Com voto**: "Vocês votaram B! A Lei nº N foi REJEITADA/APROVADA." Mostra a consequência engraçada, termina com uma lei NOVA ligada a ela e nova votação.
- **Sem voto ou empate**: "Ninguém votou. Então o Prefeito Robô decidiu sozinho..." e mostra a pior versão (`robo_escolhe`). Isso é o que faz o público comentar no próximo. Sem tom de bronca: é piada.
- Campos: `"ordem": 0`, `"continuacao_de": "<id do vídeo>"`, titulo_curto "LEI Nº N: RESULTADO".
- Registrar o resultado em `state/cidade2100.json` (leis aprovadas viram cânone).

## Cânone (o que torna a série viciante)
- A partir do episódio 9, **todo episódio cita uma lei já aprovada** ("Desde a Lei nº 3, tem T-rex na rua...").
- A cidade vai ficando mais absurda por culpa do público (ou do Robô). Quem volta entende as piadas internas.

## Ideias para as próximas leis (variar o assunto, nunca 2 iguais seguidos)
uniforme que muda de cor com a nota · robô juiz no futebol do recreio · fim da chuva no fim de semana · casa que obedece por voz · prova sem nota, só emoji · avô robô · lanche impresso em 3D · bicho de estimação clonado · aula na Lua (excursão) · férias em Marte · banho obrigatório de 2 minutos · carro voador só para quem tem 18 · fila do mercado proibida · Natal em julho · trocar o dinheiro por pontos de boa ação.

## Proibido
Política de verdade, religião, violência, humilhar alguém pelo corpo, sustos fortes (o público é jovem), fato inventado, citar @usuário no vídeo.
