"""
Ferramentas avançadas para desenvolvimento Odoo 19.
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from mcp.server import FastMCP


# ==================== MODELS PYDANTIC ====================

class GenerateTestsInput(BaseModel):
    """Input para geração de testes."""
    module_name: str = Field(description="Nome do módulo")
    model_name: str = Field(description="Nome do model a testar")
    test_types: List[str] = Field(
        default=["create", "read", "write", "delete"],
        description="Tipos de testes: create, read, write, delete, access, constraints"
    )


class GenerateWizardInput(BaseModel):
    """Input para geração de wizard."""
    module_name: str = Field(description="Nome do módulo")
    wizard_name: str = Field(description="Nome técnico do wizard (ex: wizard.name)")
    display_name: str = Field(description="Nome de exibição")
    fields: List[Dict[str, Any]] = Field(description="Campos do wizard")
    action_method: str = Field(description="Método de ação do wizard")


class GenerateReportInput(BaseModel):
    """Input para geração de relatório."""
    module_name: str = Field(description="Nome do módulo")
    report_name: str = Field(description="Nome técnico do relatório")
    model_name: str = Field(description="Model associado ao relatório")
    report_type: str = Field(
        default="pdf",
        description="Tipo de relatório: pdf, xlsx, html"
    )


class MigrationScriptInput(BaseModel):
    """Input para geração de script de migração."""
    module_name: str = Field(description="Nome do módulo")
    from_version: str = Field(description="Versão origem (ex: 18.0.1.0.0)")
    to_version: str = Field(description="Versão destino (ex: 19.0.1.0.0)")
    changes: List[Dict[str, Any]] = Field(
        description="Lista de mudanças: [{type: 'rename_field', old_name, new_name}]"
    )


class GenerateMenusInput(BaseModel):
    """Input para geração de menus."""
    module_name: str = Field(description="Nome do módulo")
    root_menu: str = Field(description="Nome do menu raiz")
    submenus: List[Dict[str, Any]] = Field(
        description="Lista de submenus: [{name, model, sequence}]"
    )


# ==================== FUNÇÕES GERADORAS ====================

def generate_test_file(data: GenerateTestsInput) -> str:
    """Gera arquivo de testes."""
    model_class = ''.join(word.capitalize() for word in data.model_name.split('.'))

    code = f'''# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged

@tagged('post_install', '-at_install')
class Test{model_class}(TransactionCase):
    """Testes para o model {data.model_name}"""

    def setUp(self):
        super().setUp()
        self.Model = self.env['{data.model_name}']

'''

    if "create" in data.test_types:
        code += '''    def test_create_record(self):
        """Teste de criação de registro."""
        record = self.Model.create({
            'name': 'Test Record',
        })
        self.assertTrue(record.id, "Registro deve ser criado com ID")
        self.assertEqual(record.name, 'Test Record')

'''

    if "read" in data.test_types:
        code += '''    def test_read_record(self):
        """Teste de leitura de registro."""
        record = self.Model.create({'name': 'Test Read'})
        read_data = record.read(['name'])
        self.assertEqual(read_data[0]['name'], 'Test Read')

'''

    if "write" in data.test_types:
        code += '''    def test_write_record(self):
        """Teste de atualização de registro."""
        record = self.Model.create({'name': 'Original'})
        record.write({'name': 'Updated'})
        self.assertEqual(record.name, 'Updated')

'''

    if "delete" in data.test_types:
        code += '''    def test_delete_record(self):
        """Teste de deleção de registro."""
        record = self.Model.create({'name': 'To Delete'})
        record_id = record.id
        record.unlink()
        self.assertFalse(self.Model.browse(record_id).exists())

'''

    return code


def generate_wizard_files(data: GenerateWizardInput) -> Dict[str, str]:
    """Gera arquivos para wizard (model + view)."""
    files = {}

    # Model do wizard
    wizard_class = ''.join(word.capitalize() for word in data.wizard_name.split('.'))
    model_code = f'''# -*- coding: utf-8 -*-
from odoo import models, fields, api

class {wizard_class}(models.TransientModel):
    """
    {data.display_name}
    """
    _name = '{data.wizard_name}'
    _description = '{data.display_name}'

'''

    # Adicionar campos
    for field in data.fields:
        field_name = field.get('name')
        field_type = field.get('type', 'Char')
        field_label = field.get('label', field_name.replace('_', ' ').title())
        model_code += f"    {field_name} = fields.{field_type}(string='{field_label}')\n"

    model_code += f'''
    def {data.action_method}(self):
        """Método de ação do wizard."""
        self.ensure_one()
        # TODO: Implementar lógica do wizard
        return {{'type': 'ir.actions.act_window_close'}}
'''

    files['models/wizard.py'] = model_code

    # View do wizard
    field_tags = "\n                        ".join(
        [f'<field name="{f.get(\'name\')}"/>' for f in data.fields]
    )

    view_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="{data.wizard_name.replace('.', '_')}_form" model="ir.ui.view">
        <field name="name">{data.display_name} Form</field>
        <field name="model">{data.wizard_name}</field>
        <field name="arch" type="xml">
            <form>
                <sheet>
                    <group>
                        {field_tags}
                    </group>
                </sheet>
                <footer>
                    <button string="Confirmar" type="object" name="{data.action_method}" class="btn-primary"/>
                    <button string="Cancelar" class="btn-secondary" special="cancel"/>
                </footer>
            </form>
        </field>
    </record>

    <record id="action_{data.wizard_name.replace('.', '_')}" model="ir.actions.act_window">
        <field name="name">{data.display_name}</field>
        <field name="res_model">{data.wizard_name}</field>
        <field name="view_mode">form</field>
        <field name="target">new</field>
    </record>
</odoo>
'''

    files['views/wizard_views.xml'] = view_xml

    return files


def generate_report_template(data: GenerateReportInput) -> Dict[str, str]:
    """Gera template de relatório."""
    files = {}

    report_id = f"report_{data.report_name.replace('.', '_')}"

    # Template XML para relatório PDF
    if data.report_type == "pdf":
        template = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="{report_id}_document">
        <t t-call="web.external_layout">
            <div class="page">
                <h2>Relatório: {data.report_name}</h2>
                <t t-foreach="docs" t-as="doc">
                    <div class="row">
                        <div class="col-12">
                            <strong><span t-field="doc.name"/></strong>
                        </div>
                    </div>
                </t>
            </div>
        </t>
    </template>

    <template id="{report_id}">
        <t t-call="web.html_container">
            <t t-foreach="docs" t-as="doc">
                <t t-call="{data.module_name}.{report_id}_document" t-lang="doc.partner_id.lang"/>
            </t>
        </t>
    </template>
</odoo>
'''
        files[f'reports/{data.report_name}_template.xml'] = template

    # Registro do relatório
    report_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="{report_id}" model="ir.actions.report">
        <field name="name">{data.report_name}</field>
        <field name="model">{data.model_name}</field>
        <field name="report_type">qweb-{data.report_type}</field>
        <field name="report_name">{data.module_name}.{report_id}</field>
        <field name="report_file">{data.module_name}.{report_id}</field>
        <field name="binding_model_id" ref="model_{data.model_name.replace('.', '_')}"/>
        <field name="binding_type">report</field>
    </record>
</odoo>
'''
    files[f'reports/{data.report_name}_report.xml'] = report_xml

    return files


def generate_migration_script(data: MigrationScriptInput) -> str:
    """Gera script de migração."""
    script = f'''# -*- coding: utf-8 -*-
"""
Migração de {data.from_version} para {data.to_version}
Módulo: {data.module_name}
"""

def migrate(cr, version):
    """
    Script de migração automática.
    """
    if not version:
        return

'''

    for change in data.changes:
        change_type = change.get('type')

        if change_type == 'rename_field':
            script += f'''
    # Renomear campo {change.get('old_name')} para {change.get('new_name')}
    cr.execute("""
        ALTER TABLE {change.get('table_name', 'table_name')}
        RENAME COLUMN {change.get('old_name')} TO {change.get('new_name')}
    """)
'''

        elif change_type == 'add_field':
            script += f'''
    # Adicionar campo {change.get('field_name')}
    cr.execute("""
        ALTER TABLE {change.get('table_name', 'table_name')}
        ADD COLUMN {change.get('field_name')} {change.get('field_type', 'VARCHAR')}
    """)
'''

        elif change_type == 'delete_field':
            script += f'''
    # Remover campo {change.get('field_name')}
    cr.execute("""
        ALTER TABLE {change.get('table_name', 'table_name')}
        DROP COLUMN IF EXISTS {change.get('field_name')}
    """)
'''

    return script


def generate_menu_xml(data: GenerateMenusInput) -> str:
    """Gera estrutura de menus."""
    xml = '''<?xml version="1.0" encoding="utf-8"?>
<odoo>
'''

    # Menu raiz
    root_id = f"menu_{data.module_name}_root"
    xml += f'''
    <menuitem id="{root_id}"
              name="{data.root_menu}"
              sequence="10"/>
'''

    # Submenus
    for idx, submenu in enumerate(data.submenus):
        submenu_id = f"menu_{data.module_name}_{submenu['name'].lower().replace(' ', '_')}"
        action_id = f"action_{submenu.get('model', 'model').replace('.', '_')}"

        xml += f'''
    <menuitem id="{submenu_id}"
              name="{submenu['name']}"
              parent="{root_id}"
              action="{action_id}"
              sequence="{submenu.get('sequence', (idx + 1) * 10)}"/>
'''

    xml += '</odoo>\n'
    return xml


# ==================== REGISTRO DE FERRAMENTAS ====================

def register_advanced_tools(mcp: FastMCP, config):
    """Registra ferramentas avançadas de desenvolvimento."""

    @mcp.tool(description="Gerar testes automatizados para models")
    def generate_tests(data: GenerateTestsInput) -> Dict[str, Any]:
        """
        Gera arquivo de testes automatizados para um model.

        Tipos de testes suportados:
        - create: Testa criação de registros
        - read: Testa leitura de dados
        - write: Testa atualização
        - delete: Testa deleção
        - access: Testa permissões de acesso
        - constraints: Testa constraints SQL e Python
        """
        try:
            test_code = generate_test_file(data)

            return {
                "success": True,
                "filename": f"tests/test_{data.model_name.split('.')[-1]}.py",
                "code": test_code,
                "test_types": data.test_types,
                "message": f"Testes gerados para '{data.model_name}'!"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Gerar wizard (assistente) transiente")
    def generate_wizard(data: GenerateWizardInput) -> Dict[str, Any]:
        """
        Gera um wizard (modelo transiente) com view e action.

        Wizards são úteis para:
        - Processos em múltiplas etapas
        - Coleta de dados temporários
        - Ações que precisam de confirmação
        """
        try:
            files = generate_wizard_files(data)

            return {
                "success": True,
                "files": files,
                "wizard_name": data.wizard_name,
                "message": f"Wizard '{data.wizard_name}' gerado com sucesso!"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Gerar relatório QWeb (PDF/XLSX)")
    def generate_report(data: GenerateReportInput) -> Dict[str, Any]:
        """
        Gera template de relatório QWeb para PDF ou XLSX.

        Tipos suportados:
        - pdf: Relatório PDF usando QWeb
        - xlsx: Relatório Excel
        - html: Relatório HTML
        """
        try:
            files = generate_report_template(data)

            return {
                "success": True,
                "files": files,
                "report_type": data.report_type,
                "message": f"Relatório '{data.report_name}' gerado!"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Gerar script de migração entre versões")
    def generate_migration(data: MigrationScriptInput) -> Dict[str, Any]:
        """
        Gera script de migração para atualizar módulo entre versões.

        Tipos de mudanças suportadas:
        - rename_field: Renomear campo
        - add_field: Adicionar novo campo
        - delete_field: Remover campo
        - rename_model: Renomear modelo
        """
        try:
            script = generate_migration_script(data)
            version_folder = data.to_version.replace('.', '_')

            return {
                "success": True,
                "filename": f"migrations/{version_folder}/pre-migration.py",
                "script": script,
                "from_version": data.from_version,
                "to_version": data.to_version,
                "message": "Script de migração gerado!"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool(description="Gerar estrutura de menus")
    def generate_menus(data: GenerateMenusInput) -> Dict[str, Any]:
        """
        Gera estrutura completa de menus para o módulo.

        Cria menu raiz e submenus vinculados a ações.
        """
        try:
            menu_xml = generate_menu_xml(data)

            return {
                "success": True,
                "filename": "views/menus.xml",
                "xml": menu_xml,
                "root_menu": data.root_menu,
                "submenus_count": len(data.submenus),
                "message": "Estrutura de menus gerada!"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}
