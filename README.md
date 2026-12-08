# RPG-Card-Maker

Criador de fichas de personagem de **Pathfinder 2e** no terminal. As classes e os arquétipos vêm de uma base local
gerada a partir do pacote [`pf2e-database`](https://www.npmjs.com/package/pf2e-database), então o app roda offline.

## Estrutura

```
rpg/
├── build_data/                # Pipeline isolado em Node.js (execução única)
│   ├── package.json
│   └── extract.js             # Extrai e limpa os dados do pf2e-database
├── data/                      # Base local (consumida pelo Python)
│   ├── classes.json           # gerado por extract.js (versionado)
│   ├── archetypes.json        # gerado por extract.js (versionado)
│   └── characters.json        # fichas criadas (criado no primeiro uso; ignorado pelo git)
├── python/                    # Núcleo 100% Python (MVC), sem dependências externas
│   ├── model/
│   │   ├── data_repository.py # Leitura e indexação de classes/arquétipos
│   │   └── model.py           # Character + CharacterRepository (persistência)
│   ├── view/
│   │   ├── utilities.py       # Helpers de input e limpeza de tela
│   │   ├── identity.py        # Nome, nível, altura, personalidade, passado
│   │   ├── roles.py           # Escolha e exibição de classes e arquétipos
│   │   └── view.py            # Menu principal e exibição das fichas
│   └── controller/
│       └── character.py       # Orquestra Model e View
├── main.py                    # Ponto de entrada
└── README.md
```

## Como usar

### 1. Gerar a base local (uma vez)

Requer Node.js 18+ e internet. Só é preciso repetir se quiser atualizar os dados.

```bash
cd build_data
npm install
npm run extract
```

Isso cria `data/classes.json` e `data/archetypes.json`. Se a extração reclamar do nome do dataset de feats,
use `node extract.js --feats-dataset=<nome>`. Depois de conferir que funciona, faça commit dos dois JSONs e do
`package-lock.json`: quem só quer usar o app não precisa de Node.

### 2. Rodar o app

Requer Python 3.9+. Não há dependências para instalar.

```bash
python main.py
```

Menu: adicionar, listar, navegar por classes/arquétipos, editar e remover personagens.
Ao escolher classe ou arquétipo, digite o número, o nome ou parte do nome; `?` lista todos.
Ao editar, Enter mantém o valor atual (e `none` remove o arquétipo).

## Formato dos dados

`data/classes.json`: lista de `{ name, hp, key_ability[], source, rarity, description }`.
`data/archetypes.json`: lista de `{ name, level, source, rarity, dedication_feat, description }`.
Um arquétipo é identificado pelo feat "Dedication" correspondente (o pf2e-database não tem dataset de arquétipos separado).

`data/characters.json`: lista de `{ name, level, height, personality, past, class, archetype }`.
Fichas antigas, sem nível/classe/arquétipo, continuam abrindo (nível 1, sem classe).
