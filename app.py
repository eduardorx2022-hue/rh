import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("rh_secretaria.db")


def conectar_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def criar_tabelas(conn):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS funcionarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT UNIQUE NOT NULL,
            cargo TEXT NOT NULL,
            setor TEXT NOT NULL,
            data_admissao TEXT NOT NULL,
            salario REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            funcionario_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            data_ocorrencia TEXT NOT NULL,
            FOREIGN KEY(funcionario_id) REFERENCES funcionarios(id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()


def validar_data(data_str):
    try:
        datetime.strptime(data_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def cadastrar_funcionario(conn):
    print("\n=== Cadastro de Funcionário ===")
    nome = input("Nome completo: ").strip()
    cpf = input("CPF (somente números): ").strip()
    cargo = input("Cargo: ").strip()
    setor = input("Setor: ").strip()
    data_admissao = input("Data de admissão (dd/mm/aaaa): ").strip()
    salario_str = input("Salário base (R$): ").strip().replace(",", ".")

    if not all([nome, cpf, cargo, setor, data_admissao, salario_str]):
        print("[Erro] Todos os campos são obrigatórios.")
        return

    if not validar_data(data_admissao):
        print("[Erro] Data de admissão inválida.")
        return

    try:
        salario = float(salario_str)
        if salario < 0:
            raise ValueError
    except ValueError:
        print("[Erro] Salário inválido.")
        return

    try:
        conn.execute(
            """
            INSERT INTO funcionarios (nome, cpf, cargo, setor, data_admissao, salario)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (nome, cpf, cargo, setor, data_admissao, salario),
        )
        conn.commit()
        print("[Sucesso] Funcionário cadastrado.")
    except sqlite3.IntegrityError:
        print("[Erro] CPF já cadastrado.")


def listar_funcionarios(conn):
    print("\n=== Funcionários Cadastrados ===")
    rows = conn.execute(
        """
        SELECT id, nome, cpf, cargo, setor, data_admissao, salario
        FROM funcionarios
        ORDER BY nome
        """
    ).fetchall()

    if not rows:
        print("Nenhum funcionário cadastrado.")
        return

    for row in rows:
        print(
            f"ID: {row[0]} | Nome: {row[1]} | CPF: {row[2]} | "
            f"Cargo: {row[3]} | Setor: {row[4]} | Admissão: {row[5]} | "
            f"Salário: R$ {row[6]:.2f}"
        )


def buscar_funcionario(conn):
    termo = input("Digite nome ou CPF para busca: ").strip()
    if not termo:
        print("[Erro] Informe um termo para pesquisa.")
        return

    rows = conn.execute(
        """
        SELECT id, nome, cpf, cargo, setor, data_admissao, salario
        FROM funcionarios
        WHERE nome LIKE ? OR cpf LIKE ?
        ORDER BY nome
        """,
        (f"%{termo}%", f"%{termo}%"),
    ).fetchall()

    print("\n=== Resultado da Busca ===")
    if not rows:
        print("Nenhum registro encontrado.")
        return

    for row in rows:
        print(
            f"ID: {row[0]} | Nome: {row[1]} | CPF: {row[2]} | "
            f"Cargo: {row[3]} | Setor: {row[4]} | Admissão: {row[5]} | "
            f"Salário: R$ {row[6]:.2f}"
        )


def registrar_ocorrencia(conn):
    print("\n=== Registrar Ocorrência ===")
    listar_funcionarios(conn)

    funcionario_id = input("ID do funcionário: ").strip()
    tipo = input("Tipo (falta, licença, advertência, etc.): ").strip()
    descricao = input("Descrição: ").strip()
    data_ocorrencia = input("Data da ocorrência (dd/mm/aaaa): ").strip()

    if not all([funcionario_id, tipo, descricao, data_ocorrencia]):
        print("[Erro] Todos os campos são obrigatórios.")
        return

    if not funcionario_id.isdigit():
        print("[Erro] ID inválido.")
        return

    if not validar_data(data_ocorrencia):
        print("[Erro] Data inválida.")
        return

    existe = conn.execute(
        "SELECT 1 FROM funcionarios WHERE id = ?", (int(funcionario_id),)
    ).fetchone()

    if not existe:
        print("[Erro] Funcionário não encontrado.")
        return

    conn.execute(
        """
        INSERT INTO ocorrencias (funcionario_id, tipo, descricao, data_ocorrencia)
        VALUES (?, ?, ?, ?)
        """,
        (int(funcionario_id), tipo, descricao, data_ocorrencia),
    )
    conn.commit()
    print("[Sucesso] Ocorrência registrada.")


def listar_ocorrencias(conn):
    print("\n=== Histórico de Ocorrências ===")
    rows = conn.execute(
        """
        SELECT o.id, f.nome, o.tipo, o.descricao, o.data_ocorrencia
        FROM ocorrencias o
        JOIN funcionarios f ON f.id = o.funcionario_id
        ORDER BY o.data_ocorrencia DESC
        """
    ).fetchall()

    if not rows:
        print("Nenhuma ocorrência registrada.")
        return

    for row in rows:
        print(
            f"Ocorrência #{row[0]} | Funcionário: {row[1]} | Tipo: {row[2]} | "
            f"Data: {row[4]}\nDescrição: {row[3]}\n"
        )


def editar_salario(conn):
    print("\n=== Atualizar Salário ===")
    listar_funcionarios(conn)

    funcionario_id = input("ID do funcionário: ").strip()
    novo_salario_str = input("Novo salário (R$): ").strip().replace(",", ".")

    if not funcionario_id.isdigit():
        print("[Erro] ID inválido.")
        return

    try:
        novo_salario = float(novo_salario_str)
        if novo_salario < 0:
            raise ValueError
    except ValueError:
        print("[Erro] Salário inválido.")
        return

    cur = conn.execute(
        "UPDATE funcionarios SET salario = ? WHERE id = ?",
        (novo_salario, int(funcionario_id)),
    )
    conn.commit()

    if cur.rowcount == 0:
        print("[Erro] Funcionário não encontrado.")
    else:
        print("[Sucesso] Salário atualizado.")


def menu():
    print(
        """
=========================================
   Sistema de RH - Secretaria de Educação
=========================================
1 - Cadastrar funcionário
2 - Listar funcionários
3 - Buscar funcionário
4 - Registrar ocorrência
5 - Listar ocorrências
6 - Atualizar salário
0 - Sair
"""
    )


def main():
    conn = conectar_db()
    criar_tabelas(conn)

    while True:
        menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_funcionario(conn)
        elif opcao == "2":
            listar_funcionarios(conn)
        elif opcao == "3":
            buscar_funcionario(conn)
        elif opcao == "4":
            registrar_ocorrencia(conn)
        elif opcao == "5":
            listar_ocorrencias(conn)
        elif opcao == "6":
            editar_salario(conn)
        elif opcao == "0":
            print("Encerrando o sistema. Até logo!")
            conn.close()
            break
        else:
            print("[Erro] Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
