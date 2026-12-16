🌐 **Disponível em:** 🇺🇸 [English](RELEASE_v1.1.0.md) | 🇧🇷 [Português (Brasil)](RELEASE_v1.1.0.pt-BR.md)

# Side Ops Manager v1.1.0

**Data de lançamento - 16 de dezembro de 2026**

Atualização focada em usabilidade, trazendo suporte completo ao idioma Inglês na interface gráfica, salvamento automático do idioma escolhido, ajuste visual nas tabelas e documentação bilíngue.

## ✨ Novidades da v1.1.0

### 🌐 Suporte completo a Inglês e Português (Brasil) na Interface
- ✅ **Inglês agora é o idioma padrão** ao abrir o programa pela primeira vez (ou quando ainda não há preferência salva).
- ✅ **Seletor dedicado `Interface:`** (`English` / `Português (Brasil)`) na barra de opções — separado da opção **Idioma das missões** (`Mission text language:`), que continua escolhendo apenas o idioma dos nomes e descrições extraídos dos arquivos `.mgsv`.
- ✅ **Preferência salva automaticamente:** o último idioma escolhido na interface é salvo em `"ui_lang"` no arquivo `side_ops_manager.json`, evitando que você precise trocar toda vez que abrir o programa.
- ✅ **Troca instantânea sem reiniciar:** ao mudar o idioma da interface, todos os textos, botões, filtros, colunas, tooltips, nomes/descrições de localidades, mensagens de status, caixas de diálogo e a janela **Conflitos / Trocar ID** são atualizados na hora.
- ✅ Tabela modular de traduções adicionada em `i18n.py`.

### 🎨 Ajustes Visuais na Interface
- ✅ Removido o espaço vazio de recuo de árvore no início da primeira coluna tanto na tabela principal de side ops quanto na tabela do verificador de conflitos (`setRootIsDecorated(False)` e `setIndentation(0)`), deixando as linhas alinhadas com o cabeçalho.

### 📚 Documentação
- ✅ **O `README.md` principal agora está em inglês**, com barra de idioma (`🌐 Available in: 🇺🇸 English | 🇧🇷 Português (Brasil)`) abrindo o `README.pt-BR.md`.
- ✅ Adicionada a seção **Contexto e Problema**, explicando o limite de slots do save (`TppDefine.QUEST_MAX`), como o patch do `InfQuest.lua` evita ter que apagar e recompilar mods no Snakebite e como o progresso salvo das missões desativadas é preservado.
- ✅ Adicionado aviso reforçado para não desativar parcialmente pacotes interdependentes (como a série `rlc_revenge_`, que causa erros `"SortByFlags ... Activable==nil"`).
- ✅ Adicionada explicação clara sobre o motivo de manter os `.mgsv` baixados em uma pasta no PC para exibir nomes, descrições e pacotes de origem.
- ✅ Notas de release organizadas na pasta `releases/` em Inglês e Português do Brasil (`RELEASE_v1.0.0` e `RELEASE_v1.1.0`).

## 📦 Atualizando a partir da v1.0.0

- **Executável (`SideOpsManager.exe`):** Substitua seu `SideOpsManager.exe` antigo pelo executável da v1.1.0. Suas configurações atuais em `side_ops_manager.json` são mantidas; o programa abrirá em Inglês por padrão e salvará caso você mude para `Português (Brasil)`.
- **Código-fonte:** Baixe/atualize os arquivos do repositório (incluindo o novo `i18n.py`) e execute `python side_ops_manager.py` (ou `iniciar.bat`).
- **Patch do `InfQuest.lua`:** Sem alterações em relação à v1.0.0 — não precisa reaplicar, a menos que você tenha atualizado o Infinite Heaven.

## 🙏 Créditos e Agradecimentos

- **Infinite Heaven mod** - O `InfQuest.lua` incluído é uma versão modificada do mod original
- Interface baseada em PyQt5

---

Para reportar bugs ou sugerir melhorias, abra uma issue no repositório.
