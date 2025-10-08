# Warny Palhares - Projeto Final
# Ficheiro: database_manager.py
#
# Professor, este ficheiro funciona como o "backend" da aplicação.
# A minha ideia foi centralizar aqui toda a lógica de interação com a
# base de dados, para que o código da interface ficasse mais limpo e organizado.

import sqlite3
from datetime import date, timedelta

DB_PATH = 'database/luxury_wheels.db'

# Criei esta função genérica para centralizar a conexão com a base de dados.
# Isto evita a repetição de código e torna a manutenção mais fácil.
def db_consulta(consulta, parametros=()):
    try:
        with sqlite3.connect(DB_PATH) as con:
            cursor = con.cursor()
            resultado = cursor.execute(consulta, parametros)
            con.commit()
        return resultado
    except sqlite3.Error as e:
        print(f"Ocorreu um erro no banco de dados: {e}")
        return None

# --- Funções para a Tabela de Utilizadores ---

def verificar_login(nome_utilizador, palavra_passe):
    query = "SELECT nome_completo FROM utilizadores WHERE nome_utilizador = ? AND palavra_passe = ?"
    parametros = (nome_utilizador, palavra_passe)
    resultado = db_consulta(query, parametros)
    return resultado.fetchone() if resultado else None

# --- Funções para a Tabela de Veículos ---

def adicionar_veiculo(tipo, marca, modelo, ano, placa, categoria, quantidade_pessoas, imagem_url, valor_diaria, dt_ult_revisao, dt_prox_revisao, dt_ult_legal, dt_prox_legal):
    status = "Disponível"
    query = '''
        INSERT INTO veiculos (tipo, marca, modelo, ano, placa, categoria, status, quantidade_pessoas, imagem_url, valor_diaria, data_ultima_revisao, data_proxima_revisao, data_ultima_legalizacao, data_proxima_legalizacao)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    '''
    parametros = (tipo, marca, modelo, ano, placa, categoria, status, quantidade_pessoas, imagem_url, valor_diaria, dt_ult_revisao, dt_prox_revisao, dt_ult_legal, dt_prox_legal)
    db_consulta(query, parametros)

def listar_veiculos():
    query = 'SELECT * FROM veiculos ORDER BY id DESC'
    resultado = db_consulta(query)
    return resultado.fetchall() if resultado else []

def buscar_veiculos_por_termo(termo):
    query = "SELECT * FROM veiculos WHERE marca LIKE ? OR modelo LIKE ? OR placa LIKE ?"
    parametro = f"%{termo}%"
    resultado = db_consulta(query, (parametro, parametro, parametro))
    return resultado.fetchall() if resultado else []

def eliminar_veiculo(id_veiculo):
    query = 'DELETE FROM veiculos WHERE id = ?'
    db_consulta(query, (id_veiculo,))

def buscar_veiculo_por_id(id_veiculo):
    query = 'SELECT * FROM veiculos WHERE id = ?'
    resultado = db_consulta(query, (id_veiculo,))
    return resultado.fetchone() if resultado else None

def atualizar_veiculo(id_veiculo, tipo, marca, modelo, ano, placa, categoria, quantidade_pessoas, imagem_url, valor_diaria, dt_ult_revisao, dt_prox_revisao, dt_ult_legal, dt_prox_legal):
    query = '''
        UPDATE veiculos
        SET tipo = ?, marca = ?, modelo = ?, ano = ?, placa = ?, categoria = ?, quantidade_pessoas = ?, imagem_url = ?, valor_diaria = ?, data_ultima_revisao = ?, data_proxima_revisao = ?, data_ultima_legalizacao = ?, data_proxima_legalizacao = ?
        WHERE id = ?
    '''
    parametros = (tipo, marca, modelo, ano, placa, categoria, quantidade_pessoas, imagem_url, valor_diaria, dt_ult_revisao, dt_prox_revisao, dt_ult_legal, dt_prox_legal, id_veiculo)
    db_consulta(query, parametros)

def atualizar_status_veiculo(id_veiculo, novo_status):
    query = 'UPDATE veiculos SET status = ? WHERE id = ?'
    db_consulta(query, (novo_status, id_veiculo))

# --- Funções para a Tabela de Clientes ---

def adicionar_cliente(nome, nif, telefone, email):
    query = 'INSERT INTO clientes (nome_completo, nif, telefone, email) VALUES (?, ?, ?, ?)'
    parametros = (nome, nif, telefone, email)
    db_consulta(query, parametros)

def listar_clientes():
    query = 'SELECT * FROM clientes ORDER BY id DESC'
    resultado = db_consulta(query)
    return resultado.fetchall() if resultado else []

def buscar_clientes_por_termo(termo):
    query = "SELECT * FROM clientes WHERE nome_completo LIKE ? OR nif LIKE ?"
    parametro = f"%{termo}%"
    resultado = db_consulta(query, (parametro, parametro))
    return resultado.fetchall() if resultado else []

def buscar_cliente_por_id(id_cliente):
    query = 'SELECT * FROM clientes WHERE id = ?'
    resultado = db_consulta(query, (id_cliente,))
    return resultado.fetchone() if resultado else None

