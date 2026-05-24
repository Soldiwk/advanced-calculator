import tkinter as tk
from tkinter import messagebox
import cmath
import math

# Variaveis globais
memoria = 0
historico = []
ultimo_resultado = None
modo_graus = True  # True = graus, False = radianos

# Funcoes matematicas com suporte a graus/radianos
def seno(x):
    if modo_graus and not isinstance(x, complex):
        x = math.radians(x)
    return cmath.sin(x)

def cosseno(x):
    if modo_graus and not isinstance(x, complex):
        x = math.radians(x)
    return cmath.cos(x)

def tangente(x):
    if modo_graus and not isinstance(x, complex):
        x = math.radians(x)
    return cmath.tan(x)

def formatar_resultado(resultado):
    """Formata resultado para exibicao bonita"""
    if isinstance(resultado, complex):
        if abs(resultado.imag) < 1e-12:  # Parte imaginaria insignificante
            return f"{resultado.real:.10f}".rstrip('0').rstrip('.')
        else:
            real = resultado.real
            imag = resultado.imag
            # Formatacao bonita para complexos
            if abs(real) < 1e-12:
                return f"{imag:.10f}j".rstrip('0').rstrip('.')
            else:
                sinal = '+' if imag >= 0 else ''
                return f"{real:.10f}{sinal}{imag:.10f}j".rstrip('0').rstrip('.').replace('.0j', 'j')
    elif isinstance(resultado, float):
        # Remove zeros desnecessarios
        return f"{resultado:.10f}".rstrip('0').rstrip('.')
    else:
        return str(resultado)

def clicar(valor):
    entrada.insert(tk.END, valor)
    entrada.focus_set()  # Mantem foco na entrada

def limpar():
    entrada.delete(0, tk.END)
    entrada.focus_set()

def limpar_tudo():
    global historico, memoria
    entrada.delete(0, tk.END)
    historico = []
    atualizar_historico()
    atualizar_memoria_label()

def calcular():
    global historico, ultimo_resultado
    try:
        expressao = entrada.get().replace(",", ".")
        
        # Substituir ^ por ** para potencia
        expressao = expressao.replace("^", "**")
        
        # Permitir ANS (ultimo resultado)
        if ultimo_resultado is not None:
            expressao = expressao.replace("ANS", str(ultimo_resultado))
        
        # Dicionario de funcoes seguras
        funcoes = {
            "__builtins__": None,
            "sqrt": cmath.sqrt,
            "exp": cmath.exp,
            "sin": seno,
            "cos": cosseno,
            "tan": tangente,
            "log": cmath.log,
            "log10": cmath.log10,
            "ln": cmath.log,  # alias
            "lg": cmath.log10,  # alias
            "pi": math.pi,
            "e": math.e,
            "abs": abs,
            "round": round,
            "floor": math.floor,
            "ceil": math.ceil,
            "factorial": math.factorial,
            "degrees": math.degrees,
            "radians": math.radians,
            "re": lambda z: z.real if isinstance(z, complex) else z,  # Parte real
            "im": lambda z: z.imag if isinstance(z, complex) else 0,  # Parte imaginaria
            "conj": lambda z: z.conjugate() if isinstance(z, complex) else z,  # Conjugado
            "mod": lambda z: abs(z),  # Modulo
            "arg": lambda z: cmath.phase(z) if isinstance(z, complex) else 0,  # Argumento
        }
        
        resultado = eval(expressao, funcoes)
        resultado_formatado = formatar_resultado(resultado)
        ultimo_resultado = resultado
        
        historico.append(f"{expressao} = {resultado_formatado}")
        atualizar_historico()
        
        entrada.delete(0, tk.END)
        entrada.insert(tk.END, resultado_formatado)
        
        # Atualiza status bar
        atualizar_status()
        
    except SyntaxError as e:
        entrada.delete(0, tk.END)
        entrada.insert(tk.END, "SINTAXE INVALIDA")
    except ZeroDivisionError:
        entrada.delete(0, tk.END)
        entrada.insert(tk.END, "DIVISAO POR ZERO")
    except ValueError as e:
        entrada.delete(0, tk.END)
        entrada.insert(tk.END, f"VALOR INVALIDO: {str(e)[:20]}")
    except Exception as e:
        entrada.delete(0, tk.END)
        entrada.insert(tk.END, f"ERRO: {str(e)[:25]}")

