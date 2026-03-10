from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window

# imports para lista e botão à direita
from kivymd.uix.list import OneLineAvatarIconListItem, IconRightWidget
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.uix.textfield import MDTextField

#Clock
from kivy.clock import Clock
from kivy.animation import Animation

#java
#from jnius import autoclass
from datetime import datetime, timedelta

# imports Screen
from Screen.Main_screen.Main_screen import MainScreen
from Screen.Cadastro_screen.Cadastro_screen import CadastroScreen
from Screen.Consulta_screen.Consulta_screen import ConsultaScreen
from Screen.Sobre_screen.Sobre_screen import SobreScreen


#Window.size = (360, 640)


class MainApp(MDApp):

    remedios = []  # lista para guardar os remédios cadastrados
    _confirm_dialog = None
    _edit_dialog = None
    _menu_dialog = None

    def build(self):
        self.title = "Dose Certa"
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"

        sm = ScreenManager()

        # Carregar os arquivos .kv
        Builder.load_file("Screen/Main_screen/Main_screen.kv")
        Builder.load_file("Screen/Cadastro_screen/Cadastro_screen.kv")
        Builder.load_file("Screen/Consulta_screen/Consulta_screen.kv")
        Builder.load_file("Screen/Sobre_screen/Sobre_screen.kv")

        # Adicionar telas
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(CadastroScreen(name="cadastro"))
        sm.add_widget(ConsultaScreen(name="consulta"))
        sm.add_widget(SobreScreen(name="sobre"))

        return sm