def atualizar_cliente(id_cliente, nome, nif, telefone, email):
    query = 'UPDATE clientes SET nome_completo = ?, nif = ?, telefone = ?, email = ? WHERE id = ?'
    parametros = (nome, nif, telefone, email, id_cliente)
    db_consulta(query, parametros)

def eliminar_cliente(id_cliente):
    query = 'DELETE FROM clientes WHERE id = ?'
    db_consulta(query, (id_cliente,))

# --- Funções para a Tabela de Reservas ---

def adicionar_reserva(id_cliente, id_veiculo, data_inicio, data_fim, valor, forma_pagamento):
    status = "Ativa"
    query = 'INSERT INTO reservas (id_cliente, id_veiculo, data_inicio, data_fim, valor_total, status_reserva, forma_pagamento) VALUES (?, ?, ?, ?, ?, ?, ?)'
    parametros = (id_cliente, id_veiculo, data_inicio, data_fim, valor, status, forma_pagamento)
    db_consulta(query, parametros)
    atualizar_status_veiculo(id_veiculo, "Alugado")

# A consulta com JOIN permite mostrar dados mais amigáveis na interface, como o nome do cliente.
def listar_reservas_detalhadas():
    query = """
        SELECT r.id, c.nome_completo, v.marca, v.modelo, r.data_inicio, r.data_fim, r.valor_total, r.status_reserva, r.id_veiculo, r.forma_pagamento
        FROM reservas r
        JOIN clientes c ON r.id_cliente = c.id
        JOIN veiculos v ON r.id_veiculo = v.id
        ORDER BY r.data_inicio DESC
    """
    resultado = db_consulta(query)
    return resultado.fetchall() if resultado else []

def cancelar_reserva(id_reserva, id_veiculo):
    query_reserva = "UPDATE reservas SET status_reserva = 'Cancelada' WHERE id = ?"
    db_consulta(query_reserva, (id_reserva,))
    atualizar_status_veiculo(id_veiculo, "Disponível")

def buscar_reserva_por_id(id_reserva):
    query = "SELECT * FROM reservas WHERE id = ?"
    resultado = db_consulta(query, (id_reserva,))
    return resultado.fetchone() if resultado else None

def atualizar_reserva(id_reserva, id_cliente, id_veiculo, data_inicio, data_fim, valor, status, forma_pagamento):
    query = '''
        UPDATE reservas
        SET id_cliente = ?, id_veiculo = ?, data_inicio = ?, data_fim = ?, valor_total = ?, status_reserva = ?, forma_pagamento = ?
        WHERE id = ?
    '''
    parametros = (id_cliente, id_veiculo, data_inicio, data_fim, valor, status, forma_pagamento, id_reserva)
    db_consulta(query, parametros)
    novo_status = "Disponível" if status == "Cancelada" else "Alugado"
    atualizar_status_veiculo(id_veiculo, novo_status)

# --- Funções para o Dashboard e Lógicas de Negócio ---

# Função genérica para contar registos em qualquer tabela.
def contar_registos(tabela):
    query = f'SELECT COUNT(*) FROM {tabela}'
    resultado = db_consulta(query)
    return resultado.fetchone()[0] if resultado else 0

# Alimenta os painéis de alerta de Revisão e Legalização do dashboard.
def listar_veiculos_para_alerta(dias_ate_alerta, campo_data):
    data_limite = date.today() + timedelta(days=dias_ate_alerta)
    query = f"SELECT id, marca, modelo, {campo_data} FROM veiculos WHERE {campo_data} <= ? AND status = 'Disponível'"
    resultado = db_consulta(query, (data_limite.strftime('%Y-%m-%d'),))
    return resultado.fetchall() if resultado else []

# Alimenta o painel de veículos alugados, já com o cálculo dos dias restantes.
def listar_veiculos_alugados():
    query = """
        SELECT v.id, v.marca, v.modelo, r.data_fim, julianday(r.data_fim) - julianday('now') as dias_restantes
        FROM reservas r
        JOIN veiculos v ON r.id_veiculo = v.id
        WHERE r.status_reserva = 'Ativa' AND date(r.data_fim) >= date('now')
        ORDER BY dias_restantes ASC
    """
    resultado = db_consulta(query)
    return resultado.fetchall() if resultado else []

def ultimos_clientes_registados(n=5):
    query = 'SELECT * FROM clientes ORDER BY id DESC LIMIT ?'
    resultado = db_consulta(query, (n,))
    return resultado.fetchall() if resultado else []

def contagem_veiculos_por_tipo_categoria():
    query = 'SELECT tipo, categoria, COUNT(*) FROM veiculos WHERE status = "Disponível" GROUP BY tipo, categoria'
    resultado = db_consulta(query)
    return resultado.fetchall() if resultado else []

def reservas_mes_financeiro():
    mes_atual = date.today().strftime('%Y-%m')
    query = '''
        SELECT COUNT(*), IFNULL(SUM(valor_total),0)
        FROM reservas
        WHERE strftime('%Y-%m', data_inicio) = ?
    '''
    resultado = db_consulta(query, (mes_atual,))
    return resultado.fetchone() if resultado else (0, 0)