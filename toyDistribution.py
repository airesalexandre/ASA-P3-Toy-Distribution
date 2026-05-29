import sys
from pulp import *

def ler_input_stdin():
    # Ler entrada do stdin
    input_data = sys.stdin.read().strip().split('\n')
    
    # Processar a primeira linha
    n_fabricas, n_paises, n_criancas = map(int, input_data[0].split())
    
    # Processar fábricas
    fabricas = []
    for i in range(1, n_fabricas + 1):
        fabricas.append(tuple(map(int, input_data[i].split())))
    
    # Processar países
    paises = []
    for i in range(n_fabricas + 1, n_fabricas + n_paises + 1):
        paises.append(tuple(map(int, input_data[i].split())))
    
    # Processar pedidos
    pedidos = []
    for i in range(n_fabricas + n_paises + 1, len(input_data)):
        pedidos.append(tuple(map(int, input_data[i].split())))
    
    return {
        "n_fabricas": n_fabricas,
        "n_paises": n_paises,
        "n_criancas": n_criancas,
        "fabricas": fabricas,
        "paises": paises,
        "pedidos": pedidos
    }

def resolver_distribuicao(input_data):
    # Ler dados 
    n, m, t = input_data["n_fabricas"], input_data["n_paises"], input_data["n_criancas"]
    fabricas = input_data["fabricas"]
    paises = input_data["paises"]
    pedidos = input_data["pedidos"]
    
    # Criar problema de otimização
    prob = LpProblem("p3", LpMaximize)
    
    # Criar variáveis de decisão (somente para pedidos válidos)
    w = {}
    for pedido in pedidos:
        id_crianca, id_pais_crianca, fabricas_disponiveis = pedido[0], pedido[1], pedido[2:]
        for fabrica in fabricas_disponiveis:
            # Criar a variável
            w[(id_crianca, fabrica)] = LpVariable(f"w_{id_crianca}_{fabrica}", 0, 1, LpBinary)
    
    # Função objetivo: Maximizar o número de crianças atendidas
    prob += lpSum(w.values()), "Max"
    
    # Restrição: Stock máximo de cada fábrica
    for fabrica in fabricas:
        id_fabrica, pais_fabrica, fmax = fabrica
        prob += lpSum(w[(crianca[0], id_fabrica)] for crianca in pedidos if (crianca[0], id_fabrica) in w) <= fmax, f"A{id_fabrica}"
    
    # Restrição: Exportação máxima por país
    for pais in paises:
        id_pais, pmax, _ = pais
        # Exportação máxima: considera apenas brinquedos enviados para fora do país
        prob += lpSum(
            w[(crianca[0], fabrica)] 
            for crianca in pedidos 
            for fabrica in crianca[2:] 
            if (crianca[1] != id_pais and (crianca[0], fabrica) in w and next((f[1] for f in fabricas if f[0] == fabrica), None) == id_pais)
        ) <= pmax, f"B{id_pais}"
    
    # Restrição: Distribuição mínima dentro do país (pmin)
    for pais in paises:
        id_pais, _, pmin = pais
        # Crianças do país que recebem brinquedos (de qualquer fábrica, local ou estrangeira)
        prob += lpSum(
            w[(crianca[0], fabrica)] 
            for crianca in pedidos 
            for fabrica in crianca[2:] 
            if (crianca[1] == id_pais and (crianca[0], fabrica) in w)
        ) >= pmin, f"C{id_pais}"
    
    # Restrição: Cada criança pode receber no máximo 1 presente
    for crianca in pedidos:
        id_crianca = crianca[0]
        prob += lpSum(w[(id_crianca, fabrica)] for fabrica in crianca[2:] if (id_crianca, fabrica) in w) <= 1, f"D{id_crianca}"
    
    # Resolver problema
    solver = PULP_CBC_CMD(msg=False)  # Ativar mensagens para debugging
    prob.solve(solver)
    
    # Verificar solução
    if prob.status != 1:
        return -1  # Caso não seja viável
    
    # Verificar se nenhuma criança foi atendida
    if sum(var.varValue for var in w.values()) == 0:
        return 0  # Se nenhuma criança foi atendida
    
    # Retornar o número máximo de crianças atendidas
    return int(sum(var.varValue for var in w.values()))

if __name__ == "__main__":
    # Ler dados da entrada padrão
    input_data = ler_input_stdin()
    
    # Resolver o problema
    resultado = resolver_distribuicao(input_data)
    print(resultado)
