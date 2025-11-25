"""
MCP Server para Odoo 19 com ferramentas de desenvolvimento
"""

from typing import Any, Dict, Optional
from mcp.server import FastMCP

# Importar todas as ferramentas
from .tools.development import register_development_tools
from .tools.advanced import register_advanced_tools
from .tools.odoo_operations import register_odoo_operations
from .core.config import OdooConfig, get_config
from .core.logging_config import get_logger

logger = get_logger(__name__)

# Versão do servidor
SERVER_VERSION = "1.0.0"


class Odoo19MCPServer:
    """Servidor MCP para Odoo 19 com foco em desenvolvimento de módulos."""

    def __init__(self, config: Optional[OdooConfig] = None):
        """
        Inicializa o servidor MCP para Odoo 19.

        Args:
            config: Configuração opcional. Se não fornecida, carrega das variáveis de ambiente.
        """
        self.config = config or get_config()
        self.connection = None

        # Criar instância FastMCP
        self.app = FastMCP(
            name="odoo19-mcp-dev",
            instructions="MCP Server para desenvolvimento de módulos Odoo 19 com ferramentas de scaffolding e geração de código",
        )

        logger.info(f"Inicializado Odoo 19 MCP Development Server v{SERVER_VERSION}")

    def _register_tools(self):
        """Registra todas as ferramentas disponíveis."""
        # Registrar ferramentas de desenvolvimento
        register_development_tools(self.app, self.config)
        logger.info("Ferramentas de desenvolvimento registradas")

        # Registrar ferramentas avançadas
        register_advanced_tools(self.app, self.config)
        logger.info("Ferramentas avançadas registradas")

        # Registrar operações CRUD do Odoo
        register_odoo_operations(self.app, self.connection)
        logger.info("Operações CRUD do Odoo registradas")

    async def run_stdio(self):
        """Executa o servidor usando transporte stdio."""
        try:
            logger.info("Iniciando servidor MCP com transporte stdio...")
            self._register_tools()
            await self.app.run_stdio_async()
        except KeyboardInterrupt:
            logger.info("Servidor interrompido pelo usuário")
        except Exception as e:
            logger.error(f"Erro ao executar servidor: {e}")
            raise

    def run_stdio_sync(self):
        """Wrapper síncrono para run_stdio."""
        import asyncio
        asyncio.run(self.run_stdio())
