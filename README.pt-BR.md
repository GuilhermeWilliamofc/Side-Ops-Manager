<div align="center">

<img src="images/side_ops_manager_logo.png" alt="Side Ops Manager Logo" width="200"/>

# Side Ops Manager

[![Latest Version](https://img.shields.io/github/v/release/GuilhermeWilliamofc/Side-Ops-Manager?include_prereleases&color=brightgreen)](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases)
[![Total Downloads](https://img.shields.io/github/downloads/GuilhermeWilliamofc/Side-Ops-Manager/v1.0.0/total?color=brightgreen&label=downloads)](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-brightgreen)](https://github.com/GuilhermeWilliamofc/side_ops_manager/blob/main/LICENSE)

🌐 **Disponível em:** 🇺🇸 [English](README.md) | 🇧🇷 [Português (Brasil)](README.pt-BR.md)

Gerenciador de side ops addon para Metal Gear Solid V: The Phantom Pain com Infinite Heaven.

</div>

![Menu - Modo Claro](screenshots/menu_light_mode.png)

## Contexto e Problema

O Metal Gear Solid V: The Phantom Pain possui um limite rígido no arquivo de save para a quantidade total de Side Ops registradas (`TppDefine.QUEST_MAX`, normalmente 250 slots, com as missões originais ocupando até o slot 168 — restando cerca de **81 vagas para addons**).

Quando você instala pelo Snakebite mais Side Ops addon do que cabe nesse limite:
- O Infinite Heaven registra apenas as primeiras missões até atingir `QUEST_MAX` (ordenadas pelo ID), enquanto o restante é ignorado ou gera erros de `ERROR QUEST_MAX` (`questIndex>TppDefine.QUEST_MAX`).
- Sem um gerenciador, a única forma de jogar o restante das missões é um processo manual repetitivo: jogar as primeiras missões instaladas, apagar os pacotes `.mgsv` no Snakebite, recompilar/reaplicar os mods do jogo, instalar as novas missões e repetir sempre que quiser alternar.

**Como o Side Ops Manager resolve isso:**
- Ele utiliza um patch leve no `InfQuest.lua` que lê uma lista de missões a serem ignoradas em `MGS_TPP\mod\quests\ih_disabled_quests.lua`.
- Você mantém **todos** os seus pacotes `.mgsv` instalados no Snakebite. Sempre que quiser escolher quais missões vão aparecer no jogo, basta marcar ou desmarcar na interface (sempre respeitando o limite `QUEST_MAX`) e clicar em **"Salvar lista de desativadas"**.
- As missões desativadas são ignoradas no carregamento — **sem precisar desinstalar ou recompilar o jogo no Snakebite** — e o patch ainda preserva o progresso salvo das missões desativadas temporariamente, restaurando-o quando você voltar a ativá-las.

## O que faz

O Side Ops Manager permite selecionar quais side ops addon o Infinite Heaven deve registrar, mantendo-se dentro do limite de missões do save do MGSV (`TppDefine.QUEST_MAX`).

**Principais funcionalidades:**

- Visualiza e gerencia todas as side ops addon instaladas
- Exibe nomes e descrições extraídos dos arquivos `.mgsv` (em qualquer um dos 8 idiomas suportados pelo jogo)
- Sistema de busca por ID, nome, descrição, local, categoria e pacote
- Detecta e resolve conflitos de ID entre pacotes
- Renumera automaticamente side ops em conflito
- Interface multilíngue (Inglês por padrão ou Português do Brasil, salvando automaticamente a última escolha)
- Interface com modo escuro/claro e fonte ajustável
- Verifica grupos de missões interdependentes (evita bugs do tipo "SortByFlags ... Activable==nil")

![Menu - Modo Escuro](screenshots/menu_dark_mode.png)

## Detector de Conflitos

A ferramenta inclui um verificador avançado de conflitos de ID:

### Sem conflitos
![Verificador - Sem Conflitos](screenshots/side_op_no_conflicts.png)

### Com conflitos detectados
![Verificador - Conflitos Encontrados](screenshots/side_op_conflicts.png)

O sistema:
- Compara IDs entre arquivos `.mgsv` antes da instalação
- Detecta missões duplicadas com IDs diferentes
- Renumera automaticamente para o próximo ID disponível (padrão: faixa 30360-30399)
- Recalcula todos os hashes de texto para todos os idiomas
- Gera novos arquivos `.mgsv` corrigidos sem alterar os originais
- Atualiza o `metadata.xml` automaticamente

## Download e Instalação

### Opção 1: Executável Pronto (Recomendado)

**Mais fácil e rápido - não requer Python instalado**

1. **Baixe o executável:**
   - Acesse a página de [Releases](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases)
   - Baixe o arquivo `SideOpsManager.exe` da versão mais recente

2. **Aplique o patch no Infinite Heaven:**
   - Faça backup do arquivo `MGS_TPP\mod\modules\InfQuest.lua`
   - Substitua pelo `InfQuest.lua` incluído no release
   - Este arquivo modificado lê a lista de side ops desativadas de `MGS_TPP\mod\quests\ih_disabled_quests.lua`

3. **Execute:**
   - Clique duas vezes em `SideOpsManager.exe`
   - Pronto para usar!

### Opção 2: Executar do Código-Fonte

**Para desenvolvedores ou quem prefere rodar via Python**

**Requisitos:**
- Python 3.8 ou superior
- PyQt5 >= 5.15.11
- Pillow >= 10.0.0

**Instalação:**

1. **Clone o repositório:**
```bash
git clone https://github.com/GuilhermeWilliamofc/Side-Ops-Manager.git
cd Side-Ops-Manager
```

2. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

3. **Aplique o patch no Infinite Heaven:**
   - Faça backup do arquivo `MGS_TPP\mod\modules\InfQuest.lua`
   - Substitua pelo `InfQuest.lua` incluído neste repositório

**Executar:**
```bash
python side_ops_manager.py
```
Ou use o `iniciar.bat` no Windows.

## Uso

1. **Inicie o programa** (executável ou script Python)

2. **Configure os caminhos:**
   - **Pasta MGS_TPP\mod:** Selecione a pasta `mod` do seu jogo (que contém a subpasta `quests`).
   - **Pastas / arquivos .mgsv:** Mantenha os arquivos `.mgsv` que você baixou salvos no PC (por exemplo, em uma pasta reservada para os mods) e aponte este campo para essa pasta ou arquivos.
     > [!NOTE]
     > **Por que manter os `.mgsv`?** Essa opção serve exclusivamente para enriquecer a lista com **nome oficial da missão, descrição e pacote (`.mgsv`) de origem**, lidos diretamente dos blocos de idioma (`.lng2` dentro dos `.fpk`) de cada `.mgsv` (já que o Snakebite empacota esses textos nos `.dat` do jogo ao instalar). Se esse campo ficar vazio ou sem os `.mgsv`, o programa continua funcionando, mas lê apenas o que existe nos arquivos `MGS_TPP\mod\quests\*.lua`: você verá somente o ID, o fallback `(sem nome) <nome_do_fpk>`, localização e categoria, ficando com as colunas **Descrição e Pacote em branco**.

3. **Calibre o limite:**
   - Clique em "Calibrar pelo ih_log.txt..." e selecione o arquivo `ih_log.txt`
   - O programa ajustará automaticamente o slot inicial e o `QUEST_MAX`

4. **Gerencie as side ops:**
   - Desmarque as missões que não quer ativar
   - O contador "Excedem o limite" mostra quantas missões precisam ser desativadas
   - Use "Desativar excedentes do limite" para ajuste automático
   - Clique em "Salvar lista de desativadas"

5. **Reinicie o jogo:**
   - Verifique o `ih_log.txt` para confirmar: deve aparecer "disabled by ih_disabled_quests" e nenhum "ERROR QUEST_MAX"

### Verificação de Conflitos

1. Clique em "Conflitos / Trocar ID..."
2. Selecione os arquivos `.mgsv` que pretende instalar
3. O programa mostrará:
   - **VERDE:** Sem conflitos, pode instalar normalmente
   - **VERMELHO:** Conflitos detectados, gere a versão corrigida
   - **LARANJA:** Verificação parcial ou missões duplicadas encontradas
4. Para conflitos, ajuste os IDs sugeridos se necessário
5. Clique em "Gerar .mgsv corrigidos" e escolha onde salvar
6. Instale os novos arquivos via Snakebite

## Recursos Avançados

### Grupos Interdependentes (Não desative parcialmente missões em pacote)

> [!WARNING]
> **Evite desativar apenas parte das missões de um pacote ou série interdependente.** Algumas Side Ops são consultadas em conjunto por scripts do Infinite Heaven ou do próprio mod (via `TppQuest.IsCleard`). Um exemplo clássico é o pacote **`rlc_revenge_`** (`rlc_revenge_q30325` a `q30329`): ao remover apenas parte dessas missões da lista ativa, o jogo recebe `nil` para as missões ausentes e passa a exibir erros do tipo `"SortByFlags ... Activable==nil"` na tela.

- O Side Ops Manager trata automaticamente grupos interdependentes conhecidos (como `rlc_revenge_`) como um bloco único (**tudo-ou-nada**) ao ativar, desativar, abrir ou salvar.
- Se outro pacote de missões gerar `"SortByFlags ... Activable==nil"` após você desativar alguma missão dele, clique em **"Calibrar pelo ih_log.txt..."**: o programa lê as ocorrências de `IsCleard ...: nil` no `ih_log.txt` e reativa automaticamente essas missões consultadas para que você desative outras missões independentes no lugar.

### Interface Customizável

- Alterne o idioma da interface entre **English** (padrão) e **Português (Brasil)** (separado do seletor de idioma dos textos das missões)
- Alterne entre modo claro e escuro
- Ajuste o tamanho da fonte
- Arraste a divisória para redimensionar painéis
- Passe o mouse sobre nomes/descrições para ver o texto completo
- As preferências são salvas automaticamente em `side_ops_manager.json`

## Estrutura de Arquivos

```
side_ops_manager/
├── side_ops_manager.py       # Programa principal
├── qt_interface.py           # Interface PyQt5
├── i18n.py                   # Traduções da interface (EN / PT-BR)
├── InfQuest.lua              # InfQuest.lua modificado (patch para IH)
├── requirements.txt          # Dependências Python
├── iniciar.bat               # Atalho de inicialização (Windows)
├── images/                   # Recursos visuais
│   ├── side_ops_manager_logo.png
│   ├── icon.ico
│   ├── background_light_mode.png
│   └── background_dark_mode.png
└── screenshots/              # Capturas de tela para documentação
```

## Notas Técnicas

- Os nomes e descrições são extraídos dos arquivos `.mgsv` usando os mesmos hashes de texto que o jogo utiliza
- A lista de side ops desativadas é gravada em `MGS_TPP\mod\quests\ih_disabled_quests.lua`
- O backup é salvo como `ih_disabled_quests_backup.txt`
- O progresso salvo de missões renumeradas é perdido (a missão renumerada conta como nova)

## Localidades Suportadas

O programa reconhece e exibe nomes legíveis para as seguintes localidades do MGSV:

- África Central (MAFR)
- Afeganistão (AFGH)
- Mother Base (MTBS)
- Savannah/MG Survive (SSAV)
- Guantánamo (GNTN)
- Chipre (CYPR)
- Old Mother Base (OMBS)
- Quarentena (MBQF)
- E outras...

## Avisos Importantes

- Sempre faça backup dos seus arquivos antes de usar o programa
- O patch do `InfQuest.lua` precisa ser reaplicado se você atualizar o Infinite Heaven
- Teste as side ops renumeradas no jogo após a instalação
- Alguns arquivos dentro dos pacotes podem referenciar o ID antigo (o programa alertará)

## Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## Créditos

- **Infinite Heaven mod** - O `InfQuest.lua` incluído é uma versão modificada do mod original
- Interface baseada em PyQt5
