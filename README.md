# 📦 Extrator de Contexto de Projeto

Ferramenta visual para extrair o código-fonte de um projeto inteiro em um único arquivo de texto — pronto para colar no ChatGPT, Claude, ou qualquer LLM.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Plataforma-macOS%20%7C%20Windows-lightgrey)
![License](https://img.shields.io/badge/Licença-MIT-green)

## ✨ O que faz?

- 🗂️ Abre qualquer pasta de projeto e mostra a árvore de arquivos
- ☑️ Você escolhe quais arquivos incluir/excluir
- 📄 Gera um `.txt` ou `.md` com todo o código
- 📋 Copia direto para a área de transferência (sem salvar arquivo)
- 🔍 Busca e filtro por extensão
- ⚙️ Configuração de pastas e extensões ignoradas

## 📥 Download

Acesse a página de [**Releases**](../../releases/latest) e baixe o arquivo para seu sistema:

| Plataforma | Arquivo |
|---|---|
| 🍎 **macOS** | `Extrator-de-Contexto-macOS.zip` |
| 🪟 **Windows** | `Extrator-de-Contexto-Windows.zip` |

> **Não precisa instalar Python!** O executável já vem com tudo empacotado.

### Como usar após baixar

1. Descompacte o `.zip`
2. **macOS**: Abra o `Extrator de Contexto.app`
   - Na primeira vez: clique direito → **Abrir** (por causa do Gatekeeper da Apple)
3. **Windows**: Execute o `Extrator de Contexto.exe` dentro da pasta
   - Se o Windows Defender alertar: **Mais informações** → **Executar assim mesmo**

## 🚀 Como usar

1. **Cole o caminho** da pasta do projeto ou clique em **📂 Escolher pasta**
2. **Marque/desmarque** os arquivos que quer extrair na árvore
3. Escolha o formato (**Markdown** ou **Texto**)
4. Clique em **🚀 Extrair**
5. O resultado aparece na tela — clique em **📋 Copiar tudo**
6. Cole no ChatGPT, Claude, ou onde quiser!

## 🛠️ Rodando do código-fonte

Se preferir rodar direto pelo Python:

```bash
# Clone o repositório
git clone https://github.com/SEU_USUARIO/extract-project-context.git
cd extract-project-context

# Rode (Python 3.10+)
python main.py
```

## 📦 Gerando o executável localmente

```bash
pip install pyinstaller
./build.sh          # macOS/Linux
```

## 🏷️ Como criar uma nova release

Basta criar uma tag e dar push — o GitHub Actions faz o build e cria a release automaticamente:

```bash
git tag v1.0.0
git push origin v1.0.0
```

A release aparecerá em **Releases** com os executáveis para macOS e Windows.

## 📄 Licença

MIT — use como quiser.

