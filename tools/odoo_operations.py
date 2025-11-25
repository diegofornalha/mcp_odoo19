"""
Ferramentas para operações CRUD no Odoo 19.
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from mcp.server import FastMCP


# ==================== MODELS PYDANTIC ====================

class SearchRecordsInput(BaseModel):
    """Input para busca de registros."""
    model: str = Field(description="Nome do modelo (ex: res.partner)")
    domain: List[Any] = Field(default=[], description="Domínio de busca Odoo")
    fields: Optional[List[str]] = Field(default=None, description="Campos a retornar")
    limit: int = Field(default=80, description="Limite de registros")
    offset: int = Field(default=0, description="Offset para paginação")
    order: Optional[str] = Field(default=None, description="Ordenação (ex: 'name ASC')")


class CreateRecordInput(BaseModel):
    """Input para criação de registro."""
    model: str = Field(description="Nome do modelo")
    values: Dict[str, Any] = Field(description="Valores do registro")


class UpdateRecordInput(BaseModel):
    """Input para atualização de registro."""
    model: str = Field(description="Nome do modelo")
    record_id: int = Field(description="ID do registro")
    values: Dict[str, Any] = Field(description="Valores a atualizar")


class DeleteRecordInput(BaseModel):
    """Input para deleção de registro."""
    model: str = Field(description="Nome do modelo")
    record_id: int = Field(description="ID do registro")


class GetModelFieldsInput(BaseModel):
    """Input para obter campos de um modelo."""
    model: str = Field(description="Nome do modelo")


class ExecuteMethodInput(BaseModel):
    """Input para executar método customizado."""
    model: str = Field(description="Nome do modelo")
    method: str = Field(description="Nome do método")
    args: List[Any] = Field(default=[], description="Argumentos posicionais")
    kwargs: Dict[str, Any] = Field(default={}, description="Argumentos nomeados")


# ==================== REGISTRO DE FERRAMENTAS ====================

def register_odoo_operations(mcp: FastMCP, odoo_connection):
    """Registra ferramentas de operações CRUD no Odoo."""

    @mcp.tool(description="Buscar registros no Odoo com filtros")
    def search_records(data: SearchRecordsInput) -> Dict[str, Any]:
        """
        Busca registros no Odoo usando domínios de busca.

        Exemplos de domínio:
        - []: Busca todos os registros
        - [['name', 'ilike', 'test']]: Busca nome contendo 'test'
        - [['active', '=', True], ['company_id', '=', 1]]: Busca com múltiplas condições
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "count": 0,
                "records": [],
                "message": "Busca realizada (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Criar novo registro no Odoo")
    def create_record(data: CreateRecordInput) -> Dict[str, Any]:
        """
        Cria um novo registro no Odoo.

        Exemplo:
        model = "res.partner"
        values = {"name": "New Partner", "email": "partner@example.com"}
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "record_id": None,
                "message": "Registro criado (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Atualizar registro existente no Odoo")
    def update_record(data: UpdateRecordInput) -> Dict[str, Any]:
        """
        Atualiza um registro existente no Odoo.

        Exemplo:
        model = "res.partner"
        record_id = 42
        values = {"phone": "+1234567890"}
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "record_id": data.record_id,
                "message": "Registro atualizado (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Deletar registro do Odoo")
    def delete_record(data: DeleteRecordInput) -> Dict[str, Any]:
        """
        Deleta um registro do Odoo.

        ATENÇÃO: Esta operação é irreversível!
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "record_id": data.record_id,
                "message": "Registro deletado (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Obter campos e metadados de um modelo Odoo")
    def get_model_fields(data: GetModelFieldsInput) -> Dict[str, Any]:
        """
        Retorna informações sobre os campos de um modelo Odoo.

        Útil para descobrir quais campos estão disponíveis em um modelo.
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "fields": {},
                "message": "Campos obtidos (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Executar método customizado em modelo Odoo")
    def execute_method(data: ExecuteMethodInput) -> Dict[str, Any]:
        """
        Executa um método customizado em um modelo Odoo.

        Útil para chamar métodos específicos do negócio.

        Exemplo:
        model = "sale.order"
        method = "action_confirm"
        args = [order_id]
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "model": data.model,
                "method": data.method,
                "result": None,
                "message": "Método executado (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Listar todos os modelos disponíveis no Odoo")
    def list_models() -> Dict[str, Any]:
        """
        Lista todos os modelos disponíveis na instância Odoo.

        Útil para descobrir quais modelos você pode usar.
        """
        try:
            # TODO: Implementar conexão real com Odoo
            return {
                "success": True,
                "models": [],
                "count": 0,
                "message": "Modelos listados (implementar conexão Odoo real)"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
