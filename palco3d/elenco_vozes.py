"""Elenco de vozes: cada personagem e uma voz inventada por descricao (Qwen3-TTS VoiceDesign, Apache 2.0). Nenhuma imita pessoa real.
fala = frase de referencia que define o timbre (depois a voz e mantida igual em todos os episodios)."""
BR = " Native Brazilian Portuguese speaker from Brazil, natural colloquial Brazilian accent (not European Portuguese)."
ELENCO = {
 # Barraco na Geladeira
 "tomate": ("Hot-headed Brazilian street market man in his thirties, loud raspy tenor voice, always furious and yelling, fast, explosive, comic cartoon energy.", "Que frio do cão! Quem foi o desgraçado que me botou nesse inferno gelado? Eu vou quebrar essa geladeira inteira!"),
 "queijo": ("Snobbish old bankrupt aristocrat man in his seventies, very deep, velvety, nasal and slow voice, dripping with sarcasm and disdain, theatrical cartoon villain.", "Isso não é fedor, seu molho de cachorro-quente. Isso é o meu perfume. Mais respeito com um senhor de idade."),
 "ovo": ("Tiny paranoid young man, high-pitched squeaky trembling voice, breathless, panicking, speaking very fast, on the verge of crying, funny cartoon character.", "Eu não quero morrer! Eu nem nasci ainda! Alguém me tira daqui, pelo amor de Deus, a casca vai quebrar!"),
 "pudim": ("Vain influencer woman in her twenties, sweet, nasal, drawn-out valley-girl style voice, flirty with the camera, self-absorbed and mocking, vocal fry at the end of phrases.", "Amor, eu tenho calda, eu tenho fã. Você tem casca. Me poupa, tá? Eu nasci pra brilhar, gente."),
 "leite": ("Grumpy very old man in his eighties, hoarse, shaky, wheezing croaky voice, impatient and cranky, complaining about everything, comic cartoon grandpa.", "Eu venço amanhã, me respeitem! No meu tempo ninguém deixava leite na porta. Bando de moleque sem educação!"),
 "pimenta": ("Dangerous sassy woman in her thirties, low husky smoky voice, provocative tone of menace, laughing at others, sharp and quick, tough street attitude.", "Tirou a minha semente e achou que eu amansei? Coitado. Encosta aqui pra você ver o que é chorar de verdade."),
 "brocolis": ("Depressed teenage boy, monotone, slow, sighing, low energy, mumbling melancholic voice, deadpan humor.", "Ninguém me chama pra nada. Eu sirvo pra sopa, pro arroz, pro refogado. E mesmo assim, me deixam no prato."),
 "cenoura": ("Hyperactive female fitness coach in her thirties, bright powerful chest voice, shouting motivation like a drill sergeant, fast and rhythmic, aggressive enthusiasm.", "Bora, bora, bora! Mais uma! Quinze agachamentos agora, criatura! Sem dor não tem salada, vamos!"),
 "pinguim": ("Middle-aged male tacky TV game show host, big booming radio announcer baritone, over the top, impatient, rolling his words with drama.", "Calem a boca, que começou o Barraco na Geladeira! São oito comidas, uma votação, e alguém vai direto pra pia!"),
 "narrador_gel": ("Cheeky young adult male narrator, warm mid-range voice, mischievous smile in the voice, quick and gossipy, like telling a secret to a friend.", "Quem você salva? Comenta a letra aqui embaixo e segue, que o resultado abre o próximo barraco."),
 # Cidade 2100
 "estudante": ("Lively twelve-year-old boy character voiced by an adult actor, bright energetic curious voice, surprised and fast.", "Vocês não vão acreditar! O robô fez a minha lição inteira, e ainda copiou a minha letra!"),
 "robo": ("Pompous robot mayor, deep metallic monotone male voice, precise robotic diction, cold politician tone, slightly smug and threatening.", "Cidadãos, eu calculei tudo. A partir de hoje, quem não votar, perde. O prefeito robô decidiu sozinho."),
 "mae": ("Brazilian mother in her forties, warm but bossy, expressive, scolding with love, medium-low female voice.", "Filho, o celular me avisou de tudo! Dez em matemática? Quem é você e o que fez com o meu menino?"),
 "cientista": ("Eccentric nerdy scientist man in his fifties, excited, slightly nasal thin voice, stumbling with enthusiasm, fast.", "Fascinante! Segundo um estudo de verdade, o cérebro aprende melhor quando a gente escreve à mão!"),
 "entregador": ("Easygoing young delivery guy from the big city outskirts, relaxed slangy voice, friendly, a bit hoarse, laughing.", "E aí, vizinho! Cheguei voando, literalmente. Assina aqui que o drone já tá apitando, meu parceiro."),
 "narrador_pb": ("Futuristic documentary male narrator, clear, confident, cinematic mid-low voice, intriguing and dynamic, fast pace.", "Ano dois mil e cem. Na Cidade 2100, quem vota manda. E hoje, uma lei nova vai mudar a sua vida."),
 # Mata Adentro
 "narrador_ma": ("Old backwoods storyteller man in his sixties, deep, earthy, slightly hoarse voice, whispering mystery by the campfire, suspenseful and captivating, good pace.", "Você nasceu como o Curupira. Seu cabelo é fogo, e os seus pés são virados pra trás. E hoje, entrou alguém na sua mata."),
 "narradora_ma": ("Mysterious woman storyteller in her forties, low, velvety, haunting voice, intimate and suspenseful, folk tale by night, good pace.", "Contam que, quando você canta, quem ouve mergulha atrás de você. Mas hoje, o pescador nem levantou a cabeça."),
}
