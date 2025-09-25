import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

DB = "inclusao_digital_full.db"

# ============================
# Banco de dados e inicialização
# ============================
con = sqlite3.connect(DB)
cur = con.cursor()

def create_tables():
    cur.execute("""
    CREATE TABLE IF NOT EXISTS participantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        contato TEXT
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        slug TEXT UNIQUE,
        title TEXT,
        description TEXT
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lesson_id INTEGER,
        step_index INTEGER,
        title TEXT,
        content TEXT,
        activity_type TEXT, -- 'info', 'exercise', 'checklist', 'simulate'
        FOREIGN KEY(lesson_id) REFERENCES lessons(id)
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lesson_id INTEGER,
        question TEXT,
        options TEXT, -- options separated by '||'
        correct_index INTEGER,
        FOREIGN KEY(lesson_id) REFERENCES lessons(id)
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS participant_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        participant_id INTEGER,
        step_id INTEGER,
        completed INTEGER DEFAULT 0,
        timestamp TEXT,
        UNIQUE(participant_id, step_id),
        FOREIGN KEY(participant_id) REFERENCES participantes(id),
        FOREIGN KEY(step_id) REFERENCES lesson_steps(id)
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS participant_quiz (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        participant_id INTEGER,
        quiz_id INTEGER,
        selected_index INTEGER,
        correct INTEGER,
        timestamp TEXT,
        UNIQUE(participant_id, quiz_id),
        FOREIGN KEY(participant_id) REFERENCES participantes(id),
        FOREIGN KEY(quiz_id) REFERENCES quizzes(id)
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        participant_id INTEGER,
        lesson_id INTEGER,
        step_id INTEGER,
        submission TEXT,
        timestamp TEXT,
        FOREIGN KEY(participant_id) REFERENCES participantes(id),
        FOREIGN KEY(lesson_id) REFERENCES lessons(id),
        FOREIGN KEY(step_id) REFERENCES lesson_steps(id)
    )""")

    con.commit()

