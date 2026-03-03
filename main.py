from PySide6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox, QAbstractItemView
from PySide6.QtGui import QIcon, QBrush, QColor
from PySide6.QtCore import QPropertyAnimation, QEasingCurve
from cadastro import Ui_MainWindow
from icons import get_icon_path
from ui_funtions import consulta_cnpj
import db
import sys


def show_info(parent, title, message):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Information)
    msg.setStyleSheet("""
        QMessageBox { background-color: #1e1e1e; }
        QMessageBox QLabel { color: #ffffff; }
        QMessageBox QPushButton {
            background-color: #0055cc;
            color: #ffffff;
            border: none;
            border-radius: 5px;
            padding: 5px 15px;
            font-weight: bold;
        }
        QMessageBox QPushButton:hover { background-color: #0066ff; }
    """)
    msg.exec()


def show_warning(parent, title, message):
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Warning)
    msg.setStyleSheet("""
        QMessageBox { background-color: #1e1e1e; }
        QMessageBox QLabel { color: #ffffff; }
        QMessageBox QPushButton {
            background-color: #cc5500;
            color: #ffffff;
            border: none;
            border-radius: 5px;
            padding: 5px 15px;
            font-weight: bold;
        }
        QMessageBox QPushButton:hover { background-color: #ff6600; }
    """)
    msg.exec()


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.setWindowTitle("Apice - Sistema de Cadastro")
        
        icon_path = get_icon_path("menu2")
        appIcon = QIcon(icon_path) if icon_path else QIcon()
        self.setWindowIcon(appIcon)
        
        # Conexões de Menu
        self.btn_toggle.clicked.connect(self.LeftMenu)
        self.btn_home.clicked.connect(lambda: self.Pages.setCurrentWidget(self.pg_home))
        self.btn_cadastro.clicked.connect(lambda: self.Pages.setCurrentWidget(self.pg_cadastrar))
        self.btn_contato.clicked.connect(lambda: self.Pages.setCurrentWidget(self.pg_contatos))
        self.btn_sobre.clicked.connect(lambda: self.Pages.setCurrentWidget(self.pg_sobre))
        
        # Carregamento inicial de dados
        self.load_companies()
        self.load_clients()
        self.load_courses()

        # Conexões de Cadastro/Ações DB
        self.btn_cadastrar_empresal.clicked.connect(self.cadastrar_empresa)
        self.btn_cadastrar_clientes.clicked.connect(self.cadastrar_cliente)
        self.pushButton.clicked.connect(self.cadastrar_curso)
        
        # Conexões de Alteração e Exclusão (Empresas)
        self.btn_alterar.clicked.connect(self.alterar_empresa)
        self.btn_excluir.clicked.connect(self.excluir_empresa)
        self.tableWidget.itemClicked.connect(self.carregar_empresa_para_edicao)
        
        # Conexões de Alteração e Exclusão (Clientes)
        self.btn_excel_alterar_2.clicked.connect(self.alterar_cliente)
        self.btn_excel_excluir_2.clicked.connect(self.excluir_cliente)
        self.tableWidget_3.itemClicked.connect(self.carregar_cliente_para_edicao)
        
        # Buscas e Consultas
        self.btn_consultar_cpf_2.clicked.connect(self.consultar_cliente_cpf)
        self.cnpj_empresal.editingFinished.connect(self.consulta_api)
        self.btn_consultar_cnpj.clicked.connect(self.consultar_empresa_cnpj)
        
        # Conexões da aba de Cursos (Busca automática de nomes)
        if hasattr(self, 'cnpj_curso'):
            self.cnpj_curso.editingFinished.connect(self.consultar_curso_cnpj_cpf)
        if hasattr(self, 'cpf_curso'):
            self.cpf_curso.editingFinished.connect(self.consultar_curso_cnpj_cpf)

        # Exportações
        self.btn_excel.clicked.connect(self.export_all_excel)
        self.btn_excel_cliente_2.clicked.connect(self.export_all_excel)
        
        # Conexões da Tela de Cursos (Consulta/Edição)
        try:
            self.tableWidget_4.itemClicked.connect(self.carregar_curso_para_edicao)
            self.btn_excel_alterar_3.clicked.connect(self.alterar_curso)
            self.btn_excel_excluir_3.clicked.connect(self.excluir_curso)
            self.btn_excel_cliente_3.clicked.connect(self.export_all_excel)
            self.btn_consultar_id.clicked.connect(self.consultar_curso_por_cpf_cnpj)
        except Exception as e:
            print(f"Erro ao conectar botões da aba de cursos: {e}")

    def LeftMenu(self):
        width = self.left_container.width()
        newWidth = 200 if width == 9 else 9
        self.animation = QPropertyAnimation(self.left_container, b"maximumWidth")
        self.animation.setDuration(1000)
        self.animation.setStartValue(width)
        self.animation.setEndValue(newWidth)
        self.animation.setEasingCurve(QEasingCurve.InOutQuart)
        self.animation.start()

    def consulta_api(self):
        cnpj = self.cnpj_empresal.text().strip()
        if not cnpj:
            return

        campos = consulta_cnpj(cnpj)
        if not campos:
            return

        try:
            self.nome_empresal.setText(campos[0])
            self.logradouro_empresal.setText(campos[1])
            self.numero_empresal.setText(campos[2])
            self.complemento_empresal.setText(campos[3])
            self.bairro_empresal.setText(campos[4])
            self.municipio_empresal.setText(campos[5])
            self.uf__empresal.setText(campos[6])
            self.cep_empresal.setText(campos[7].replace('.', '').replace('-', ''))
            self.telefone_empresal.setText(campos[8].replace('(', '').replace('-', '').replace(')', ''))
            self.email_empresal.setText(campos[9])
        except IndexError:
            show_warning(self, "Aviso", "A API não retornou todos os campos necessários.")

    def cadastrar_empresa(self):
        try:
            cid = db.add_company(
                self.nome_empresal.text().strip(),
                self.cnpj_empresal.text().strip(),
                self.logradouro_empresal.text().strip(),
                self.numero_empresal.text().strip(),
                self.complemento_empresal.text().strip(),
                self.bairro_empresal.text().strip(),
                self.municipio_empresal.text().strip(),
                self.uf__empresal.text().strip(),
                self.cep_empresal.text().strip(),
                self.telefone_empresal.text().strip(),
                self.email_empresal.text().strip(),
            )
            if cid:
                show_info(self, "Sucesso", "Empresa cadastrada com sucesso!")
                for widget in [self.nome_empresal, self.cnpj_empresal, self.logradouro_empresal, 
                               self.numero_empresal, self.complemento_empresal, self.bairro_empresal, 
                               self.municipio_empresal, self.uf__empresal, self.cep_empresal, 
                               self.telefone_empresal, self.email_empresal]:
                    widget.clear()
                self.load_companies()
            else:
                show_warning(self, "Atenção", "Empresa já existe ou erro no cadastro.")
        except Exception as e:
            show_warning(self, "Erro", f"Erro ao cadastrar empresa: {e}")

    def cadastrar_cliente(self):
        try:
            rua_cliente = self.consultar_rua_cliente.text().strip() if hasattr(self, 'consultar_rua_cliente') else ''
            
            row = db.add_client(
                self.nome_cliente.text().strip(),
                self.cnf_cliente.text().strip(),
                self.line_id_empresa.text().strip(),
                self.email_cliente.text().strip(),
                self.cep_cliente.text().strip(),
                self.uf_empresa.text().strip(),
                self.telefone_empresa.text().strip(),
                self.complemento_cliente.text().strip(),
                self.bairro_cliente.text().strip(),
                self.municipio_cliente.text().strip(),
                self.numero_cliente.text().strip(),
                rua_cliente
            )
            show_info(self, "Sucesso", "Cliente cadastrado com sucesso!")
            
            for widget in [self.nome_cliente, self.cnf_cliente, self.line_id_empresa, self.email_cliente,
                           self.cep_cliente, self.uf_empresa, self.telefone_empresa, self.complemento_cliente,
                           self.bairro_cliente, self.municipio_cliente, self.numero_cliente]:
                widget.clear()
            if hasattr(self, 'consultar_rua_cliente'):
                self.consultar_rua_cliente.clear()
                
            self.load_clients()
        except Exception as e:
            show_warning(self, "Erro", f"Erro ao cadastrar cliente: {e}")

    def load_courses(self):
        rows = db.get_all_courses()
        try:
            self.tableWidget_4.setRowCount(0)
            self.tableWidget_4.setColumnCount(9)
            self.tableWidget_4.setHorizontalHeaderLabels([
                "ID", "NOME EMPRESA", "CNPJ EMPRESA ", "NOME FUNCIONARIO", "CPF FUNCIONARIO", 
                "CURSO ", "CARGA HORARIA", "INICIO", "TERMINO"
            ])
            
            for r_idx, r in enumerate(rows):
                self.tableWidget_4.insertRow(r_idx)
                nome_empresa = dict(r).get('nome_empresa', '') or ''
                nome_cliente = dict(r).get('nome_cliente', '') or ''
                
                values = [
                    r['id'], r['nome_empresa'], r['cnpj'], r['nome_cliente'],
                    r['code'], r['title'], r['duration'], 
                    dict(r).get('inicio', ''), dict(r).get('termino', '')
                ]
                for c_idx, val in enumerate(values):
                    item = QTableWidgetItem(str(val or ''))
                    self.tableWidget_4.setItem(r_idx, c_idx, item)
            
            self.tableWidget_4.setColumnHidden(0, True)
        except Exception as e:
            print(f"Erro ao carregar tabela de cursos: {e}")

    def cadastrar_curso(self):
        try:
            curso = self.curso.text().strip()
            # Limpa o CNPJ/CPF para garantir busca no DB
            cnpj = self.cnpj_curso.text().replace('.', '').replace('/', '').replace('-', '').strip()
            cpf = self.cpf_curso.text().replace('.', '').replace('-', '').strip()
            carga = self.cadastro_horario.text().strip()
            inicio = self.inicio.text().strip()
            termino = self.termino.text().strip()
            
            # Captura nomes direto das LineEdits (que são preenchidas pelo consultar_curso_cnpj_cpf)
            nome_empresa = self.nome_empresa_curso.text().strip()
            nome_cliente = self.nome_funcionario_curso.text().strip()
            
            # Fallback caso os campos estejam vazios mas o CPF/CNPJ preenchido
            if not nome_empresa and cnpj:
                res = db.get_company_by_cnpj(cnpj)
                if res: nome_empresa = res['nome']
            if not nome_cliente and cpf:
                res = db.get_client_by_cpf(cpf)
                if res: nome_cliente = res['nome']

            row = db.add_course(curso, cpf, cnpj, carga, inicio, termino, nome_empresa, nome_cliente)
            
            if row:
                show_info(self, "Sucesso", "Curso cadastrado com sucesso!")
                # Limpa os campos após sucesso
                for w in [self.curso, self.cnpj_curso, self.cpf_curso, self.cadastro_horario, 
                          self.inicio, self.termino, self.nome_empresa_curso, self.nome_funcionario_curso]:
                    w.clear()
                self.load_courses()
        except Exception as e:
            show_warning(self, "Erro", f"Erro ao cadastrar curso: {e}")

    def consultar_curso_cnpj_cpf(self):
        """Busca nomes de empresa e funcionário assim que o usuário digita o CNPJ/CPF"""
        cnpj = self.cnpj_curso.text().replace('.', '').replace('/', '').replace('-', '').strip()
        cpf = self.cpf_curso.text().replace('.', '').replace('-', '').strip()

        if cnpj:
            empresa = db.get_company_by_cnpj(cnpj)
            if empresa:
                self.nome_empresa_curso.setText(empresa['nome'])
        
        if cpf:
            cliente = db.get_client_by_cpf(cpf)
            if cliente:
                self.nome_funcionario_curso.setText(cliente['nome'])

    def carregar_curso_para_edicao(self):
        try:
            row = self.tableWidget_4.currentRow()
            if row < 0: return
            
            # IDs das colunas baseado no load_courses
            def get_t(col):
                item = self.tableWidget_4.item(row, col)
                return item.text() if item else ''

            self.nome_empresa_curso.setText(get_t(1))
            self.cnpj_curso.setText(get_t(2))
            self.nome_funcionario_curso.setText(get_t(3))
            self.cpf_curso.setText(get_t(4))
            self.curso.setText(get_t(5))
            self.cadastro_horario.setText(get_t(6))
            self.inicio.setText(get_t(7))
            self.termino.setText(get_t(8))
        except Exception as e:
            print(f"Erro ao carregar para edição: {e}")

    def alterar_curso(self):
        try:
            row = self.tableWidget_4.currentRow()
            if row < 0:
                show_warning(self, "Aviso", "Selecione um curso na tabela primeiro.")
                return
            
            id_ = int(self.tableWidget_4.item(row, 0).text())
            ok = db.update_course(
                id_,
                title=self.curso.text().strip(),
                cnpj=self.cnpj_curso.text().strip(),
                code=self.cpf_curso.text().strip(),
                duration=self.cadastro_horario.text().strip(),
                inicio=self.inicio.text().strip(),
                termino=self.termino.text().strip(),
                nome_empresa=self.nome_empresa_curso.text().strip(),
                nome_cliente=self.nome_funcionario_curso.text().strip()
            )
            
            if ok:
                show_info(self, "Sucesso", "Curso alterado!")
                self.load_courses()
        except Exception as e:
            show_warning(self, "Erro", f"Falha na alteração: {e}")

    def excluir_curso(self):
        try:
            row = self.tableWidget_4.currentRow()
            if row < 0:
                show_warning(self, "Aviso", "Selecione um curso na tabela.")
                return
            
            id_ = int(self.tableWidget_4.item(row, 0).text())
            reply = QMessageBox.question(self, 'Confirmação', 'Deseja excluir este curso?', QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                if db.delete_course(id_):
                    show_info(self, "Sucesso", "Curso removido.")
                    self.load_courses()
                    for w in [self.curso, self.cnpj_curso, self.cpf_curso, self.nome_empresa_curso, self.nome_funcionario_curso]:
                        w.clear()
        except Exception as e:
            print(f"Erro ao excluir curso: {e}")

    def consultar_curso_por_cpf_cnpj(self):
        """Busca todos os cursos com o mesmo CNPJ/CPF, move para o topo e destaca em amarelo"""
        valor = self.consultar_cpfoucnpj.text().strip()
        if not valor:
            show_warning(self, "Aviso", "Informe um CNPJ, CPF ou nome de empresa para consultar.")
            self.load_courses()
            return
        
        # Limpa formatação para comparação
        valor_limpo = valor.replace('.', '').replace('/', '').replace('-', '').strip().lower()
        
        if not valor_limpo:
            show_warning(self, "Aviso", "Valor inválido.")
            return
        
        # Coleta dados de todas as linhas da tabela
        dados_tabela = []
        linhas_encontradas_indices = []
        
        for row in range(self.tableWidget_4.rowCount()):
            # Armazena todos os dados da linha
            linha_dados = []
            for col in range(self.tableWidget_4.columnCount()):
                item = self.tableWidget_4.item(row, col)
                linha_dados.append(item.text() if item else '')
            dados_tabela.append(linha_dados)
            
            # Verifica se corresponde ao critério
            nome_empresa = linha_dados[1].lower() if len(linha_dados) > 1 else ''
            cnpj_tabela = linha_dados[2].replace('.', '').replace('/', '').replace('-', '').strip() if len(linha_dados) > 2 else ''
            cpf_tabela = linha_dados[4].replace('.', '').replace('-', '').strip() if len(linha_dados) > 4 else ''
            
            # Verifica correspondência: CNPJ, CPF ou nome da empresa (parcial)
            if valor_limpo == cnpj_tabela or valor_limpo == cpf_tabela or valor_limpo in nome_empresa:
                linhas_encontradas_indices.append(row)
        
        if not linhas_encontradas_indices:
            show_info(self, "Aviso", "Nenhum curso encontrado com esse CNPJ, CPF ou empresa.")
            self.load_courses()
            self.consultar_cpfoucnpj.clear()
            return
        
        # Reorganiza a tabela: encontradas no topo, ordenadas por nome da empresa e funcionário
        encontradas = [dados_tabela[i] for i in linhas_encontradas_indices]
        nao_encontradas = [dados_tabela[i] for i in range(len(dados_tabela)) if i not in linhas_encontradas_indices]
        
        # Ordena as encontradas por nome da empresa (coluna 1) e nome do funcionário (coluna 3)
        encontradas.sort(key=lambda x: (x[1].lower() if len(x) > 1 else '', x[3].lower() if len(x) > 3 else ''))
        
        # Combina: encontradas no topo + não encontradas embaixo
        dados_reordenados = encontradas + nao_encontradas
        
        # Reconstrói a tabela com a nova ordem
        self.tableWidget_4.setRowCount(0)
        cor_destaque = QBrush(QColor(255, 255, 0))  # Amarelo
        
        for row_idx, linha_dados in enumerate(dados_reordenados):
            self.tableWidget_4.insertRow(row_idx)
            for col_idx, valor_celula in enumerate(linha_dados):
                item = QTableWidgetItem(valor_celula)
                # Destaca em amarelo se está entre as encontradas
                if row_idx < len(encontradas):
                    item.setBackground(cor_destaque)
                self.tableWidget_4.setItem(row_idx, col_idx, item)
        
        # Esconde a coluna ID
        self.tableWidget_4.setColumnHidden(0, True)
        
        # Seleciona a primeira linha encontrada e carrega seus dados
        self.tableWidget_4.selectRow(0)
        self.tableWidget_4.scrollToItem(self.tableWidget_4.item(0, 0), QAbstractItemView.ScrollHint.EnsureVisible)
        self.carregar_curso_para_edicao()
        
        # Exibe mensagem informando quantos cursos foram encontrados
        quantidade = len(encontradas)
        msg = f"{quantidade} curso(s) encontrado(s)" if quantidade > 1 else f"1 curso encontrado"
        show_info(self, "Sucesso", msg)
        
        self.consultar_cpfoucnpj.clear()



    def limpar_destaques_tabela(self):
        """Remove destaques de todas as células da tabela de cursos"""
        cor_padrao = QBrush(QColor(255, 255, 255))  # Branco
        for row in range(self.tableWidget_4.rowCount()):
            for col in range(self.tableWidget_4.columnCount()):
                item = self.tableWidget_4.item(row, col)
                if item:
                    item.setBackground(cor_padrao)

    def limpar_destaques_tabela_clientes(self):
        """Remove destaques de todas as células da tabela de clientes"""
        cor_padrao = QBrush(QColor(255, 255, 255))  # Branco
        for row in range(self.tableWidget_3.rowCount()):
            for col in range(self.tableWidget_3.columnCount()):
                item = self.tableWidget_3.item(row, col)
                if item:
                    item.setBackground(cor_padrao)

    def limpar_destaques_tabela_empresas(self):
        """Remove destaques de todas as células da tabela de empresas"""
        cor_padrao = QBrush(QColor(255, 255, 255))  # Branco
        for row in range(self.tableWidget.rowCount()):
            for col in range(self.tableWidget.columnCount()):
                item = self.tableWidget.item(row, col)
                if item:
                    item.setBackground(cor_padrao)

    def consultar_empresa_cnpj(self):
        """Busca empresa por CNPJ e destaca em amarelo"""
        # Limpa destaques anteriores
        self.limpar_destaques_tabela_empresas()
        
        cnpj = self.lineedit_cnpj.text().strip()
        if not cnpj:
            show_warning(self, "Aviso", "Informe um CNPJ para consultar.")
            return
        
        # Limpa formatação para comparação
        cnpj_limpo = cnpj.replace('.', '').replace('/', '').replace('-', '').strip()
        
        if not cnpj_limpo:
            show_warning(self, "Aviso", "CNPJ inválido.")
            return
        
        # Procura na tabela pelo CNPJ (coluna 2)
        encontrado = False
        for row in range(self.tableWidget.rowCount()):
            item_cnpj = self.tableWidget.item(row, 2)
            if item_cnpj:
                cnpj_tabela = item_cnpj.text().replace('.', '').replace('/', '').replace('-', '').strip()
                if cnpj_limpo == cnpj_tabela:
                    self.tableWidget.selectRow(row)
                    
                    # Destaca a linha em amarelo
                    cor_destaque = QBrush(QColor(255, 255, 0))
                    for col in range(self.tableWidget.columnCount()):
                        item = self.tableWidget.item(row, col)
                        if item:
                            item.setBackground(cor_destaque)
                    
                    # Scroll para o item
                    self.tableWidget.scrollToItem(item_cnpj, QAbstractItemView.ScrollHint.EnsureVisible)
                    self.carregar_empresa_para_edicao()
                    encontrado = True
                    break
        
        if not encontrado:
            show_info(self, "Aviso", "CNPJ não encontrado.")
            self.lineedit_cnpj.clear()
        else:
            self.lineedit_cnpj.clear()



    def load_companies(self):
        rows = db.get_all_companies()
        self.tableWidget.setRowCount(0)
        self.tableWidget.setColumnCount(12)
        self.tableWidget.setHorizontalHeaderLabels([
            "ID", "NOME EMPRESA", "CNPJ", "RUA", "NUMERO",
            "COMPLEMENTO", "BAIRRO", "MUNICIPIO", "UF", "CEP", "TELEFONE", "EMAIL"
        ])
        for r_idx, r in enumerate(rows):
            self.tableWidget.insertRow(r_idx)
            values = [r['id'], r['nome'], r['cnpj'], r['logradouro'], r['numero'], 
                      r['complemento'], r['bairro'], r['municipio'], r['uf'], 
                      r['cep'], r['telefone'], r['email']]
            for c_idx, val in enumerate(values):
                self.tableWidget.setItem(r_idx, c_idx, QTableWidgetItem(str(val or '')))
        self.tableWidget.setColumnHidden(0, True)

    def load_clients(self):
        rows = db.get_all_clients()
        self.tableWidget_3.setRowCount(0)
        self.tableWidget_3.setColumnCount(13)
        self.tableWidget_3.setHorizontalHeaderLabels([
            "ID", "NOME CLIENTE", "CPF", "CNPJ EMPRESA ", "RUA", "NUMERO",
            "COMPLEMENTO", "BAIRRO", "MUNICIPIO", "UF", "CEP", "TELEFONE", "EMAIL"
        ])
        for r_idx, r in enumerate(rows):
            self.tableWidget_3.insertRow(r_idx)
            values = [r['id'], r['nome'], r['cpf'], r['cnpj'], r['logradouro'], 
                      r['numero'], r['complemento'], r['bairro'], r['municipio'], 
                      r['uf'], r['cep'], r['telefone'], r['email']]
            for c_idx, val in enumerate(values):
                self.tableWidget_3.setItem(r_idx, c_idx, QTableWidgetItem(str(val or '')))
        self.tableWidget_3.setColumnHidden(0, True)

    def export_all_excel(self):
        try:
            import pandas as pd
            df_clients = pd.DataFrame([dict(r) for r in db.get_all_clients()])
            df_companies = pd.DataFrame([dict(r) for r in db.get_all_companies()])
            df_courses = pd.DataFrame([dict(r) for r in db.get_all_courses()])

            out = 'export_all.xlsx'
            with pd.ExcelWriter(out, engine='openpyxl') as writer:
                df_clients.to_excel(writer, sheet_name='clients', index=False)
                df_companies.to_excel(writer, sheet_name='companies', index=False)
                df_courses.to_excel(writer, sheet_name='courses', index=False)
            show_info(self, 'Exportar', f'Arquivo gerado: {out}')
        except Exception as e:
            show_warning(self, 'Erro', f'Erro ao gerar Excel: {e}')

    def alterar_empresa(self):
        row = self.tableWidget.currentRow()
        if row < 0:
            show_info(self, "Aviso", "Selecione uma empresa na tabela.")
            return
        id_ = int(self.tableWidget.item(row, 0).text())
        ok = db.update_company(
            id_,
            nome=self.nome_empresal.text().strip(),
            cnpj=self.cnpj_empresal.text().strip(),
            logradouro=self.logradouro_empresal.text().strip(),
            numero=self.numero_empresal.text().strip(),
            complemento=self.complemento_empresal.text().strip(),
            bairro=self.bairro_empresal.text().strip(),
            municipio=self.municipio_empresal.text().strip(),
            uf=self.uf__empresal.text().strip(),
            cep=self.cep_empresal.text().strip(),
            telefone=self.telefone_empresal.text().strip(),
            email=self.email_empresal.text().strip(),
        )
        if ok:
            show_info(self, "Sucesso", "Empresa alterada!")
            self.load_companies()

    def excluir_empresa(self):
        row = self.tableWidget.currentRow()
        if row < 0: return
        id_ = int(self.tableWidget.item(row, 0).text())
        if db.delete_company(id_):
            show_info(self, "Sucesso", "Empresa excluída!")
            self.load_companies()

    def carregar_empresa_para_edicao(self):
        row = self.tableWidget.currentRow()
        if row < 0: return
        self.nome_empresal.setText(self.tableWidget.item(row, 1).text())
        self.cnpj_empresal.setText(self.tableWidget.item(row, 2).text())

    def consultar_cliente_cpf(self):
        """Busca cliente por CPF e destaca em amarelo"""
        # Limpa destaques anteriores
        self.limpar_destaques_tabela_clientes()
        
        cpf = self.lineedit_cpf_2.text().strip()
        if not cpf:
            show_warning(self, "Aviso", "Informe um CPF para consultar.")
            return
        
        # Limpa formatação para comparação
        cpf_limpo = cpf.replace('.', '').replace('-', '').strip()
        
        # Procura na tabela pelo CPF (coluna 2)
        encontrado = False
        for i in range(self.tableWidget_3.rowCount()):
            item_cpf = self.tableWidget_3.item(i, 2)
            if item_cpf:
                cpf_tabela = item_cpf.text().replace('.', '').replace('-', '').strip()
                if cpf_limpo == cpf_tabela:
                    self.tableWidget_3.selectRow(i)
                    
                    # Destaca a linha em amarelo
                    cor_destaque = QBrush(QColor(255, 255, 0))
                    for col in range(self.tableWidget_3.columnCount()):
                        item = self.tableWidget_3.item(i, col)
                        if item:
                            item.setBackground(cor_destaque)
                    
                    # Scroll para o item
                    self.tableWidget_3.scrollToItem(item_cpf, QAbstractItemView.ScrollHint.EnsureVisible)
                    self.carregar_cliente_para_edicao()
                    encontrado = True
                    break
        
        if not encontrado:
            show_info(self, "Aviso", "CPF não encontrado.")
            self.lineedit_cpf_2.clear()
        else:
            self.lineedit_cpf_2.clear()

    def carregar_cliente_para_edicao(self):
        row = self.tableWidget_3.currentRow()
        if row < 0: return
        self.nome_cliente.setText(self.tableWidget_3.item(row, 1).text())
        self.cnf_cliente.setText(self.tableWidget_3.item(row, 2).text())

    def alterar_cliente(self):
        row = self.tableWidget_3.currentRow()
        if row < 0: return
        id_ = int(self.tableWidget_3.item(row, 0).text())
        ok = db.update_client(id_, nome=self.nome_cliente.text().strip(), cpf=self.cnf_cliente.text().strip())
        if ok:
            show_info(self, "Sucesso", "Cliente alterado!")
            self.load_clients()

    def excluir_cliente(self):
        row = self.tableWidget_3.currentRow()
        if row < 0: return
        id_ = int(self.tableWidget_3.item(row, 0).text())
        if db.delete_client(id_):
            show_info(self, "Sucesso", "Cliente excluído!")
            self.load_clients()


if __name__ == "__main__":
    db.init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())