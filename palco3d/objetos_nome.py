"""Qual objeto do cenario combina com o assunto do texto."""
CHAVES = (("pilula", "pílula merenda"), ("celular", "celular tela telas"), ("tenis", "tênis descalço correr corrida maratona andar calçada pernas"), ("cama", "dormir sono cama colchão"), ("relogio", "hora horas nove minuto minutos ano tempo"), ("dino", "dinossauro t-rex rex galinha"), ("bola", "futebol recreio gol bola juiz"), ("apito", "apito"), ("moeda", "dinheiro mesada moeda preço reais"), ("controle", "videogame jogo jogar"), ("camisa", "uniforme roupa camisa"), ("lapis", "lição prova nota caderno"), ("livro", "escola aula livro estudar"), ("comida", "comida lanche almoço hambúrguer"), ("banho", "banho água chuveiro"), ("sol", "sol chuva férias verão"), ("foguete", "marte lua espaço foguete"), ("casa", "casa porta"), ("carro", "carro voador trânsito"))


def objeto_do_texto(txt):
    pal = set("".join(c if c.isalpha() or c == "-" else " " for c in txt.lower()).split())
    for o, ks in CHAVES:
        if pal & set(ks.split()): return o
    return "voto"