def insert_default_lessons():
    # If lessons exist, skip
    cur.execute("SELECT COUNT(*) FROM lessons")
    if cur.fetchone()[0] > 0:
        return

    # Lesson: E-mail (Gmail)
    cur.execute("INSERT INTO lessons (slug, title, description) VALUES (?, ?, ?)",
                ("email_gmail", "E-mail (Gmail)", "Criar, enviar, responder e anexar arquivos no Gmail."))
    email_id = cur.lastrowid

    email_steps = [
        ("Abrir o Gmail", "Abra o navegador e acesse: https://mail.google.com. Se já tiver conta, faça login.", "simulate"),
        ("Criar conta ou entrar", "Se você não tiver conta, clique em 'Criar conta' e siga as instruções. Caso já tenha, faça login.", "simulate"),
        ("Escrever um e-mail", "Clique em 'Escrever' (Compose). No campo 'Para' digite um email, escreva um assunto e corpo da mensagem.", "exercise"),
        ("Anexar arquivo", "Clique no clipe (anexar) e escolha um arquivo no computador. Em seguida, envie o e-mail.", "simulate"),
        ("Verificar caixa de SPAM e responder", "Cheque a pasta 'Spam' quando não receber mensagens. Pratique responder a um e-mail recebido.", "exercise")
    ]
    for idx, (t, c, a) in enumerate(email_steps, start=1):
        cur.execute("INSERT INTO lesson_steps (lesson_id, step_index, title, content, activity_type) VALUES (?,?,?,?,?)",
                    (email_id, idx, t, c, a))

    email_quiz = [
        ("Como você inicia a escrita de um novo e-mail no Gmail?", "Compose||Reply||Send", 0),
        ("Onde você procura e-mails que foram marcados como spam?", "Inbox||Sent||Spam", 2),
        ("Qual ícone geralmente usamos para anexar arquivos?", "Envelope||Clip (clipe)||Folder", 1)
    ]
    for q, opts, correct in email_quiz:
        cur.execute("INSERT INTO quizzes (lesson_id, question, options, correct_index) VALUES (?,?,?,?)",
                    (email_id, q, opts, correct))

    # Lesson: WhatsApp Web
    cur.execute("INSERT INTO lessons (slug, title, description) VALUES (?, ?, ?)",
                ("whatsapp_web", "WhatsApp Web", "Conectar o WhatsApp do celular ao computador e enviar mensagens e arquivos."))
    wa_id = cur.lastrowid

    wa_steps = [
        ("Abrir WhatsApp Web", "No navegador vá para https://web.whatsapp.com. Vai aparecer um QR code.", "simulate"),
        ("No celular: abrir WhatsApp Web", "No celular abra WhatsApp -> Menu/Configurações -> 'Aparelhos conectados' -> 'Conectar um aparelho' e escaneie o QR code.", "simulate"),
        ("Enviar mensagem", "Selecione um contato e envie uma mensagem de teste do computador.", "exercise"),
        ("Enviar imagens/arquivos", "Use o ícone de clipe para anexar fotos ou documentos e envie.", "simulate"),
        ("Desconectar", "No celular, vá em 'Aparelhos conectados' e desconecte quando terminar.", "checklist")
    ]
    for idx, (t, c, a) in enumerate(wa_steps, start=1):
        cur.execute("INSERT INTO lesson_steps (lesson_id, step_index, title, content, activity_type) VALUES (?,?,?,?,?)",
                    (wa_id, idx, t, c, a))

    wa_quiz = [
        ("Para usar o WhatsApp Web você precisa:", "Fazer login com email||Escanear QR code com o celular||Instalar aplicativo separado", 1),
        ("Como você desconecta o WhatsApp Web do computador?", "Desconectar no navegador||Desconectar no celular em 'Aparelhos conectados'||Desconectar pelo PC desligando o Wi-Fi", 1)
    ]
    for q, opts, correct in wa_quiz:
        cur.execute("INSERT INTO quizzes (lesson_id, question, options, correct_index) VALUES (?,?,?,?)",
                    (wa_id, q, opts, correct))

    # Lesson: Google Docs
    cur.execute("INSERT INTO lessons (slug, title, description) VALUES (?, ?, ?)",
                ("google_docs", "Google Docs", "Criar, editar, formatar e compartilhar documentos no Google Docs."))
    docs_id = cur.lastrowid

    docs_steps = [
        ("Abrir Google Docs", "Acesse https://docs.google.com e faça login com sua conta Google.", "simulate"),
        ("Criar novo documento", "Clique em '+ Em branco' para criar um novo documento.", "simulate"),
        ("Escrever e formatar", "Digite um parágrafo e experimente negrito, itálico e listas.", "exercise"),
        ("Compartilhar o documento", "Clique em 'Compartilhar', digite um e-mail e escolha 'Editor' ou 'Leitura' e envie.", "exercise"),
        ("Baixar / Exportar", "Vá em 'Arquivo' -> 'Fazer download' e escolha um formato (PDF, .docx).", "simulate")
    ]
    for idx, (t, c, a) in enumerate(docs_steps, start=1):
        cur.execute("INSERT INTO lesson_steps (lesson_id, step_index, title, content, activity_type) VALUES (?,?,?,?,?)",
                    (docs_id, idx, t, c, a))

    docs_quiz = [
        ("Para criar um novo documento no Google Docs, você clica em:", "+ Em branco||Arquivo||Editar", 0),
        ("Para permitir que outra pessoa edite seu documento, você escolhe:", "Leitura||Editor||Comentador", 1)
    ]
    for q, opts, correct in docs_quiz:
        cur.execute("INSERT INTO quizzes (lesson_id, question, options, correct_index) VALUES (?,?,?,?)",
                    (docs_id, q, opts, correct))

    con.commit()

create_tables()
insert_default_lessons()