def atualizar_historico():
    lista.delete(0, tk.END)
    for item in historico[-15:]:  # Aumentado para 15 itens
        lista.insert(tk.END, item)
    
    # Scroll automatico para o final
    lista.see(tk.END)

def carregar_historico(event):
    """Clica duas vezes no historico para carregar a expressao"""
    try:
        selecionado = lista.get(lista.curselection())
        expressao = selecionado.split(" = ")[0]
        entrada.delete(0, tk.END)
        entrada.insert(0, expressao)
        entrada.focus_set()
    except:
        pass

def copiar_resultado():
    """Copia o resultado atual para a area de transferencia"""
    try:
        texto = entrada.get()
        if texto and texto not in ["ERRO", "SINTAXE INVALIDA ", "DIVISAO POR ZERO "]:
            janela.clipboard_clear()
            janela.clipboard_append(texto)
            status_bar.config(text="Copiado!")
            janela.after(1500, atualizar_status)
    except:
        pass

def alternar_modo():
    """Alterna entre graus e radianos"""
    global modo_graus
    modo_graus = not modo_graus
    modo_label.config(text="°" if modo_graus else "rad")
    status_bar.config(text=f"Modo: {'GRAUS' if modo_graus else 'RADIANOS'}")
    janela.after(1500, atualizar_status)

def atualizar_status():
    """Atualiza a barra de status"""
    status_bar.config(text=f"Modo: {'GRAUS' if modo_graus else 'RAD'} | Memoria: {memoria}")

def atualizar_memoria_label():
    """Atualiza o label da memoria"""
    if memoria != 0:
        memoria_label.config(text=f"M={memoria}", fg="#ffaa00")
    else:
        memoria_label.config(text="M=0", fg="#555")

# Memoria com visual
def m_mais():
    global memoria
    try:
        valor = eval(entrada.get().replace(",", "."), {"__builtins__": None})
        if isinstance(valor, complex):
            memoria += valor.real  # So parte real pra memoria
        else:
            memoria += float(valor)
        atualizar_memoria_label()
        status_bar.config(text=f"Adicionado a memoria: {memoria}")
        janela.after(1500, atualizar_status)
    except:
        messagebox.showwarning("Ops", "Expressao invalida para memoria!")

def m_menos():
    global memoria
    try:
        valor = eval(entrada.get().replace(",", "."), {"__builtins__": None})
        if isinstance(valor, complex):
            memoria -= valor.real
        else:
            memoria -= float(valor)
        atualizar_memoria_label()
        status_bar.config(text=f"Subtraido da memoria: {memoria}")
        janela.after(1500, atualizar_status)
    except:
        messagebox.showwarning("Ops", "Expressao invalida para memoria!")

def m_recall():
    entrada.insert(tk.END, str(memoria))
    entrada.focus_set()

def m_clear():
    global memoria
    memoria = 0
    atualizar_memoria_label()
    status_bar.config(text="Memoria zerada!")
    janela.after(1500, atualizar_status)

def inserir_ans():
    if ultimo_resultado is not None:
        entrada.insert(tk.END, "ANS")
        entrada.focus_set()

def tecla(event):
    tecla = event.char
    if tecla in "0123456789+-*/().":
        clicar(tecla)
    elif event.keysym == "Return":
        calcular()
    elif event.keysym == "BackSpace":
        atual = entrada.get()
        entrada.delete(len(atual)-1, tk.END)
    elif event.keysym == "Escape":
        limpar()
    elif event.keysym == "Delete":
        m_clear()
    elif event.char == "c" and event.state == 4:  # Ctrl+C
        copiar_resultado()
    elif event.keysym == "F1":
        mostrar_ajuda()

