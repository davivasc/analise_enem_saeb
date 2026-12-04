with open("tcc.tex", "r", encoding="utf-8") as f:
    text = f.read()

# Substituições para tornar a linguagem menos rebuscada e mais direta
replacements = [
    ("transcende as tradicionais limitações", "busca superar as limitações"),
    ("mitigar o endêmico viés de autoseleção presente na demografia educacional", "controlar o viés de autoseleção comum em análises educacionais"),
    ("vetores de vulnerabilidade estrutural", "fatores de vulnerabilidade social"),
    ("impõem penalidades severas ao desenvolvimento cognitivo", "geram impactos negativos severos no aprendizado"),
    ("mitigam assimetrias de origem", "ajudam a reduzir essas desigualdades"),
    ("enderecem concomitantemente a qualificação", "unam a melhoria"),
    ("A formulação e a avaliação de políticas públicas educacionais no Brasil têm se amparado, historicamente, na observação de métricas descritivas e modelos correlacionais", "Historicamente, a criação e a avaliação de políticas públicas de educação no Brasil têm se baseado na análise de métricas descritivas e modelos de correlação"),
    ("não fornece uma resposta cabal à pergunta que deve orientar o investimento estatal", "não é suficiente para orientar o investimento público"),
    ("elevará endogenamente a proficiência de seus alunos", "aumentará de fato o aprendizado dos alunos"),
    ("farto capital cultural prévio", "capital cultural"),
    ("impor um controle arquiteturado", "exige um controle rigoroso"),
    ("destrinchar os determinantes", "entender os fatores"),
    ("sequelas residuais", "efeitos"),
    ("espinha dorsal de toda a estratégia", "principal base metodológica"),
    ("A barreira metodológica insuperável, cunhada como", "A grande dificuldade metodológica, chamada de"),
    ("condições de contorno francamente mais favoráveis", "condições de vida melhores"),
    ("bloquear todas as rotas backdoor", "bloquear todos esses caminhos alternativos"),
    ("consubstancia-se na probabilidade", "é a probabilidade calculada"),
    ("perfis demográficos francamente atípicos", "perfis incomuns"),
    ("esmagar o apanágio das transferências laborais", "evitar que a análise fosse distorcida pela tendência dos professores em mudar de escola"),
    ("pujança histórica", "peso histórico"),
    ("O Descalabro Sistêmico do Isolamento Pandêmico", "O Impacto da Pandemia de COVID-19"),
    ("recrudescimento súbito", "surgimento"),
    ("cataclisma pandêmico", "crise da pandemia"),
    ("sangria pública de foma aguda", "diferença de notas de forma aguda"),
    ("corolário fúnebre", "impacto severo"),
    ("dilaceramento existencial", "impacto desproporcional"),
    ("decantar e atestar as desigualdades", "confirmar que a desigualdade educacional começa cedo"),
    ("esquivando-se da armadilha", "evitando o erro"),
    ("imperiosamente à exclusividade", "unicamente na"),
    ("infância prefacial", "primeira infância"),
    ("falsas causalidades exigiu submeter à regressão o cômputo", "variáveis exigiu o uso no cálculo"),
    ("o baque independente atrelado às longas horas operárias", "o prejuízo gerado pela carga de trabalho"),
    ("abismo digital", "desigualdade digital"),
    ("fruição intra-residencial do recurso central", "ter e usar em casa um computador"),
    ("palhetas tácteis diminutas", "pequenas telas de celular"),
    ("suplantando por imensa margem a contribuição inicial", "superando o benefício"),
    ("lajotas dos gabinetes escolares", "gestão das escolas"),
    ("confluência transversal da prospecção causal sobre os oceanos de microdados", "análise combinada e cuidadosa das grandes bases de dados"),
    ("esvaem-se e confrontam-se diuturnamente perante exércitos marginais", "são muitas vezes superados por problemas graves"),
    ("chibata que extirpa as horas vagas", "obrigação que retira o tempo livre")
]

for old, new in replacements:
    text = text.replace(old, new)

with open("tcc.tex", "w", encoding="utf-8") as f:
    f.write(text)