# ============================
# Funções de dados (participantes)
# ============================
def add_participant(nome, contato):
    cur.execute("INSERT INTO participantes (nome, contato) VALUES (?, ?)", (nome.strip(), contato.strip()))
    con.commit()

def update_participant(pid, nome, contato):
    cur.execute("UPDATE participantes SET nome=?, contato=? WHERE id=?", (nome.strip(), contato.strip(), pid))
    con.commit()

def delete_participant(pid):
    cur.execute("DELETE FROM participantes WHERE id=?", (pid,))
    con.commit()

def list_participants():
    return cur.execute("SELECT id, nome, contato FROM participantes ORDER BY nome").fetchall()

# ============================
# Funções de progresso e atividades
# ============================
def mark_step_completed(participant_id, step_id):
    ts = datetime.now().isoformat()
    try:
        cur.execute("INSERT INTO participant_steps (participant_id, step_id, completed, timestamp) VALUES (?,?,?,?)",
                    (participant_id, step_id, 1, ts))
    except sqlite3.IntegrityError:
        # já existe: atualizar
        cur.execute("UPDATE participant_steps SET completed=1, timestamp=? WHERE participant_id=? AND step_id=?",
                    (ts, participant_id, step_id))
    con.commit()

def is_step_completed(participant_id, step_id):
    row = cur.execute("SELECT completed FROM participant_steps WHERE participant_id=? AND step_id=?", (participant_id, step_id)).fetchone()
    return bool(row and row[0] == 1)

def submit_exercise(participant_id, lesson_id, step_id, text):
    ts = datetime.now().isoformat()
    cur.execute("INSERT INTO exercises (participant_id, lesson_id, step_id, submission, timestamp) VALUES (?,?,?,?,?)",
                (participant_id, lesson_id, step_id, text, ts))
    # marcar como completado automaticamente
    mark_step_completed(participant_id, step_id)
    con.commit()

def submit_quiz(participant_id, quiz_id, selected_index):
    ts = datetime.now().isoformat()
    quiz = cur.execute("SELECT correct_index FROM quizzes WHERE id=?", (quiz_id,)).fetchone()
    if not quiz:
        return False
    correct = 1 if int(selected_index) == int(quiz[0]) else 0
    try:
        cur.execute("INSERT INTO participant_quiz (participant_id, quiz_id, selected_index, correct, timestamp) VALUES (?,?,?,?,?)",
                    (participant_id, quiz_id, selected_index, correct, ts))
    except sqlite3.IntegrityError:
        cur.execute("UPDATE participant_quiz SET selected_index=?, correct=?, timestamp=? WHERE participant_id=? AND quiz_id=?",
                    (selected_index, correct, ts, participant_id, quiz_id))
    con.commit()
    return bool(correct)

def get_lesson_steps(lesson_id):
    return cur.execute("SELECT id, step_index, title, content, activity_type FROM lesson_steps WHERE lesson_id=? ORDER BY step_index", (lesson_id,)).fetchall()

def get_quizzes_for_lesson(lesson_id):
    return cur.execute("SELECT id, question, options, correct_index FROM quizzes WHERE lesson_id=?", (lesson_id,)).fetchall()

def get_lessons():
    return cur.execute("SELECT id, slug, title, description FROM lessons ORDER BY id").fetchall()

def get_participant_progress_summary(participant_id):
    lessons = get_lessons()
    summary = []
    for lesson in lessons:
        lesson_id = lesson[0]
        steps = cur.execute("SELECT id FROM lesson_steps WHERE lesson_id=?", (lesson_id,)).fetchall()
        total_steps = len(steps)
        completed = 0
        for s in steps:
            if is_step_completed(participant_id, s[0]):
                completed += 1
        # quiz score
        quizzes = cur.execute("SELECT q.id, q.question FROM quizzes q WHERE q.lesson_id=?", (lesson_id,)).fetchall()
        total_quiz = len(quizzes)
        correct_quiz = 0
        for q in quizzes:
            row = cur.execute("SELECT correct FROM participant_quiz WHERE participant_id=? AND quiz_id=?", (participant_id, q[0])).fetchone()
            if row and row[0] == 1:
                correct_quiz += 1
        summary.append({
            "lesson_id": lesson_id,
            "title": lesson[2],
            "completed_steps": completed,
            "total_steps": total_steps,
            "quiz_correct": correct_quiz,
            "quiz_total": total_quiz
        })
    return summary

