import sqlite3
import os


class Banco:

    def __init__(self):
        os.makedirs("banco", exist_ok=True)
        self.caminho = "banco/clientes.db"
        self.criar_tabela()

    def conectar(self):
        return sqlite3.connect(self.caminho)

    def criar_tabela(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_processo  TEXT UNIQUE,
                tem_processo     INTEGER DEFAULT 1,

                nome             TEXT NOT NULL,
                cpf              TEXT,
                rg               TEXT,

                telefone         TEXT,
                whatsapp         TEXT,
                email            TEXT,

                cep              TEXT,
                endereco         TEXT,
                numero           TEXT,
                bairro           TEXT,
                cidade           TEXT,
                estado           TEXT,

                status_processo  TEXT,
                observacoes      TEXT,

                data_cadastro    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conexao.commit()
        conexao.close()

    def inserir(self, cliente):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO clientes
            (numero_processo, tem_processo, nome, cpf, rg,
             telefone, whatsapp, email,
             cep, endereco, numero, bairro, cidade, estado,
             status_processo, observacoes)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            cliente.numero_processo,
            cliente.tem_processo,
            cliente.nome,
            cliente.cpf,
            cliente.rg,
            cliente.telefone,
            cliente.whatsapp,
            cliente.email,
            cliente.cep,
            cliente.endereco,
            cliente.numero,
            cliente.bairro,
            cliente.cidade,
            cliente.estado,
            cliente.status_processo,
            cliente.observacoes,
        ))

        conexao.commit()
        conexao.close()

    def atualizar(self, id_cliente, cliente):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE clientes SET
                numero_processo = ?,
                tem_processo    = ?,
                nome            = ?,
                cpf             = ?,
                rg              = ?,
                telefone        = ?,
                whatsapp        = ?,
                email           = ?,
                cep             = ?,
                endereco        = ?,
                numero          = ?,
                bairro          = ?,
                cidade          = ?,
                estado          = ?,
                status_processo = ?,
                observacoes     = ?
            WHERE id = ?
        """, (
            cliente.numero_processo,
            cliente.tem_processo,
            cliente.nome,
            cliente.cpf,
            cliente.rg,
            cliente.telefone,
            cliente.whatsapp,
            cliente.email,
            cliente.cep,
            cliente.endereco,
            cliente.numero,
            cliente.bairro,
            cliente.cidade,
            cliente.estado,
            cliente.status_processo,
            cliente.observacoes,
            id_cliente,
        ))

        conexao.commit()
        conexao.close()

    def listar_clientes(self, tem_processo=None):
        conexao = self.conectar()
        cursor = conexao.cursor()

        if tem_processo is None:
            cursor.execute("SELECT * FROM clientes ORDER BY nome")
        else:
            cursor.execute("SELECT * FROM clientes WHERE tem_processo = ? ORDER BY nome", (tem_processo,))

        clientes = cursor.fetchall()
        conexao.close()
        return clientes

    def buscar_por_nome(self, termo, tem_processo=None):
        conexao = self.conectar()
        cursor = conexao.cursor()

        if tem_processo is None:
            cursor.execute("""
                SELECT * FROM clientes
                WHERE (nome LIKE ? OR numero_processo LIKE ? OR cpf LIKE ?)
                ORDER BY nome
            """, (f"%{termo}%", f"%{termo}%", f"%{termo}%"))
        else:
            cursor.execute("""
                SELECT * FROM clientes
                WHERE tem_processo = ?
                  AND (nome LIKE ? OR numero_processo LIKE ? OR cpf LIKE ?)
                ORDER BY nome
            """, (tem_processo, f"%{termo}%", f"%{termo}%", f"%{termo}%"))

        clientes = cursor.fetchall()
        conexao.close()
        return clientes

    def buscar_por_id(self, id_cliente):
        conexao = self.conectar()
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (id_cliente,))
        cliente = cursor.fetchone()
        conexao.close()
        return cliente

    def excluir_cliente(self, id_cliente):
        conexao = self.conectar()
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))
        conexao.commit()
        conexao.close()
