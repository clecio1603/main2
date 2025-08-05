import mysql.connector
from mysql.connector import Error
from datetime import datetime
import sqlite3

class cosBUID:
    def __init__(self):
        self.credenciais = False
        self.inlog = False

    def connect_to_mysql(self):
        try:
            # Conectar ao MySQL
            conn = mysql.connector.connect(
                user="ian",
                password="ian140903",
                host="localhost",
                port="3306",
                database="diaslima"
            )

            print("Conexão ao MySQL estabelecida com sucesso!")
            return conn

        except Error as error:
            print(f"Erro ao conectar ao MySQL: {error}")
            return None

    def insert_into_clientes(self, criador, nome, cpf, senha, observacao):
        conn = self.connect_to_mysql()
        if conn is None:
            print("Não foi possível estabelecer conexão com o banco de dados.")
            return

        try:
            # Criar um cursor
            cursor = conn.cursor()

            # Comando SQL para inserir dados
            sql_insert_query = """
            INSERT INTO clientes (criador, nome, cpf, senha, observacao)
            VALUES (%s, %s, %s, %s, %s)
            """
            valores = (criador, nome, cpf, senha, observacao)

            # Executar o comando SQL
            cursor.execute(sql_insert_query, valores)

            # Confirmar a transação
            conn.commit()

            print("Dados inseridos com sucesso!")

        except Error as e:
            if e.errno == 1062:  # Código de erro para duplicidade
                print("Erro: CPF já existe na base de dados.")
            else:
                print(f"Erro ao inserir dados: {e}")

        finally:
            # Fechar o cursor e a conexão
            if conn.is_connected():
                cursor.close()
                conn.close()
                
    def consultar_usuario(self, login, senha):
        conn = self.connect_to_mysql()
        if conn is not None:
            try:
                cursor = conn.cursor()

                # Executar a consulta SQL
                cursor.execute('SELECT * FROM usuarios WHERE login = %s AND senha = %s', (login, senha))
                resultadox = cursor.fetchall()  # Usar fetchall() para obter todos os resultados

                # Fechar o cursor e a conexão
                cursor.close()
                conn.close()

                # Retornar o primeiro resultado encontrado como uma lista, se houver
                if resultadox:
                    resultado = list(resultadox[0])  # Converte a tupla para lista
                    self.credenciais = resultado
                    self.inlog = True
                    return True
                else:
                    return False  # Retorna False se nenhum usuário for encontrado

            except Error as error:
                print(f"Erro ao consultar usuário no MySQL: {error}")
                return False  # Retorna False em caso de erro
            
    def consultarclientes(self, tipo, texto):
        conn = self.connect_to_mysql()
        if conn is not None:
            try:
                cursor = conn.cursor()

                # Executar a consulta SQL de forma segura
                query = f'SELECT * FROM clientes WHERE {tipo} = %s'
                cursor.execute(query, (texto,))  # Passa o parâmetro como uma tupla

                resultadox = cursor.fetchall()  # Usar fetchall() para obter todos os resultados

                # Fechar o cursor e a conexão
                cursor.close()
                conn.close()

                # Converter os resultados de tuplas para listas
                if resultadox:
                    resultado = [list(row) for row in resultadox]  # Converte cada tupla em uma lista
                    return resultado
                else:
                    return []  # Retorna uma lista vazia se nenhum resultado for encontrado

            except Error as error:
                print(f"Erro ao consultar cliente no MySQL: {error}")
                return []  # Retorna uma lista vazia em caso de erro

    def atualizarsenha(self, novologin, novasenha):
        id = self.credenciais[0]
        conn = self.connect_to_mysql()
        if conn is not None:
            try:
                cursor = conn.cursor()
                if novasenha == '' and novologin == '':
                    print('Nenhum registro de login ou senha para atualizar')
                elif novasenha == '':
                    cursor.execute('UPDATE usuarios SET nome_completo = %s WHERE id = %s', (novologin, id))
                elif novologin == '':
                    cursor.execute('UPDATE usuarios SET senha = %s WHERE id = %s', (novasenha, id))
                else:
                    cursor.execute('UPDATE usuarios SET senha = %s, nome_completo = %s WHERE id = %s',
                                   (novasenha, novologin, id))

                conn.commit()
                print('Senha Atualizada com sucesso')

                # Fechar o cursor e a conexão
                cursor.close()
                conn.close()

            except Error as error:
                print(f"Erro ao atualizar senha no MySQL: {error}")

    def retorncred(self):
        return self.credenciais

    def deslog(self):
        self.inlog = False

    def insertregister(self, ip, user):
        c = datetime.now()
        conn = sqlite3.connect('config/regINLOG.db')
        cursor = conn.cursor()
        valor = [ip, c, user]
        cursor.execute('INSERT INTO usuarios (ip, horario, nome) VALUES (?, ?, ?)', valor)
        conn.commit()
        conn.close()
        print(f'Registro Inserido, Usuário: {user} / IP: {ip} / Data: {c}')

# Exemplo de uso da classe
if __name__ == "__main__":
    sistema = cosBUID()
    # Teste de conexão com MySQL
    sistema.connect_to_mysql()
