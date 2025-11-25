# Guia de Instalação e Configuração - MCP Odoo 19

## 📋 Índice
- [Sobre o MCP Odoo 19](#sobre-o-mcp-odoo-19)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso no Claude Desktop](#uso-no-claude-desktop)
- [Ferramentas Disponíveis](#ferramentas-disponíveis)
- [Exemplos de Uso](#exemplos-de-uso)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Sobre o MCP Odoo 19

O **MCP Odoo 19** é um servidor MCP (Model Context Protocol) especializado em desenvolvimento de módulos para Odoo 19. Ele fornece ferramentas para:

- **Scaffolding de módulos**: Criação rápida da estrutura completa de novos módulos
- **Geração de código**: Models, views, controllers e arquivos de segurança
- **Operações CRUD**: Busca, criação, atualização e deleção de registros
- **Análise de estrutura**: Inspeção de módulos existentes

---

## 🔧 Pré-requisitos

Antes de começar, certifique-se de ter instalado:

1. **Python 3.8+**
   ```bash
   python --version  # Verificar versão
   ```

2. **Claude Desktop** instalado e configurado

3. **Acesso a uma instância Odoo 19** (local ou remota)

---

## 📦 Instalação

### 1. Clone ou baixe o repositório

```bash
cd ~/Desktop
git clone <url-do-repositorio> mcp-odoo
cd mcp-odoo/odoo19-mcp-dev
```

### 2. Crie um ambiente virtual (recomendado)

```bash
python -m venv venv

# Ativar no macOS/Linux:
source venv/bin/activate

# Ativar no Windows:
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install mcp fastmcp pydantic python-dotenv
```

---

## ⚙️ Configuração

### 1. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto (`mcp_odoo19/.env`):

```bash
# Configuração da conexão Odoo
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_database
ODOO_USER=admin
ODOO_PASSWORD=admin

# Ou use API Key (recomendado para produção):
# ODOO_API_KEY=sua_api_key_aqui

# Configurações opcionais
ODOO_MCP_LOG_LEVEL=INFO
ODOO_MCP_DEFAULT_LIMIT=10
ODOO_MCP_MAX_LIMIT=100
ODOO_MCP_TRANSPORT=stdio
ODOO_YOLO=off  # Opções: off, read, true
```

### 2. Configure o Claude Desktop

Edite o arquivo de configuração do Claude Desktop:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Adicione a seguinte configuração:

```json
{
  "mcpServers": {
    "odoo19-mcp-dev": {
      "command": "python",
      "args": [
        "-m",
        "mcp_odoo19"
      ],
      "cwd": "/Users/SEU_USUARIO/Desktop/mcp-odoo/odoo19-mcp-dev",
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "odoo_database",
        "ODOO_USER": "admin",
        "ODOO_PASSWORD": "admin",
        "ODOO_MCP_LOG_LEVEL": "INFO",
        "ODOO_YOLO": "off"
      }
    }
  }
}
```

**⚠️ Importante**:
- Substitua `/Users/SEU_USUARIO/Desktop/mcp-odoo/odoo19-mcp-dev` pelo caminho real do projeto no seu sistema
- Se estiver usando ambiente virtual, use o caminho completo do Python: `/caminho/para/venv/bin/python`
- Ajuste as credenciais do Odoo conforme sua instalação

### 3. Reinicie o Claude Desktop

Feche completamente o Claude Desktop e abra novamente para carregar as configurações.

---

## 🚀 Uso no Claude Desktop

Após a configuração, você pode usar o MCP Odoo 19 diretamente no Claude Desktop:

### Verificar conexão

```
Você está conectado ao servidor MCP Odoo 19?
```

### Criar um novo módulo

```
Crie um módulo Odoo chamado "library_management" para gerenciar uma biblioteca.
Use as ferramentas do MCP Odoo 19.
```

### Gerar um model

```
Gere um model "library.book" com os campos:
- title (Char)
- author (Char)
- isbn (Char)
- publication_date (Date)
```

---

## 🛠️ Ferramentas Disponíveis

O MCP Odoo 19 fornece as seguintes ferramentas:

### Ferramentas de Desenvolvimento

| Ferramenta | Descrição |
|------------|-----------|
| `scaffold_module` | Criar estrutura completa de um novo módulo Odoo 19 |
| `generate_model` | Gerar um novo model com campos especificados |
| `generate_view` | Gerar view XML (tree, form, search, kanban, etc) |
| `generate_controller` | Gerar controller HTTP com rotas |
| `generate_security` | Gerar arquivos de segurança (groups e access rights) |
| `analyze_module_structure` | Analisar estrutura de módulo existente |

### Operações CRUD do Odoo

| Ferramenta | Descrição |
|------------|-----------|
| `search_records` | Buscar registros no Odoo com filtros |
| `create_record` | Criar novo registro no Odoo |
| `update_record` | Atualizar registro existente |
| `delete_record` | Deletar registro do Odoo |
| `get_model_fields` | Obter campos e metadados de um modelo |
| `execute_method` | Executar método customizado em modelo |
| `list_models` | Listar todos os modelos disponíveis |

---

## 💡 Exemplos de Uso

### Exemplo 1: Criar módulo completo de gestão de biblioteca

```
Preciso criar um módulo completo para gerenciar uma biblioteca no Odoo 19.
O módulo deve se chamar "library_management" e incluir:

1. Model "library.book" com campos:
   - title (obrigatório)
   - author
   - isbn
   - publication_date
   - description

2. Views: tree, form e search
3. Permissões de segurança básicas

Use o MCP Odoo 19 para gerar tudo.
```

### Exemplo 2: Buscar parceiros (clientes)

```
Busque todos os parceiros (res.partner) no Odoo que tenham
"gmail.com" no email, limitado a 10 resultados.
```

### Exemplo 3: Gerar controller personalizado

```
Gere um controller "LibraryController" com duas rotas:
1. /library/books - GET - listar livros
2. /library/book/<int:book_id> - GET - detalhes de um livro
```

---

## 🐛 Troubleshooting

### Problema: MCP Odoo 19 não aparece no Claude Desktop

**Solução**:
1. Verifique se o caminho no `claude_desktop_config.json` está correto
2. Confirme que o Python está instalado e acessível
3. Reinicie completamente o Claude Desktop
4. Verifique os logs do Claude Desktop:
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`

### Problema: Erro de conexão com Odoo

**Solução**:
1. Verifique se a instância Odoo está rodando
2. Confirme as credenciais no `.env` ou `claude_desktop_config.json`
3. Teste a URL do Odoo no navegador
4. Verifique se o banco de dados existe

### Problema: Ferramentas não funcionam

**Solução**:
1. Verifique se todas as dependências foram instaladas:
   ```bash
   pip list | grep -E "mcp|fastmcp|pydantic"
   ```
2. Certifique-se de que o ambiente virtual está ativado
3. Consulte os logs para mensagens de erro detalhadas

### Problema: Modo YOLO não funciona

**Solução**:
1. Verifique se `ODOO_YOLO` está configurado corretamente (off/read/true)
2. Em modo YOLO, você precisa de credenciais válidas
3. Confirme se a instância Odoo aceita conexões XML-RPC diretas

---

## 📚 Recursos Adicionais

- [Documentação oficial do Odoo 19](https://www.odoo.com/documentation/19.0/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)

---

## 🤝 Suporte

Se encontrar problemas ou tiver dúvidas:

1. Verifique a seção [Troubleshooting](#troubleshooting)
2. Consulte os logs do sistema
3. Abra uma issue no repositório do projeto

---

## 📝 Notas Importantes

- **Segurança**: Nunca commite o arquivo `.env` com credenciais reais
- **Modo YOLO**: Use apenas em ambientes de desenvolvimento/teste
- **Backup**: Sempre faça backup antes de operações de escrita/deleção
- **Permissões**: Certifique-se de ter as permissões necessárias no Odoo

---

**Versão do Servidor**: 1.0.0
**Última Atualização**: Novembro 2024
