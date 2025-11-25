"""
Entry point para o servidor MCP Odoo 19.
"""

import sys
import argparse
from .server import Odoo19MCPServer
from .core.logging_config import get_logger

logger = get_logger(__name__)


def main():
    """Função principal."""
    parser = argparse.ArgumentParser(
        description="Odoo 19 MCP Development Server - Ferramentas de desenvolvimento para Odoo 19"
    )
    parser.add_argument(
        "--version",
        action="version",
        version="odoo19-mcp-dev 1.0.0"
    )

    args = parser.parse_args()

    try:
        server = Odoo19MCPServer()
        server.run_stdio_sync()
    except KeyboardInterrupt:
        logger.info("Servidor finalizado")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Erro fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