def mostrar_ajuda():
    ajuda = """FUNCOES DISPONIVEIS:

Trigonometricas:
sin(), cos(), tan()
(° ou rad conforme modo)

Logaritmicas:
log(), log10(), ln(), lg()

Potencia:
^ ou **, exp()

Numeros Complexos:
1j, 2+3j
re(), im(), conj(), mod(), arg()

Utilitarias:
sqrt(), abs(), round(), floor()
ceil(), factorial()
degrees(), radians()

ATALHOS:
Enter -> Calcular
Esc -> Limpar
Delete -> MC (limpar memoria)
Ctrl+C -> Copiar resultado
F1 -> Ajuda

Dica: Use ANS para ultimo resultado!"""

    messagebox.showinfo("Ajuda - Calculadora Quantica", ajuda)

# Interface principal
janela = tk.Tk()
janela.title(" CALCULADORA QUANTICA")
janela.configure(bg="#0a0a0a")
janela.geometry("700x650")
janela.resizable(True, True)

# Frame principal
main_frame = tk.Frame(janela, bg="#0a0a0a")
main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# Barra superior
top_frame = tk.Frame(main_frame, bg="#0a0a0a")
top_frame.pack(fill=tk.X)

# Memoria display
memoria_frame = tk.Frame(top_frame, bg="#1a1a1a", relief=tk.SUNKEN, bd=1)
memoria_frame.pack(side=tk.LEFT, padx=5)
memoria_label = tk.Label(memoria_frame, text="M=0", font=("Consolas", 10), 
                          bg="#1a1a1a", fg="#555", padx=10, pady=2)
memoria_label.pack()

# Modo display
modo_frame = tk.Frame(top_frame, bg="#1a1a1a", relief=tk.SUNKEN, bd=1)
modo_frame.pack(side=tk.RIGHT, padx=5)
modo_label = tk.Label(modo_frame, text="°", font=("Consolas", 12, "bold"),
                       bg="#1a1a1a", fg="#00ffcc", padx=10, pady=2)
modo_label.pack()

# Entrada
entrada = tk.Entry(main_frame, width=40, font=("Consolas", 18), 
                   bg="#1a1a1a", fg="#00ffcc", insertbackground="white",
                   relief=tk.FLAT, bd=5)
entrada.pack(pady=(0, 10), fill=tk.X)

# Frame para historico e botoes
middle_frame = tk.Frame(main_frame, bg="#0a0a0a")
middle_frame.pack(fill=tk.BOTH, expand=True)

# Historico
hist_frame = tk.LabelFrame(middle_frame, text="HISTORICO", font=("Consolas", 10),
                            bg="#0a0a0a", fg="#00ffaa", padx=5, pady=5)
hist_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

lista = tk.Listbox(hist_frame, height=8, width=35, bg="#111", fg="#00ffaa",
                   font=("Consolas", 9), selectbackground="#333")
lista.pack(fill=tk.BOTH, expand=True)
lista.bind("<Double-Button-1>", carregar_historico)

scrollbar = tk.Scrollbar(lista)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
lista.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=lista.yview)

# Botoes
btn_frame = tk.Frame(middle_frame, bg="#0a0a0a")
btn_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# Layout dos botoes
botoes = [
    # Linha 1
    ('7', 0, 0), ('8', 0, 1), ('9', 0, 2), ('/', 0, 3), 
    ('sqrt(', 0, 4), ('log(', 0, 5), ('(', 0, 6),
    # Linha 2
    ('4', 1, 0), ('5', 1, 1), ('6', 1, 2), ('*', 1, 3),
    ('exp(', 1, 4), ('ln(', 1, 5), (')', 1, 6),
    # Linha 3
    ('1', 2, 0), ('2', 2, 1), ('3', 2, 2), ('-', 2, 3),
    ('sin(', 2, 4), ('cos(', 2, 5), ('tan(', 2, 6),
    # Linha 4
    ('0', 3, 0), ('.', 3, 1), ('=', 3, 2), ('+', 3, 3),
    ('^', 3, 4), ('abs(', 3, 5), ('π', 3, 6),
    # Linha 5
    ('C', 4, 0), ('CA', 4, 1), ('ANS', 4, 2), ('1j', 4, 3),
    ('re(', 4, 4), ('im(', 4, 5), ('conj(', 4, 6),
    # Linha 6
    ('mod(', 5, 0), ('arg(', 5, 1), ('deg', 5, 2), ('rad', 5, 3),
    ('floor', 5, 4), ('ceil', 5, 5), ('!', 5, 6),
]

