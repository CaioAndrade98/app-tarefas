import flet as ft
from database import criar_banco, SessionLocal, Jogador, Atributo, Tarefa

criar_banco()

# --- FUNÇÕES DE BANCO ---
def inicializar_dados():
    db = SessionLocal()
    try:
        player = db.query(Jogador).first()
        if not player:
            player = Jogador(nome="Recruta", ouro=0)
            db.add(player)
            db.commit()
            db.refresh(player)
            db.add_all([
                Atributo(nome="Estudar", eh_foco=True, jogador_id=player.id),
                Atributo(nome="Exercício Físico", eh_foco=True, jogador_id=player.id),
                Atributo(nome="Trabalhar", eh_foco=True, jogador_id=player.id)
            ])
            db.commit()
        focos = db.query(Atributo).filter(Atributo.eh_foco == True).all()
        db.expunge_all()
        soma_xp = sum(a.xp for a in focos)
        media = soma_xp / len(focos) if focos else 0
        return player, focos, media
    finally:
        db.close()

def salvar_missao(titulo):
    db = SessionLocal()
    db.add(Tarefa(titulo=titulo, xp_recompensa=10, completa=False))
    db.commit()
    db.close()

def excluir_missao_db(t_id):
    db = SessionLocal()
    t = db.query(Tarefa).filter(Tarefa.id == t_id).first()
    if t:
        db.delete(t)
        db.commit()
    db.close()

def buscar_ativas():
    db = SessionLocal()
    tarefas = db.query(Tarefa).filter(Tarefa.completa == False).all()
    db.expunge_all()
    db.close()
    return tarefas

# --- INTERFACE ---
def main(page: ft.Page):
    page.title = "Task Quest RPG"
    page.theme_mode = "dark"
    page.window.maximized = True
    page.padding = 30

    hero, meus_focos, disciplina = inicializar_dados()
    lista_missoes_ui = ft.Column(spacing=15)

    def atualizar_ui():
        lista_missoes_ui.controls.clear()
        for t in buscar_ativas():
            lista_missoes_ui.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Checkbox(label=t.titulo, expand=True),
                        ft.IconButton(icon="delete", icon_color="red", on_click=lambda e, id=t.id: deletar(id))
                    ]),
                    padding=10, bgcolor="#23232e", border_radius=10
                )
            )
        page.update()

    def deletar(id):
        excluir_missao_db(id)
        atualizar_ui()

    def adicionar_click(e):
        if txt_input.value:
            salvar_missao(txt_input.value)
            txt_input.value = ""
            atualizar_ui()

    txt_input = ft.TextField(label="Nova Missão", expand=True)
    

    btn_add = ft.Button(
        content=ft.Text("ADICIONAR MISSÃO"),
        on_click=adicionar_click,
        bgcolor="amber",
        color="black"
    )

    header = ft.Container(
        content=ft.Column([
            ft.Text("DISCIPLINA", size=20, color="amber"),
            ft.Text(f"{disciplina:.1f}", size=50, weight="bold"),
            ft.Text(f"OURO: {hero.ouro}", size=20, color="amber")
        ], horizontal_alignment="center"),
        alignment=ft.Alignment(0, 0), 
        padding=20
    )

    lista_attr_ui = ft.Row(spacing=20, wrap=True)
    for a in meus_focos:
        lista_attr_ui.controls.append(
            ft.Container(
                content=ft.Column([
                    ft.Text(a.nome, weight="bold"),
                    ft.Text(f"XP: {a.xp}", color="amber")
                ], horizontal_alignment="center"),
                bgcolor="#2a2a35", padding=20, border_radius=10, width=200
            )
        )

    atualizar_ui()

    page.add(
        header,
        ft.Text("SEUS FOCOS", size=20),
        lista_attr_ui,
        ft.Divider(height=40),
        ft.Row([txt_input, btn_add]),
        ft.Divider(height=40),
        ft.Text("MISSÕES ATIVAS", size=20),
        lista_missoes_ui
    )

ft.run(main)