# ============================
# Interface gráfica
# ============================
root = tk.Tk()
root.title("Inclusão Digital — Ensino Interativo")
root.geometry("1100x650")

# --- Left: Participantes ---
left_frame = tk.Frame(root, padx=8, pady=8)
left_frame.pack(side="left", fill="y")

tk.Label(left_frame, text="Participantes", font=("Arial", 12, "bold")).pack(anchor="w")

p_tree = ttk.Treeview(left_frame, columns=("ID","Nome","Contato"), show="headings", height=20)
p_tree.heading("ID", text="ID")
p_tree.heading("Nome", text="Nome")
p_tree.heading("Contato", text="Contato")
p_tree.column("ID", width=30)
p_tree.column("Nome", width=180)
p_tree.column("Contato", width=100)
p_tree.pack(fill="y")

def load_participants():
    for i in p_tree.get_children():
        p_tree.delete(i)
    for pid, nome, contato in list_participants():
        p_tree.insert("", "end", values=(pid, nome, contato))

# participant form
tk.Label(left_frame, text="Nome:").pack(anchor="w", pady=(8,0))
entry_nome = tk.Entry(left_frame, width=30)
entry_nome.pack(anchor="w")

tk.Label(left_frame, text="Contato:").pack(anchor="w", pady=(6,0))
entry_contato = tk.Entry(left_frame, width=30)
entry_contato.pack(anchor="w")

def on_add_participant():
    nome = entry_nome.get().strip()
    contato = entry_contato.get().strip()
    if not nome:
        messagebox.showwarning("Atenção", "Nome é obrigatório.")
        return
    add_participant(nome, contato)
    entry_nome.delete(0, tk.END); entry_contato.delete(0, tk.END)
    load_participants()

def on_edit_participant():
    sel = p_tree.selection()
    if not sel:
        messagebox.showwarning("Selecione", "Selecione um participante para editar.")
        return
    pid = p_tree.item(sel[0])["values"][0]
    nome = entry_nome.get().strip()
    contato = entry_contato.get().strip()
    if not nome:
        messagebox.showwarning("Atenção", "Nome é obrigatório.")
        return
    update_participant(pid, nome, contato)
    load_participants()

def on_delete_participant():
    sel = p_tree.selection()
    if not sel:
        messagebox.showwarning("Selecione", "Selecione um participante para excluir.")
        return
    pid = p_tree.item(sel[0])["values"][0]
    if messagebox.askyesno("Confirmar", "Deseja excluir participante?"):
        delete_participant(pid)
        load_participants()
        clear_selected_participant()

btn_frame = tk.Frame(left_frame)
btn_frame.pack(pady=6)
tk.Button(btn_frame, text="Adicionar", command=on_add_participant, width=10).grid(row=0, column=0, padx=4)
tk.Button(btn_frame, text="Editar", command=on_edit_participant, width=10).grid(row=0, column=1, padx=4)
tk.Button(btn_frame, text="Excluir", command=on_delete_participant, width=10).grid(row=0, column=2, padx=4)

selected_participant_id = None
lbl_selected = tk.Label(left_frame, text="Selecionado: —", fg="blue")
lbl_selected.pack(anchor="w", pady=(8,0))

def on_select_participant(event):
    global selected_participant_id
    sel = p_tree.selection()
    if not sel:
        return
    pid, nome, contato = p_tree.item(sel[0])["values"]
    selected_participant_id = pid
    lbl_selected.config(text=f"Selecionado: {nome} (ID {pid})")
    entry_nome.delete(0, tk.END); entry_contato.delete(0, tk.END)
    entry_nome.insert(0, nome); entry_contato.insert(0, contato)
    refresh_progress_tab()

