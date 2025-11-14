import sqlite3
from flask import g

DATABASE = 'hotel.db'

def conectar():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

def fechar(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def criar_tabela():
    con = conectar()
    cursor = con.cursor()

    sql_perfis = '''
    CREATE TABLE IF NOT EXISTS perfis (
        perfil_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_perfil TEXT NOT NULL
    );
    '''
    cursor.execute(sql_perfis)

    sql_usuarios = '''
    CREATE TABLE IF NOT EXISTS usuarios (
        id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_completo TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        senha_hash TEXT NOT NULL,
        perfil_id INTEGER NOT NULL,
        FOREIGN KEY(perfil_id) REFERENCES perfis(perfil_id)
    );
    '''
    cursor.execute(sql_usuarios)

    sql_tipos_quartos = '''
    CREATE TABLE IF NOT EXISTS tipos_quarto (
        id_tipo INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_tipo TEXT NOT NULL UNIQUE,
        capacidade_maxima INTEGER NOT NULL,
        preco_diaria_base REAL NOT NULL,
        descricao TEXT
    );
    '''
    cursor.execute(sql_tipos_quartos)

    sql_quartos = '''
    CREATE TABLE IF NOT EXISTS quartos (
        numero_quarto TEXT PRIMARY KEY,
        status_limpeza TEXT NOT NULL DEFAULT [translate:'Sujo'],
        localizacao TEXT,
        id_tipo INTEGER NOT NULL,
        FOREIGN KEY(id_tipo) REFERENCES tipos_quarto(id_tipo)
    );
    '''
    cursor.execute(sql_quartos)

    sql_hospedes = '''
    CREATE TABLE IF NOT EXISTS hospedes (
        id_hospede INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_completo TEXT NOT NULL,
        documento TEXT NOT NULL UNIQUE,
        telefone TEXT,
        email TEXT UNIQUE,
        id_usuario INTEGER,
        FOREIGN KEY(id_usuario) REFERENCES usuarios(id_usuario)
    );
    '''
    cursor.execute(sql_hospedes)

    sql_reservas = '''
    CREATE TABLE IF NOT EXISTS reservas (
        id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
        data_checkin DATE NOT NULL,
        data_checkout DATE NOT NULL,
        status_reserva TEXT NOT NULL,
        valor_total REAL NOT NULL,
        numero_quarto TEXT,
        id_hospede INTEGER NOT NULL,
        FOREIGN KEY(id_hospede) REFERENCES hospedes(id_hospede),
        FOREIGN KEY(numero_quarto) REFERENCES quartos(numero_quarto)
    );
    '''
    cursor.execute(sql_reservas)

    sql_servicos = '''
    CREATE TABLE IF NOT EXISTS servicos (
        id_servico INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_servico TEXT NOT NULL,
        preco REAL NOT NULL
    );
    '''
    cursor.execute(sql_servicos)

    sql_faturas = '''
    CREATE TABLE IF NOT EXISTS faturas (
        id_fatura INTEGER PRIMARY KEY AUTOINCREMENT,
        data_emissao DATETIME NOT NULL,
        valor_servicos REAL NOT NULL,
        valor_diarias REAL NOT NULL,
        status_pagamento VARCHAR(20) NOT NULL,
        id_reserva INTEGER NOT NULL,
        FOREIGN KEY(id_reserva) REFERENCES reservas(id_reserva)
    );
    '''
    cursor.execute(sql_faturas)

    sql_itens_fatura = '''
    CREATE TABLE IF NOT EXISTS itens_fatura (
        id_item INTEGER PRIMARY KEY AUTOINCREMENT,
        quantidade INTEGER NOT NULL,
        preco_unitario_registro REAL NOT NULL,
        data_consumo DATETIME NOT NULL,
        id_fatura INTEGER NOT NULL,
        id_servico INTEGER NOT NULL,
        FOREIGN KEY(id_fatura) REFERENCES faturas(id_fatura),
        FOREIGN KEY(id_servico) REFERENCES servicos(id_servico)
    );
    '''
    cursor.execute(sql_itens_fatura)

    cursor.execute("""INSERT OR IGNORE INTO perfis (perfil_id, nome_perfil) VALUES
                    (1, 'Administrador'),
                    (2, 'Recepcionista'),
                    (3, 'Camareira'),
                    (4, 'Hóspede')
                   """)

    cursor.execute("""INSERT OR IGNORE INTO quartos (numero_quarto, status_limpeza) VALUES
                   ('101', 'Sujo'),
                   ('102', 'Limpando'),
                   ('103', 'Limpo')
                   """)

    cursor.execute("""INSERT OR IGNORE INTO tipos_quarto (id_tipo, nome_tipo, capacidade_maxima, preco_diaria_base, descricao) VALUES
                   (1, 'Simples', 2, 100.00, 'Quarto simples'),
                   (2, 'Luxo', 4, 300.00, 'Quarto luxuoso'),
                   (3, 'Suíte Presidencial', 8, 750.00, 'Suíte')
                   """)

    cursor.execute("""INSERT OR IGNORE INTO reservas (id_reserva, status_reserva, data_checkin, data_checkout, valor_total, numero_quarto, id_hospede) VALUES
                    (1, 'Pendente', '2025-01-01', '2025-01-05', 500.00, '101', 1),
                    (2, 'Cancelada', '2025-02-01', '2025-02-04', 600.00, '102', 2),
                    (3, 'Em Estadia', '2025-03-01', '2025-03-10', 1200.00, '103', 3)
                   """)

    cursor.execute("""INSERT OR IGNORE INTO servicos (id_servico, nome_servico, preco) VALUES
                   (1, 'Minibar', 100.00),
                   (2, 'Lavanderia', 50.00),
                   (3, 'Café Extra', 10.00)
                   """)

    con.commit()
    cursor.close()
