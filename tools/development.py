"""
Ferramentas de desenvolvimento para criação de módulos Odoo 19.
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from mcp.server import FastMCP
import json
from pathlib import Path


# ==================== MODELS PYDANTIC ====================

class ModuleScaffoldInput(BaseModel):
    """Input para scaffolding de módulo."""
    name: str = Field(description="Nome técnico do módulo (ex: library_management)")
    display_name: str = Field(description="Nome de exibição do módulo")
    description: str = Field(description="Descrição do módulo")
    author: str = Field(default="Your Company", description="Autor do módulo")
    category: str = Field(default="Uncategorized", description="Categoria do módulo")
    version: str = Field(default="19.0.1.0.0", description="Versão do módulo")
    depends: List[str] = Field(default=["base"], description="Dependências do módulo")
    license: str = Field(default="LGPL-3", description="Licença do módulo")


class ModelGenerateInput(BaseModel):
    """Input para geração de model."""
    module_name: str = Field(description="Nome do módulo onde criar o model")
    model_name: str = Field(description="Nome técnico do model (ex: library.book)")
    display_name: str = Field(description="Nome de exibição do model")
    description: str = Field(description="Descrição do model")
    inherit: Optional[str] = Field(default=None, description="Model a herdar (opcional)")
    fields: List[Dict[str, Any]] = Field(
        default=[],
        description="Lista de campos: [{name, type, label, required, ...}]"
    )


class ViewGenerateInput(BaseModel):
    """Input para geração de view."""
    module_name: str = Field(description="Nome do módulo")
    model_name: str = Field(description="Nome do model (ex: library.book)")
    view_type: str = Field(description="Tipo de view: tree, form, search, kanban, calendar, pivot, graph")
    view_name: str = Field(description="Nome da view")
    fields: List[str] = Field(description="Lista de campos a incluir na view")
    arch: Optional[str] = Field(default=None, description="Arquitetura XML customizada (opcional)")


class ControllerGenerateInput(BaseModel):
    """Input para geração de controller."""
    module_name: str = Field(description="Nome do módulo")
    controller_name: str = Field(description="Nome da classe do controller")
    routes: List[Dict[str, Any]] = Field(
        description="Lista de rotas: [{route, method, auth, type, ...}]"
    )


class SecurityGenerateInput(BaseModel):
    """Input para geração de arquivos de segurança."""
    module_name: str = Field(description="Nome do módulo")
    model_name: str = Field(description="Nome do model")
    groups: List[Dict[str, Any]] = Field(
        description="Lista de grupos: [{name, category, implied_ids}]"
    )
    access_rules: List[Dict[str, Any]] = Field(
        description="Regras de acesso: [{group, read, write, create, unlink}]"
    )


# ==================== FUNÇÕES AUXILIARES ====================

def generate_manifest(data: ModuleScaffoldInput) -> str:
    """Gera conteúdo do __manifest__.py"""
    return f'''# -*- coding: utf-8 -*-
{{
    'name': "{data.display_name}",
    'version': '{data.version}',
    'category': '{data.category}',
    'summary': "{data.description}",
    'description': """
{data.description}
    """,
    'author': "{data.author}",
    'website': "https://www.yourcompany.com",
    'license': '{data.license}',
    'depends': {data.depends},
    'data': [
        'security/ir.model.access.csv',
        # 'views/views.xml',
        # 'views/templates.xml',
    ],
    'demo': [
        # 'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}}
'''


def generate_init_py(models: List[str] = None, controllers: bool = False) -> str:
    """Gera conteúdo do __init__.py"""
    lines = ["# -*- coding: utf-8 -*-"]

    if models:
        lines.append("from . import models")
    if controllers:
        lines.append("from . import controllers")

    return "\n".join(lines) + "\n"


def generate_model_file(data: ModelGenerateInput) -> str:
    """Gera código Python para um model."""
    model_class = ''.join(word.capitalize() for word in data.model_name.split('.'))

    code = f'''# -*- coding: utf-8 -*-
from odoo import models, fields, api

class {model_class}(models.Model):
    """
    {data.description}
    """
    _name = '{data.model_name}'
    _description = '{data.display_name}'
'''

    if data.inherit:
        code += f"    _inherit = '{data.inherit}'\n"

    code += "\n"

    # Adicionar campos
    for field in data.fields:
        field_name = field.get('name')
        field_type = field.get('type', 'Char')
        field_label = field.get('label', field_name.replace('_', ' ').title())
        required = field.get('required', False)

        field_params = [f"string='{field_label}'"]
        if required:
            field_params.append("required=True")

        code += f"    {field_name} = fields.{field_type}({', '.join(field_params)})\n"

    return code


def generate_view_xml(data: ViewGenerateInput) -> str:
    """Gera XML para uma view."""
    view_id = f"{data.model_name.replace('.', '_')}_{data.view_type}_view"

    # Gerar arch baseado no tipo de view
    if data.arch:
        arch_content = data.arch
    else:
        if data.view_type == "tree":
            field_tags = "\n                ".join([f'<field name="{f}"/>' for f in data.fields])
            arch_content = f'''<tree>
                {field_tags}
            </tree>'''

        elif data.view_type == "form":
            field_tags = "\n                        ".join([f'<field name="{f}"/>' for f in data.fields])
            arch_content = f'''<form>
                <sheet>
                    <group>
                        {field_tags}
                    </group>
                </sheet>
            </form>'''

        elif data.view_type == "search":
            field_tags = "\n                ".join([f'<field name="{f}"/>' for f in data.fields])
            arch_content = f'''<search>
                {field_tags}
            </search>'''

        elif data.view_type == "kanban":
            arch_content = f'''<kanban>
                <field name="{data.fields[0] if data.fields else 'name'}"/>
                <templates>
                    <t t-name="kanban-box">
                        <div class="oe_kanban_global_click">
                            <div class="oe_kanban_details">
                                <strong><field name="{data.fields[0] if data.fields else 'name'}"/></strong>
                            </div>
                        </div>
                    </t>
                </templates>
            </kanban>'''

        else:
            arch_content = f"<{data.view_type}/>"

    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="{view_id}" model="ir.ui.view">
        <field name="name">{data.view_name}</field>
        <field name="model">{data.model_name}</field>
        <field name="arch" type="xml">
            {arch_content}
        </field>
    </record>
</odoo>
'''
    return xml


def generate_controller_file(data: ControllerGenerateInput) -> str:
    """Gera código Python para um controller."""
    code = f'''# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

class {data.controller_name}(http.Controller):
    """Controller para {data.controller_name}"""
'''

    for route in data.routes:
        route_path = route.get('route', '/')
        method = route.get('method', 'GET')
        auth = route.get('auth', 'user')
        route_type = route.get('type', 'http')

        code += f'''
    @http.route('{route_path}', type='{route_type}', auth='{auth}', methods=['{method}'])
    def {route.get('name', 'handler')}(self, **kwargs):
        """Handler para {route_path}"""
        return request.render('{data.module_name}.template_name', {{}})
'''

    return code


def generate_security_files(data: SecurityGenerateInput) -> Dict[str, str]:
    """Gera arquivos de segurança (groups.xml e ir.model.access.csv)."""
    files = {}

    # Gerar groups.xml
    groups_xml = '''<?xml version="1.0" encoding="utf-8"?>
<odoo>
'''
    for group in data.groups:
        group_id = group.get('id', group['name'].lower().replace(' ', '_'))
        groups_xml += f'''    <record id="{group_id}" model="res.groups">
        <field name="name">{group['name']}</field>
        <field name="category_id" ref="{group.get('category', 'base.module_category_hidden')}"/>
    </record>
'''
    groups_xml += '</odoo>\n'
    files['security/groups.xml'] = groups_xml

    # Gerar ir.model.access.csv
    csv_lines = ['id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink']
    model_id = data.model_name.replace('.', '_')

    for rule in data.access_rules:
        group_ref = rule.get('group', 'base.group_user')
        csv_lines.append(
            f"access_{model_id}_{rule.get('name', 'user')},"
            f"{data.model_name} {rule.get('name', 'user')},"
            f"model_{model_id},"
            f"{group_ref},"
            f"{1 if rule.get('read', True) else 0},"
            f"{1 if rule.get('write', False) else 0},"
            f"{1 if rule.get('create', False) else 0},"
            f"{1 if rule.get('unlink', False) else 0}"
        )

    files['security/ir.model.access.csv'] = '\n'.join(csv_lines) + '\n'

    return files


# ==================== REGISTRO DE FERRAMENTAS MCP ====================

def register_development_tools(mcp: FastMCP, config):
    """Registra todas as ferramentas de desenvolvimento no servidor MCP."""

    @mcp.tool(description="Criar estrutura completa de um novo módulo Odoo 19")
    def scaffold_module(data: ModuleScaffoldInput) -> Dict[str, Any]:
        """
        Cria a estrutura completa de um novo módulo Odoo 19.

        Retorna a estrutura de arquivos e seus conteúdos.
        """
        try:
            files = {}

            # Estrutura básica de diretórios
            structure = [
                f"{data.name}/",
                f"{data.name}/__init__.py",
                f"{data.name}/__manifest__.py",
                f"{data.name}/models/",
                f"{data.name}/models/__init__.py",
                f"{data.name}/views/",
                f"{data.name}/security/",
                f"{data.name}/security/ir.model.access.csv",
                f"{data.name}/data/",
                f"{data.name}/demo/",
                f"{data.name}/static/",
                f"{data.name}/static/description/",
                f"{data.name}/static/description/icon.png",
            ]

            # Gerar conteúdo dos arquivos
            files[f"{data.name}/__manifest__.py"] = generate_manifest(data)
            files[f"{data.name}/__init__.py"] = generate_init_py(models=["models"])
            files[f"{data.name}/models/__init__.py"] = "# -*- coding: utf-8 -*-\n"
            files[f"{data.name}/security/ir.model.access.csv"] = "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n"

            return {
                "success": True,
                "module_name": data.name,
                "structure": structure,
                "files": files,
                "message": f"Módulo '{data.name}' criado com sucesso! Estrutura pronta para Odoo 19."
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


    @mcp.tool(description="Gerar um novo model para módulo Odoo 19")
    def generate_model(data: ModelGenerateInput) -> Dict[str, Any]:
        """
        Gera um novo model Odoo com campos especificados.

        Retorna o código Python do model.
        """
        try:
            model_code = generate_model_file(data)
            filename = f"{data.model_name.split('.')[-1]}.py"

            return {
                "success": True,
                "filename": f"models/{filename}",
                "code": model_code,
                "model_name": data.model_name,
                "message": f"Model '{data.model_name}' gerado com sucesso!"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


    @mcp.tool(description="Gerar view XML para um model Odoo 19")
    def generate_view(data: ViewGenerateInput) -> Dict[str, Any]:
        """
        Gera uma view XML (tree, form, search, kanban, etc) para um model.

        Retorna o código XML da view.
        """
        try:
            view_xml = generate_view_xml(data)
            filename = f"{data.model_name.replace('.', '_')}_{data.view_type}.xml"

            return {
                "success": True,
                "filename": f"views/{filename}",
                "xml": view_xml,
                "view_type": data.view_type,
                "message": f"View '{data.view_type}' gerada com sucesso para '{data.model_name}'!"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


    @mcp.tool(description="Gerar controller HTTP para módulo Odoo 19")
    def generate_controller(data: ControllerGenerateInput) -> Dict[str, Any]:
        """
        Gera um controller HTTP com rotas especificadas.

        Retorna o código Python do controller.
        """
        try:
            controller_code = generate_controller_file(data)
            filename = f"{data.controller_name.lower()}.py"

            return {
                "success": True,
                "filename": f"controllers/{filename}",
                "code": controller_code,
                "controller_name": data.controller_name,
                "routes": [r.get('route') for r in data.routes],
                "message": f"Controller '{data.controller_name}' gerado com sucesso!"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


    @mcp.tool(description="Gerar arquivos de segurança (groups e access rights)")
    def generate_security(data: SecurityGenerateInput) -> Dict[str, Any]:
        """
        Gera arquivos de segurança: groups.xml e ir.model.access.csv

        Retorna os arquivos de segurança gerados.
        """
        try:
            security_files = generate_security_files(data)

            return {
                "success": True,
                "files": security_files,
                "model_name": data.model_name,
                "message": f"Arquivos de segurança gerados para '{data.model_name}'!"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


    @mcp.tool(description="Analisar estrutura de módulo existente no Odoo 19")
    def analyze_module_structure(module_name: str) -> Dict[str, Any]:
        """
        Analisa a estrutura de um módulo existente no Odoo 19.
        Verifica models, views, controllers, segurança, etc.

        Útil para entender módulos existentes ou validar estrutura.
        """
        try:
            # TODO: Implementar conexão real com Odoo para buscar informações do módulo
            return {
                "success": True,
                "module_name": module_name,
                "message": "Análise de módulo - implementação futura com conexão Odoo real",
                "note": "Esta ferramenta conectará ao Odoo 19 para buscar informações do módulo"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