def criar_botao(texto, linha, coluna):
    if texto == "=":
        cmd = calcular
        bg = "#00aa66"
    elif texto == "C":
        cmd = limpar
        bg = "#aa6600"
    elif texto == "CA":
        cmd = limpar_tudo
        bg = "#cc3300"
    elif texto == "ANS":
        cmd = inserir_ans
        bg = "#0066aa"
    elif texto in ["deg", "rad"]:
        cmd = alternar_modo
        bg = "#6600aa"
    elif texto == "π":
        cmd = lambda: clicar("pi")
        bg = "#333"
    elif texto == "!":
        cmd = lambda: clicar("factorial(")
        bg = "#333"
    else:
        cmd = lambda t=texto: clicar(t)
        bg = "#222"
    
    return tk.Button(btn_frame, text=texto, width=5, height=2,
                     font=("Consolas", 10, "bold"),
                     bg=bg, fg="#00ffcc", activebackground="#444",
                     command=cmd, relief=tk.RAISED, bd=2)

for texto, linha, coluna in botoes:
    btn = criar_botao(texto, linha, coluna)
    btn.grid(row=linha, column=coluna, padx=2, pady=2, sticky="nsew")

# Configurar grid responsivo
for i in range(6):
    btn_frame.grid_rowconfigure(i, weight=1)
for i in range(7):
    btn_frame.grid_columnconfigure(i, weight=1)

# Frame memoria
mem_frame = tk.Frame(main_frame, bg="#0a0a0a")
mem_frame.pack(pady=(10, 0), fill=tk.X)

tk.Button(mem_frame, text="M+", command=m_mais, width=6, height=1,
          font=("Consolas", 10, "bold"), bg="#222", fg="#ffaa00").pack(side=tk.LEFT, padx=2)
tk.Button(mem_frame, text="M-", command=m_menos, width=6, height=1,
          font=("Consolas", 10, "bold"), bg="#222", fg="#ffaa00").pack(side=tk.LEFT, padx=2)
tk.Button(mem_frame, text="MR", command=m_recall, width=6, height=1,
          font=("Consolas", 10, "bold"), bg="#222", fg="#ffaa00").pack(side=tk.LEFT, padx=2)
tk.Button(mem_frame, text="MC", command=m_clear, width=6, height=1,
          font=("Consolas", 10, "bold"), bg="#222", fg="#ffaa00").pack(side=tk.LEFT, padx=2)
tk.Button(mem_frame, text="COPY", command=copiar_resultado, width=5, height=1,
          font=("Consolas", 10), bg="#222", fg="#00ffcc").pack(side=tk.RIGHT, padx=2)
tk.Button(mem_frame, text="HELP", command=mostrar_ajuda, width=5, height=1,
          font=("Consolas", 10), bg="#222", fg="#00ffcc").pack(side=tk.RIGHT, padx=2)

# Barra de status
status_bar = tk.Label(main_frame, text="Modo: GRAUS | Memoria: 0", 
                      font=("Consolas", 9), bg="#0a0a0a", fg="#888",
                      anchor=tk.W)
status_bar.pack(fill=tk.X, pady=(5, 0))

# Bindings de teclado
janela.bind("<Key>", tecla)
janela.bind("<Control-c>", lambda e: copiar_resultado())
janela.bind("<F1>", lambda e: mostrar_ajuda())

# Atualiza status inicial
atualizar_status()
atualizar_memoria_label()

janela.mainloop()