p_tree.bind("<<TreeviewSelect>>", on_select_participant)

def clear_selected_participant():
    global selected_participant_id
    selected_participant_id = None
    lbl_selected.config(text="Selecionado: —")
    entry_nome.delete(0, tk.END); entry_contato.delete(0, tk.END)
    refresh_progress_tab()

# --- Right: Notebook (Lessons, Progress) ---
right_frame = tk.Frame(root, padx=8, pady=8)
right_frame.pack(side="left", fill="both", expand=True)

notebook = ttk.Notebook(right_frame)
notebook.pack(fill="both", expand=True)

# --- Tab: Lessons ---
tab_lessons = tk.Frame(notebook)
notebook.add(tab_lessons, text="Aulas e Atividades")

# Left part in lessons: list of lessons
lessons_frame = tk.Frame(tab_lessons)
lessons_frame.pack(side="left", fill="y", padx=(10,6), pady=10)

tk.Label(lessons_frame, text="Aulas", font=("Arial", 11, "bold")).pack(anchor="w")
lesson_tree = ttk.Treeview(lessons_frame, columns=("ID","Título"), show="headings", height=12)
lesson_tree.heading("ID", text="ID"); lesson_tree.heading("Título", text="Título")
lesson_tree.column("ID", width=30); lesson_tree.column("Título", width=200)
lesson_tree.pack()

def load_lessons():
    for i in lesson_tree.get_children():
        lesson_tree.delete(i)
    for lid, slug, title, desc in get_lessons():
        lesson_tree.insert("", "end", values=(lid, title))

load_lessons()

# Middle: lesson content and navigation
content_frame = tk.Frame(tab_lessons)
content_frame.pack(side="left", fill="both", expand=True, padx=6, pady=10)

lbl_lesson_title = tk.Label(content_frame, text="Selecione uma aula à esquerda", font=("Arial", 12, "bold"))
lbl_lesson_title.pack(anchor="w")

txt_step_title = tk.Label(content_frame, text="", font=("Arial", 11, "bold"))
txt_step_title.pack(anchor="w", pady=(6,0))

step_text = tk.Text(content_frame, height=12, wrap="word")
step_text.pack(fill="both", expand=False, pady=6)

activity_frame = tk.LabelFrame(content_frame, text="Atividade / Exercício", padx=6, pady=6)
activity_frame.pack(fill="both", expand=False, pady=6)

# controls for activity
exercise_text = tk.Text(activity_frame, height=6)
exercise_submit_btn = tk.Button(activity_frame, text="Enviar Exercício")
checklist_vars = []  # for checklist dynamic widgets
mark_done_btn = tk.Button(activity_frame, text="Marcar passo como concluído")

nav_frame = tk.Frame(content_frame)
nav_frame.pack(fill="x", pady=6)
btn_prev = tk.Button(nav_frame, text="◀ Anterior")
btn_next = tk.Button(nav_frame, text="Próximo ▶")
btn_prev.pack(side="left"); btn_next.pack(side="right")

# Right part in lessons: quizzes and info
right_lesson_side = tk.Frame(tab_lessons, width=260)
right_lesson_side.pack(side="left", fill="y", padx=(6,10), pady=10)

tk.Label(right_lesson_side, text="Quiz / Recursos", font=("Arial", 11, "bold")).pack(anchor="w")
quiz_container = tk.Frame(right_lesson_side)
quiz_container.pack(fill="both", expand=True, pady=6)

# state variables
current_lesson = None
current_steps = []
current_step_index = 0

def show_message(msg):
    messagebox.showinfo("Info", msg)

def clear_activity_area():
    for widget in activity_frame.winfo_children():
        widget.destroy()