#Salvar os remédios
    def salvarRemedio(self):
        # pega a tela atual
        cadastro_screen = self.root.get_screen("cadastro")

        # pega o valor do campo
        nome = cadastro_screen.ids.nome_remedio.text.strip()
        hora = cadastro_screen.ids.hora_remedio.text.strip()
        minuto = cadastro_screen.ids.minuto_remedio.text.strip()

        # Limpa mensagens anteriores
        cadastro_screen.ids.ok_label.text = ""
        cadastro_screen.ids.error_label.text = ""

        if not nome or not hora or not minuto:
            print("Preencha nome, hora e minuto")
            cadastro_screen.ids.error_label.text = "Preencha todos os campos."
            Clock.schedule_once(lambda dt: self.limpar_msg(cadastro_screen), 5)
            return

        try:
            hora_int = int(hora)
            minuto_int = int(minuto)
            if not (0 <= hora_int < 24 and 0 <= minuto_int < 60):
                raise ValueError
        except ValueError:
            cadastro_screen.ids.error_label.text = "Horário inválido!"
            Clock.schedule_once(lambda dt: self.limpar_msg(cadastro_screen), 5)
            print("Horário inválido")
            return

        horario_formatado = f"{hora_int:02d}:{minuto_int:02d}"
        # Salva como dicionário
        self.remedios.append({'nome': nome, 'hora': horario_formatado})
        self.agendar_alarme(nome, hora_int, minuto_int)

        cadastro_screen.ids.error_label.text = ""
        cadastro_screen.ids.ok_label.text = "Medicamento Cadastrado com sucesso!"
        Clock.schedule_once(lambda dt: self.limpar_msg(cadastro_screen), 5)

        # limpa o campo após salvar
        cadastro_screen.ids.nome_remedio.text = ""
        cadastro_screen.ids.hora_remedio.text = ""
        cadastro_screen.ids.minuto_remedio.text = ""

        print("Lista de remédios:", self.remedios)

    # 🔴 Desativado para não dar erro no Android
    def agendar_alarme(self,remedio, hora, minuto):
        print("agendar_alarme chamado, mas função ainda não implementada no Android.")
        pass
        #AlarmScheduler = autoclass("org.lsim.dosecerta.AlarmScheduler")
        #PythonActivity = autoclass("org.kivy.android.PythonActivity")
        #context = PythonActivity.mActivity

        # Converte hora/minuto para o timestamp de hoje
        #agora = datetime.now()
        #horario = agora.replace(hour=hora, minute=minuto, second=0, microsecond=0)

        # Se o horário já passou hoje, agenda para amanhã
        #if horario < agora:
        #    horario += timedelta(days=1)

        #trigger_time = int(horario.timestamp() * 1000)  # em ms

        # Agenda o alarme
        #AlarmScheduler.setAlarm(context, trigger_time, remedio)

    def limpar_msg(self, cadastro_screen):
        anim = Animation(opacity=0, duration=1.5)
        anim.bind(on_complete=lambda *args: self.reset_label(cadastro_screen))
        anim.start(cadastro_screen.ids.error_label)
        anim.start(cadastro_screen.ids.ok_label)

    def reset_label(self, cadastro_screen):
        cadastro_screen.ids.error_label.text = ""
        cadastro_screen.ids.error_label.opacity = 1
        cadastro_screen.ids.error_label.text_color = (1, 0, 0, 1)  # volta para vermelho

        cadastro_screen.ids.ok_label.opacity = 1
        cadastro_screen.ids.ok_label.text = ""
        cadastro_screen.ids.ok_label.text_color = (0.1, 1, 0.5, 1 )  # volta para verde


    def Dialog_nome(self):
        self._nome_dialog = MDDialog(
            title="Nome do Medicamento",
            text="Digite o nome do medicamento",
            buttons=[
                MDFlatButton(
                    text='FECHAR',
                    on_release=lambda x: self._nome_dialog.dismiss()
                ),
            ],

        )
        self._nome_dialog.open()

    def Dialog_hora(self):
        self._hora_dialog = MDDialog(
            title="Horário",
            text="Digite o horário que deseja tomar o medicamento",
            buttons=[
                MDFlatButton(
                    text='FECHAR',
                    on_release=lambda x: self._hora_dialog.dismiss()
                ),
            ],

        )
        self._hora_dialog.open()




    def formatar_hora(self, campo):
        texto = campo.text.replace(":", "")  # remove ":"
        if not texto.isdigit():
            campo.text = "".join(filter(str.isdigit, texto))
            return

        if len(texto) > 4:
            texto = texto[:4]

        # aplica a máscara HH:MM
        if len(texto) >= 3:
            campo.text = f"{texto[:2]}:{texto[2:]}"
        elif len(texto) >= 1:
            campo.text = texto


    def atualizarConsulta(self):
        consulta_screen = self.root.get_screen("consulta")
        lista = consulta_screen.ids.lista_remedios
        lista.clear_widgets()  # limpa antes de adicionar

        if not self.remedios:
            consulta_screen.ids.empty_list.text = "Não existe medicamento cadastrado!"
        else:
            consulta_screen.ids.empty_list.text = ""

        for i, r in enumerate(self.remedios):
            # cria item com texto e adiciona menu a direita
            item = OneLineAvatarIconListItem(text=f"{r['nome']} — {r['hora']}")

            # Botão de menu ⋮
            menu_btn = IconRightWidget(
                icon="dots-vertical",
                on_release=lambda btn, idx=i: self.abrirMenuRemedio(idx)
            )
            item.add_widget(menu_btn)

            lista.add_widget(item)

        self.root.current = "consulta"

    def abrirMenuRemedio(self, index):
         #"""Abre menu de opções (editar ou excluir)"""
        if index < 0 or index >= len(self.remedios):
            return

        r = self.remedios[index]
        self._menu_dialog = MDDialog(
            title=f"Opções para {r['nome']}",
            buttons=[
                MDFlatButton(
                    text='EDITAR HORÁRIO',
                    on_release=lambda x, idx=index: self._editarHorarioMenu(idx)
                ),
                MDFlatButton(
                    text='EXCLUIR',
                    on_release=lambda x,  idx=index: self._removerMenu(idx)
                ),
                MDFlatButton(
                    text='CANCELAR',
                    on_release=lambda x: self._menu_dialog.dismiss()
                ),
            ],

        )
        self._menu_dialog.open()

    def _editarHorarioMenu(self, index):
        """Remove e atualiza lista"""
        if self._menu_dialog:
            self._menu_dialog.dismiss()
        self.editarHorario(index)

    def _removerMenu(self, index):
        if self._menu_dialog:
            self._menu_dialog.dismiss()
        self.confirm_remover(index)

    def confirm_remover(self, index):
        if index < 0 or index >= len(self.remedios):
            return
        r = self.remedios[index]

        self._confirm_dialog = MDDialog(
            title="Confirmar remoção",
            text=f"Deseja remover '{r['nome']}' — {r['hora']}?",
            buttons=[
                MDFlatButton(text="CANCELAR", on_release=lambda x: self._confirm_dialog.dismiss()),
                MDFlatButton(text="REMOVER", on_release=lambda x, idx=index: self._remover_confirm(idx)),
            ],
        )
        self._confirm_dialog.open()


    def _remover_confirm(self, index):
        if 0 <= index < len(self.remedios):
            self.remedios.pop(index)
        if self._confirm_dialog:
            self._confirm_dialog.dismiss()
        self.atualizarConsulta()

    def editarHorario(self, index):
        if index < 0 or index >= len(self.remedios):
            return
        r = self.remedios[index]

        # campo para novo horário
        self.hora_field = MDTextField(
            text=r['hora'],
            hint_text="Novo horário (ex: 08:00)",
            size_hint_x=1
        )

        self._edit_dialog = MDDialog(
            title=f"Editar horário de {r['nome']}",
            type="custom",
            content_cls=self.hora_field,
            buttons=[
                MDFlatButton(text="CANCELAR", on_release=lambda x: self._edit_dialog.dismiss()),
                MDFlatButton(text="SALVAR", on_release=lambda x, idx=index: self._salvarHorario(idx)),
            ],
        )
        self._edit_dialog.open()

    def _salvarHorario(self, index):
        novo_horario = self.hora_field.text.strip()
        if novo_horario:
            self.remedios[index]['hora'] = novo_horario
        if self._edit_dialog:
            self._edit_dialog.dismiss()
        self.atualizarConsulta()



if __name__ == "__main__":
    MainApp().run()