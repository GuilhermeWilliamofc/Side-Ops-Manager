🌐 **Disponível em:** 🇺🇸 [English](RELEASE_v1.0.0.md) | 🇧🇷 [Português (Brasil)](RELEASE_v1.0.0.pt-BR.md)

# Side Ops Manager v1.0.0

**Lançamento inicial - 15 de dezembro de 2026**

Gerenciador de side ops addon para Metal Gear Solid V: The Phantom Pain com Infinite Heaven.

## 🎯 O que é

O Side Ops Manager resolve o problema de limite de missões no save do MGSV quando você tem muitas side ops addon instaladas. Ele permite escolher quais missões o Infinite Heaven deve registrar, mantendo tudo dentro do `TppDefine.QUEST_MAX`.

## ✨ Funcionalidades

### Gerenciamento de Side Ops
- ✅ Visualização completa de todas as side ops addon instaladas
- ✅ Ativação/desativação individual de missões
- ✅ Exibição de nomes e descrições extraídos dos arquivos `.mgsv`
- ✅ Sistema de busca avançado (ID, nome, descrição, local, categoria, pacote)
- ✅ Calibração automática do limite via `ih_log.txt`
- ✅ Detecção de grupos interdependentes (evita bugs "SortByFlags ... Activable==nil")

### Detector e Corretor de Conflitos
- ✅ Verificação de conflitos de ID antes da instalação
- ✅ Comparação entre múltiplos arquivos `.mgsv` e side ops já instaladas
- ✅ Detecção de missões duplicadas com IDs diferentes
- ✅ Renumeração automática para IDs livres (faixa padrão: 30360-30399)
- ✅ Geração de arquivos `.mgsv` corrigidos com:
  - IDs renumerados
  - Hashes de texto recalculados (todos os idiomas)
  - `metadata.xml` atualizado
- ✅ Preservação dos arquivos originais

### Interface
- ✅ Suporte a Inglês (padrão) e Português (Brasil), salvando o último idioma escolhido
- ✅ Tema claro e escuro
- ✅ Tamanho de fonte ajustável
- ✅ Imagens temáticas do MGSV
- ✅ Painéis redimensionáveis
- ✅ Tooltips com texto completo
- ✅ Preferências salvas automaticamente

## 📦 Arquivos do Release

### Download

Escolha uma das opções abaixo:

#### Opção 1: Executável Standalone (Recomendado)
**📥 `SideOpsManager.exe`** - Não requer Python instalado
- Interface gráfica completa
- Pronto para usar
- Tamanho: ~XX MB

#### Opção 2: Código-Fonte
**📥 Source code (zip/tar.gz)** - Para desenvolvedores
- Requer Python 3.8+ e dependências
- Inclui todos os arquivos do projeto

---

## 📋 Requisitos

### Para o Executável (SideOpsManager.exe)
- ✅ Windows 7 ou superior
- ✅ Metal Gear Solid V: The Phantom Pain
- ✅ Infinite Heaven mod instalado
- ❌ **NÃO requer Python**

### Para o Código-Fonte
- Python 3.8 ou superior
- PyQt5 >= 5.15.11
- Pillow >= 10.0.0
- Metal Gear Solid V: The Phantom Pain
- Infinite Heaven mod instalado

## 🚀 Instalação

### Usando o Executável (Mais Fácil)

1. **Baixe o executável:**
   - Baixe `SideOpsManager.exe` desta página de release

2. **Aplique o patch no Infinite Heaven:**
   - Faça backup de `MGS_TPP\mod\modules\InfQuest.lua`
   - Substitua pelo `InfQuest.lua` incluído no release

3. **Execute:**
   - Clique duas vezes em `SideOpsManager.exe`
   - Pronto!

### Usando o Código-Fonte

1. **Baixe o código-fonte:**
   - Baixe `Source code (zip)` ou clone o repositório

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Aplique o patch no Infinite Heaven:**
   - Faça backup de `MGS_TPP\mod\modules\InfQuest.lua`
   - Substitua pelo `InfQuest.lua` incluído

4. **Execute:**
   ```bash
   python side_ops_manager.py
   ```
   Ou use `iniciar.bat` no Windows

## 📖 Uso Básico

1. Configure a pasta `MGS_TPP\mod` e a localização dos arquivos `.mgsv`
2. Clique em "Calibrar pelo ih_log.txt..." para ajustar o limite automaticamente
3. Desmarque as side ops que não quer ativar até "Excedem o limite" chegar a 0
4. Clique em "Salvar lista de desativadas"
5. Reinicie o jogo

## 🔍 Verificação de Conflitos

Antes de instalar novos pacotes de side ops:

1. Abra "Conflitos / Trocar ID..."
2. Selecione os arquivos `.mgsv` que pretende instalar
3. Verifique o resultado:
   - **VERDE** = Pode instalar normalmente
   - **VERMELHO** = Conflitos detectados, gere versão corrigida
   - **LARANJA** = Aviso de duplicatas ou verificação parcial
4. Se houver conflitos, clique em "Gerar .mgsv corrigidos"
5. Instale os arquivos corrigidos via Snakebite

## 🐛 Problemas Conhecidos

- O progresso salvo de missões renumeradas é perdido (a missão renumerada conta como nova)
- Alguns arquivos dentro dos pacotes podem referenciar o ID antigo (o programa alertará)
- O patch do `InfQuest.lua` precisa ser reaplicado ao atualizar o Infinite Heaven

## ⚠️ Avisos

- **SEMPRE faça backup** dos seus arquivos antes de usar
- Teste as side ops renumeradas no jogo após a instalação
- Verifique o `ih_log.txt` após salvar para confirmar que não há erros

## 🛠️ Notas Técnicas

- Usa os mesmos algoritmos de hash de texto que o jogo MGSV
- Suporta 8 idiomas de missão (eng, fre, ger, ita, jpn, por, rus, spa)
- Lista de desativadas salva em `MGS_TPP\mod\quests\ih_disabled_quests.lua`
- Backup automático em `ih_disabled_quests_backup.txt`

## 🙏 Créditos e Agradecimentos

- **Infinite Heaven mod** - O `InfQuest.lua` incluído é uma versão modificada do mod original
- Interface baseada em PyQt5

---

**Primeira versão estável - Testada com múltiplos pacotes de side ops addon**

Para reportar bugs ou sugerir melhorias, abra uma issue no repositório.