def render_current_step():
    clear_activity_area()
    global current_steps, current_step_index
    if not current_steps or current_step_index < 0 or current_step_index >= len(current_steps):
        txt_step_title.config(text="")
        step_text.delete("1.0", tk.END)
        return
    step = current_steps[current_step_index]
    step_id, step_idx, title, content, activity_type = step
    txt_step_title.config(text=f"Passo {step_idx} — {title}")
    step_text.delete("1.0", tk.END)
    step_text.insert(tk.END, content)

    # show activity depending on type
    if activity_type == "exercise":
        tk.Label(activity_frame, text="Escreva sua resposta / prática abaixo:").pack(anchor="w")
        global exercise_text, exercise_submit_btn
        exercise_text = tk.Text(activity_frame, height=6)
        exercise_text.pack(fill="x", pady=4)
        def submit_ex():
            if selected_participant_id is None:
                messagebox.showwarning("Selecione participante", "Selecione um participante à esquerda antes de enviar exercício.")
                return
            text = exercise_text.get("1.0", tk.END).strip()
            if not text:
                messagebox.showwarning("Resposta vazia", "Escreva algo antes de enviar.")
                return
            submit_exercise(selected_participant_id, current_lesson[0], step_id, text)
            messagebox.showinfo("Enviado", "Exercício enviado e passo marcado como concluído.")
            refresh_progress_tab()
        exercise_submit_btn = tk.Button(activity_frame, text="Enviar Exercício", command=submit_ex)
        exercise_submit_btn.pack(anchor="e", pady=(4,0))

    elif activity_type == "checklist":
        # example checklist UI - single button to mark done
        tk.Label(activity_frame, text="Siga os itens e marque como concluído:").pack(anchor="w")
        lb = tk.Listbox(activity_frame, height=4)
        lb.insert(1, "Realizar a ação 1")
        lb.insert(2, "Realizar a ação 2")
        lb.insert(3, "Verificar funcionamento")
        lb.pack(fill="x")
        def mark_checklist_done():
            if selected_participant_id is None:
                messagebox.showwarning("Selecione participante", "Selecione um participante à esquerda antes de marcar.")
                return
            mark_step_completed(selected_participant_id, step_id)
            messagebox.showinfo("Concluído", "Passo marcado como concluído.")
            refresh_progress_tab()
        tk.Button(activity_frame, text="Marcar como concluído", command=mark_checklist_done).pack(anchor="e", pady=(4,0))

    elif activity_type == "simulate":
        tk.Label(activity_frame, text="Siga as instruções no texto acima e depois marque como concluído:").pack(anchor="w")
        def mark_sim():
            if selected_participant_id is None:
                messagebox.showwarning("Selecione participante", "Selecione um participante à esquerda antes de marcar.")
                return
            mark_step_completed(selected_participant_id, step_id)
            messagebox.showinfo("Concluído", "Passo marcado como concluído.")
            refresh_progress_tab()
        tk.Button(activity_frame, text="Marcar passo como concluído", command=mark_sim).pack(anchor="e", pady=(4,0))

    else:  # info
        tk.Label(activity_frame, text="Este passo é informativo. Leia e prossiga.").pack(anchor="w")

    # update nav buttons
    btn_prev.config(state=tk.NORMAL if current_step_index > 0 else tk.DISABLED)
    btn_next.config(state=tk.NORMAL if current_step_index < len(current_steps)-1 else tk.DISABLED)

    # update quiz area for this lesson
    for w in quiz_container.winfo_children():
        w.destroy()
    quizzes = get_quizzes_for_lesson(current_lesson[0])
    if quizzes:
        tk.Label(quiz_container, text="Quiz da aula:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0,4))
    for q in quizzes:
        qid, question, options, correct = q
        opts = options.split("||")
        frame_q = tk.LabelFrame(quiz_container, text=question, padx=6, pady=6)
        frame_q.pack(fill="x", pady=4)
        var = tk.IntVar(value=-1)
        for i, opt in enumerate(opts):
            tk.Radiobutton(frame_q, text=opt, variable=var, value=i).pack(anchor="w")
        def make_submit(qid, var):
            def submit_local():
                if selected_participant_id is None:
                    messagebox.showwarning("Selecione participante", "Selecione um participante antes de responder o quiz.")
                    return
                sel = var.get()
                if sel == -1:
                    messagebox.showwarning("Escolha", "Selecione uma opção antes de enviar.")
                    return
                correct_bool = submit_quiz(selected_participant_id, qid, sel)
                if correct_bool:
                    messagebox.showinfo("Resposta", "Correto! Parabéns.")
                else:
                    messagebox.showinfo("Resposta", "Resposta registrada. Você pode revisar o conteúdo e tentar novamente.")
                refresh_progress_tab()
            return submit_local
        tk.Button(frame_q, text="Enviar resposta", command=make_submit(qid, var)).pack(anchor="e", pady=(4,0))

def on_lesson_select(event):
    global current_lesson, current_steps, current_step_index
    sel = lesson_tree.selection()
    if not sel:
        return
    lid = lesson_tree.item(sel[0])["values"][0]
    # fetch lesson
    cur.execute("SELECT id, slug, title, description FROM lessons WHERE id=?", (lid,))
    current_lesson = cur.fetchone()
    lbl_lesson_title.config(text=current_lesson[2])
    current_steps = get_lesson_steps(current_lesson[0])
    current_step_index = 0
    render_current_step()

lesson_tree.bind("<<TreeviewSelect>>", on_lesson_select)

def on_prev():
    global current_step_index
    if current_step_index > 0:
        current_step_index -= 1
        render_current_step()
def on_next():
    global current_step_index
    if current_step_index < len(current_steps)-1:
        current_step_index += 1
        render_current_step()

btn_prev.config(command=on_prev)
btn_next.config(command=on_next)

# --- Tab: Progress ---
tab_progress = tk.Frame(notebook)
notebook.add(tab_progress, text="Progresso do Participante")

progress_tree = ttk.Treeview(tab_progress, columns=("Aula","Passos","Quiz"), show="headings")
progress_tree.heading("Aula", text="Aula")
progress_tree.heading("Passos", text="Passos (concluídos/total)")
progress_tree.heading("Quiz", text="Quiz (acertos/total)")
progress_tree.pack(fill="both", expand=True, padx=10, pady=10)

def refresh_progress_tab():
    for i in progress_tree.get_children():
        progress_tree.delete(i)
    if selected_participant_id is None:
        return
    summary = get_participant_progress_summary(selected_participant_id)
    for s in summary:
        progress_tree.insert("", "end", values=(s["title"], f"{s['completed_steps']}/{s['total_steps']}", f"{s['quiz_correct']}/{s['quiz_total']}"))

# --- Bottom frame: help and resources ---
bottom_frame = tk.Frame(root)
bottom_frame.pack(side="bottom", fill="x", padx=8, pady=6)
tk.Label(bottom_frame, text="Recursos rápidos:").pack(side="left")
def show_ods_list():
    ods_text = (
        "ODS simplificado:\n"
        "1 Erradicação da Pobreza\n2 Fome Zero\n3 Saúde\n4 Educação\n5 Igualdade de Gênero\n"
        "6 Água e Saneamento\n7 Energia\n8 Trabalho\n9 Inovação\n10 Redução das Desigualdades\n"
        "11 Cidades\n12 Consumo Responsável\n13 Clima\n14 Vida na Água\n15 Vida Terrestre\n"
        "16 Paz/Justiça\n17 Parcerias"
    )
    messagebox.showinfo("Lista dos ODS", ods_text)
tk.Button(bottom_frame, text="Ver ODS", command=show_ods_list).pack(side="left", padx=6)

# load initial data
load_participants()
load_lessons()
refresh_progress_tab()

# start
root.mainloop()
