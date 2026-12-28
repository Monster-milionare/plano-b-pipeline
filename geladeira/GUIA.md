# Barraco na Geladeira: guia de roteiro

Canal: YouTube @barraconageladeira (antigo 30 Dias Pra Mudar). Shorts 3D, humor para maiores de 16.
Premissa: comidas malcriadas presas na mesma geladeira. O publico vota, e o resultado abre o proximo episodio. E isso que faz a pessoa seguir.

## Dois tipos de episodio
- **reality** (`gel-rNN-...`, sai 18h30): paredao entre duas comidas. Abre com o RESULTADO da votacao anterior ja na 1a fala (grito, choro ou deboche), mostra quem saiu indo pra pia, arma o barraco novo e termina com paredao novo. So escreva o proximo depois que o anterior foi ao ar ha 20 h ou mais.
- **bronca** (`gel-bNN-...`, sai 12h): uma comida surta com quem guarda ela errado. Ensina UMA dica de cozinha verdadeira e conferida. Termina com A ou B.

## Personagens (cada um fala de um jeito, nunca troque)
| nome no arquivo | quem e | jeito |
|---|---|---|
| tomate | Tomatino | barraqueiro, pavio curto, grita do nada, briga ate com a luz |
| queijo | Gorgo | velho rico falido, cartola, deboche fino, fala devagar, fede e chama de perfume |
| ovo | Ovo | paranoico, acha que vai morrer em toda frase, fala correndo |
| pudim | Pudim | blogueira, se acha, "amor", so pensa em fas |
| leite | Seu Leite | vence amanha, ranzinza, tem pressa de viver |
| pimenta | Pimenta | sem filtro, ameaca todo mundo, a mais perigosa |
| brocolis | Brocolis | deprimido, ninguem gosta dele, piada triste |
| cenoura | Cenoura | sargento da academia, voz de homem, grita motivacao, passivo-agressivo |
| pinguim | Pinguim da geladeira | apresentador sem paciencia, manda calar a boca |
| narrador | Narrador | so na votacao final |

## Tom
- Linguagem chucra de cozinha de familia brasileira. Frase curta (ate 18 palavras). Um grito do nada por episodio, no minimo.
- Xingamento criativo, com comida: "seu molho de cachorro-quente", "sua anta", "projeto de omelete".
- Palavrao SEMPRE entre chaves: `{porra}`. O bipe e curtinho e so no comeco da palavra: da pra ouvir o resto do palavrao (pedido do Andre). Na legenda sai com um # no lugar da 1a vogal: P#RRA. O Andre quer MUITO palavrao (pedido de 27/12/2026): de 5 a 7 por episodio, um em quase toda fala, ja na 1a, variando (porra, caralho, merda, bosta, cacete, puta, fodeu, desgraca). Uma palavra por chave: `filho da {puta}`, `{puta} que {pariu}`. Nunca no titulo, na capa nem na descricao, e nunca sem chaves. Patrocinio e anuncio ficam pra depois: o Andre avisa quando for hora de segurar.
- PROIBIDO: sexo ou insinuacao, droga, violencia sangrenta, preconceito, politica, religiao, marca de verdade, personagem famoso, pessoa real, corpo de alguem como piada, dizer que e para crianca.

## Estrutura (28 a 45 s, 6 a 9 falas, 70 a 120 palavras)
1. Gancho: 1a fala ja e grito ou resultado do voto. Nada de apresentacao.
2. Resposta atravessada de outra personagem (conflito).
3. Escalada, com uma fala no confessionario.
4. Virada ou dica verdadeira.
5. Narrador: "... A: fulano. B: beltrano. Comenta a letra e segue, que o resultado abre o proximo."

## Comedia que prende (28/12/2026, o Andre quer no nivel de desenho de pancadaria)
- UMA situacao besta que so piora ate o absurdo. Uma calma demais contra uma histerica.
- Silencio antes do grito: na fala anterior ao grito use `"pausa": 0.7`.
- Pancada: 2 ou 3 por episodio, no campo `acao` da fala: `{"tipo": "voa", "quem": "tomate", "em": "fim"}`. `quem` = quem apanha (tem que estar na cena). `em`: "inicio", "fim" ou 0 a 1.
- tipos: voa, cai, achata, treme, pula, explode, foge, chinelo (chinelada), panela (panelada). `treme` e `pula` no inicio de um grito; `voa`, `cai`, `achata` no fim da fala de quem xingou.

## Arquivo
Copie a forma de `gel-r01-a-porta-abriu.json` (reality) ou `gel-b04-cenoura-rama.json` (bronca).
- `id` igual ao nome do arquivo, so minuscula, numero e traco; `canal` "gel"; `tipo` "reality" ou "bronca"; `ordem` numero.
- `titulo_youtube` ate 90 letras, com a comida em MAIUSCULAS. `capa_texto`: 2 linhas curtas.
- cada fala: `quem`, `texto`, `local`, `humor`, `com` (quem mais aparece, ate 2), `humor_com`, `grito`.
- `local`: prateleira, confessionario, paredao, porta. `humor`: neutro, feliz, bravo, medo, triste, surpreso, ironico.
- `pergunta`: ["A: ...", "B: ..."], ate 22 letras cada.
- Confira com `python geladeira/validar.py`. A fabrica pula arquivo com erro.

## Votos
Conte os comentarios do ultimo reality (A x B, ou o nome da comida). Empate ou nenhum voto: o Pinguim decide sozinho, xingando quem nao votou, em tom de piada. Atualize `estado.json` (quem esta dentro, quem saiu, votos). Quem saiu so volta em repescagem. Quando sobrarem 3, faz a final e comeca outra temporada com comida nova.
Nunca invente numero de votos nem cite @ de ninguem.
