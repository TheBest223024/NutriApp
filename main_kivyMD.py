import os
import sys


from kivy.config import Config
Config.set("input", "mouse", "mouse,multitouch_on_demand")  # quita clic derecho raro

from kivy.lang import Builder
from kivy.metrics import dp
from kivy.utils import get_color_from_hex as rgba

from kivy.properties import StringProperty, ListProperty, ObjectProperty

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.toolbar import MDTopAppBar


import nutri_core as nc

# Mapeo de categorías -> grupos oficiales de la tabla
CATEGORY_MAP = {
    "carnes": ["F"],
    "pescados": ["E"],
    "huevos": ["J"],
    "lacteos": ["G"],
    "cereales": ["A"],
    "legumbres": ["T"],
    "tuberculos": ["U"],
    "verduras": ["B"],
    "frutas": ["C"],
    "semillas": ["D"],
    "grasas": ["D"],
    "otros": ["H", "K", "L", "Q"],
}

KV = """
#:import rgba kivy.utils.get_color_from_hex
#:import dp kivy.metrics.dp

<NutriRoot>:
    orientation: "vertical"
    md_bg_color: rgba("#1B0E07")

    MDTopAppBar:
        title: "NutriApp"
        elevation: 4
        md_bg_color: rgba("#5A2810")
        specific_text_color: rgba("#FFEFD2")

    MDBoxLayout:
        orientation: "vertical"
        padding: dp(12), dp(4), dp(12), dp(4)
        spacing: dp(8)

        # BUSCADOR
        MDBoxLayout:
            spacing: dp(8)
            size_hint_y: None
            height: dp(86)

            MDTextField:
                id: search_box
                hint_text: "Buscar alimento o 'lista carnes', 'lista frutas'..."
                mode: "rectangle"
                helper_text: "Ej: pollo, platano, yogurt"
                helper_text_mode: "on_focus"
                size_hint_x: 0.78
                font_size: "20sp"
                height: dp(56)
                size_hint_y: None
                text_color_normal: rgba("#FFF7E0")
                text_color_focus: rgba("#FFF7E0")
                line_color_normal: rgba("#FFB020")
                line_color_focus: rgba("#FFB020")
                on_text_validate: root.on_search()

            MDRaisedButton:
                text: "Buscar"
                size_hint_x: 0.22
                md_bg_color: rgba("#FFB020")
                text_color: rgba("#2A1509")
                on_release: root.on_search()

        # SCROLL PRINCIPAL
        MDScrollView:
            do_scroll_x: False

            MDBoxLayout:
                id: content_box
                orientation: "vertical"
                padding: dp(4), dp(4), dp(4), dp(24)
                spacing: dp(12)
                adaptive_height: True

                # CARD: RESULTADO SELECCIONADO
                MDCard:
                    orientation: "vertical"
                    padding: dp(12)
                    spacing: dp(8)
                    radius: [16, 16, 16, 16]
                    md_bg_color: rgba("#3A1D09")
                    size_hint_y: None
                    height: self.minimum_height

                    MDLabel:
                        id: selected_label
                        text: root.selected_food.name if root.selected_food else "Selecciona un alimento o usa 'lista ...'"
                        halign: "center"
                        theme_text_color: "Custom"
                        text_color: rgba("#FFEFD2")
                        font_style: "H6"
                        size_hint_y: None
                        height: self.texture_size[1] + dp(8)

                    MDDropDownItem:
                        id: results_spinner
                        text: "Resultados"
                        pos_hint: {"center_x": 0.5}
                        on_release: root.open_results_menu()

                # CARD: OPCIONES
                MDCard:
                    orientation: "vertical"
                    padding: dp(12)
                    spacing: dp(10)
                    radius: [16, 16, 16, 16]
                    md_bg_color: rgba("#3A1D09")
                    size_hint_y: None
                    height: self.minimum_height

                    MDBoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        spacing: dp(8)
                        MDLabel:
                            text: "Modo:"
                            size_hint_x: None
                            width: dp(80)
                            theme_text_color: "Custom"
                            text_color: rgba("#FFEFD2")
                        MDDropDownItem:
                            id: mode_spinner
                            text: "crudo"
                            on_release: root.open_mode_menu()

                    MDBoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        spacing: dp(8)
                        MDLabel:
                            id: cook_label
                            text: "Cocción:"
                            size_hint_x: None
                            width: dp(80)
                            theme_text_color: "Custom"
                            text_color: rgba("#FFEFD2")
                        MDDropDownItem:
                            id: cook_spinner
                            text: "hervido"
                            on_release: root.open_cook_menu()

                    MDBoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        spacing: dp(8)
                        MDLabel:
                            text: "Cantidad:"
                            size_hint_x: None
                            width: dp(80)
                            theme_text_color: "Custom"
                            text_color: rgba("#FFEFD2")

                        MDTextField:
                            id: amount_box
                            text: "100"
                            mode: "rectangle"
                            input_filter: "float"
                            hint_text: "g o unidades"
                            size_hint_x: 0.4
                            text_color_normal: rgba("#FFF7E0")
                            text_color_focus: rgba("#FFF7E0")
                            line_color_normal: rgba("#FFB020")
                            line_color_focus: rgba("#FFB020")

                # BOTÓN CALCULAR
                MDRaisedButton:
                    text: "Calcular macros"
                    md_bg_color: rgba("#FFB020")
                    text_color: rgba("#2A1509")
                    font_style: "Button"
                    size_hint_y: None
                    height: dp(48)
                    on_release: root.on_calculate()

                # CARD: LISTA DEL DÍA
                MDCard:
                    orientation: "vertical"
                    padding: dp(12)
                    spacing: dp(6)
                    radius: [16, 16, 16, 16]
                    md_bg_color: rgba("#3A1D09")
                    size_hint_y: None
                    height: self.minimum_height

                    MDBoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        spacing: dp(8)
                        MDLabel:
                            text: "Lista del día:"
                            size_hint_x: None
                            width: dp(110)
                            theme_text_color: "Custom"
                            text_color: rgba("#FFEFD2")
                        MDRaisedButton:
                            text: "Agregar alimento"
                            md_bg_color: rgba("#FFB020")
                            text_color: rgba("#2A1509")
                            on_release: root.on_add_food()
                        MDFlatButton:
                            text: "Limpiar lista"
                            theme_text_color: "Custom"
                            text_color: rgba("#FFF7E0")
                            on_release: root.on_clear_list()

                    MDLabel:
                        id: summary_label
                        text: root.summary_text
                        markup: True
                        theme_text_color: "Custom"
                        text_color: rgba("#FFF7E0")
                        font_style: "Body2"
                        halign: "left"
                        size_hint_y: None
                        text_size: self.width - dp(12), None
                        height: self.texture_size[1] + dp(6)

                # CARD: RESULTADO DEL ÚLTIMO CÁLCULO
                MDCard:
                    orientation: "vertical"
                    padding: dp(12)
                    spacing: dp(6)
                    radius: [16, 16, 16, 16]
                    md_bg_color: rgba("#3A1D09")
                    size_hint_y: None
                    height: self.minimum_height

                    MDLabel:
                        id: output_label
                        text: root.output_text
                        theme_text_color: "Custom"
                        text_color: rgba("#FFF7E0")
                        font_style: "Body1"
                        halign: "left"
                        size_hint_y: None
                        text_size: self.width - dp(12), None
                        height: self.texture_size[1] + dp(6)
"""


class NutriRoot(MDBoxLayout):
    results_names = ListProperty([])
    output_text = StringProperty(
        "Listo para usar.\n\n"
        "Ejemplos: 'pollo', 'platano', 'yogurt'.\n"
        "Comandos: 'lista carnes', 'lista frutas', "
        "'lista cereales', 'lista todos'..."
    )
    summary_text = StringProperty(
        "[b]Lista del día[/b]\n"
        "Aún no has agregado alimentos."
    )

    foods = ListProperty([])
    selected_food = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Soporte para .py y .exe
        if getattr(sys, "frozen", False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))

        csv_path = os.path.join(base_path, "tabla_peru_macros_crudo.csv")
        self.foods = nc.load_foods(csv_path)

        self.day_items = []     # lista del día
        self.last_result = None  # último cálculo

        # menús de KivyMD para dropdowns
        self.results_menu = None
        self.mode_menu = None
        self.cook_menu = None

    # --------- MENÚS DESPLEGABLES (MDDropDownItem) ---------
    def open_results_menu(self):
        from kivymd.uix.menu import MDDropdownMenu

        if not hasattr(self, "results") or not self.results_names:
            return

        menu_items = [
            {
                "text": name,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=name: self._select_result(x),
            }
            for name in self.results_names
        ]

        if self.results_menu:
            self.results_menu.dismiss()

        self.results_menu = MDDropdownMenu(
            caller=self.ids.results_spinner,
            items=menu_items,
            width_mult=4,
        )
        self.results_menu.open()

    def _select_result(self, text):
        if self.results_menu:
            self.results_menu.dismiss()
        self.on_select(text)
        self.ids.results_spinner.text = text

    def open_mode_menu(self):
        from kivymd.uix.menu import MDDropdownMenu

        options = ["crudo", "cocido", "unidad"]
        menu_items = [
            {
                "text": m,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=m: self._select_mode(x),
            }
            for m in options
        ]

        if self.mode_menu:
            self.mode_menu.dismiss()

        self.mode_menu = MDDropdownMenu(
            caller=self.ids.mode_spinner,
            items=menu_items,
            width_mult=3,
        )
        self.mode_menu.open()

    def _select_mode(self, mode):
        if self.mode_menu:
            self.mode_menu.dismiss()
        self.ids.mode_spinner.text = mode
        self.update_visible_fields()

    def open_cook_menu(self):
        from kivymd.uix.menu import MDDropdownMenu

        options = ["hervido", "plancha", "frito", "guisado", "horno", "sancochado"]
        menu_items = [
            {
                "text": c,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=c: self._select_cook(x),
            }
            for c in options
        ]

        if self.cook_menu:
            self.cook_menu.dismiss()

        self.cook_menu = MDDropdownMenu(
            caller=self.ids.cook_spinner,
            items=menu_items,
            width_mult=3,
        )
        self.cook_menu.open()

    def _select_cook(self, cook):
        if self.cook_menu:
            self.cook_menu.dismiss()
        self.ids.cook_spinner.text = cook

    # ---------- VISIBILIDAD ----------
    def on_kv_post(self, base_widget):
        self.update_visible_fields()

    def update_visible_fields(self):
        mode = self.ids.mode_spinner.text
        cook_spinner = self.ids.cook_spinner
        cook_label = self.ids.cook_label

        if mode == "crudo":
            cook_spinner.disabled = True
            cook_spinner.text = "hervido"
            cook_spinner.opacity = 0.3
            cook_label.opacity = 0.3
        else:
            cook_spinner.disabled = False
            cook_spinner.opacity = 1
            cook_label.opacity = 1

    # ---------- BÚSQUEDA ----------
    def _set_results(self, results, msg_if_empty):
        if not results:
            self.results_names = []
            self.selected_food = None
            self.ids.selected_label.text = "Sin resultados"
            self.output_text = msg_if_empty
            return

        self.results = results
        self.results_names = [f.name for f in results]
        self.selected_food = results[0]
        self.ids.selected_label.text = self.selected_food.name
        self.output_text = "Resultados listos. Elige uno."
        self.ids.results_spinner.text = "Resultados"

    def on_search(self):
        query = self.ids.search_box.text.strip()
        if not query:
            self.output_text = "Escribe algo para buscar."
            return

        low = query.lower()

        # COMANDOS "lista ..."
        if low.startswith("lista"):
            parts = low.split(maxsplit=1)
            if len(parts) == 1:
                self.output_text = (
                    "Usa: lista carnes / lista cereales / lista frutas / "
                    "lista legumbres / lista todos."
                )
                return
            arg = parts[1].strip()

            if arg == "todos":
                results = sorted(self.foods, key=lambda x: x.name.lower())
                self._set_results(results, "No hay alimentos.")
                return

            if arg in CATEGORY_MAP:
                groups = set(CATEGORY_MAP[arg])
                results = [f for f in self.foods if f.group in groups]
                results = sorted(results, key=lambda x: x.name.lower())
                self._set_results(results, f"No hay alimentos en '{arg}'.")
                return
            else:
                self.output_text = (
                    "Categoría no reconocida. Prueba: lista carnes, lista frutas, "
                    "lista cereales, lista legumbres, lista todos."
                )
                return

        # BÚSQUEDA NORMAL
        results = nc.search_foods(self.foods, query)
        self._set_results(results, "No se encontraron alimentos con ese nombre.")

    def on_select(self, text):
        if not hasattr(self, "results"):
            return
        for f in self.results:
            if f.name == text:
                self.selected_food = f
                self.ids.selected_label.text = f.name
                break

    # ---------- CÁLCULO ----------
    def on_calculate(self):
        if not self.selected_food:
            self.output_text = "Selecciona un alimento."
            return

        mode = self.ids.mode_spinner.text
        cook = self.ids.cook_spinner.text

        try:
            amount = float(self.ids.amount_box.text or "0")
        except Exception:
            self.output_text = "Cantidad inválida."
            return

        if amount <= 0:
            self.output_text = "La cantidad debe ser mayor que 0."
            return

        food = self.selected_food

        try:
            if mode == "crudo":
                res = nc.calc_from_raw(food, amount)
            elif mode == "cocido":
                is_protein = food.protein_g > 8
                res = nc.calc_from_cooked(food, amount, cook, is_protein)
            else:  # unidad
                unit_w = nc.guess_unit_weight(food)
                if unit_w is None:
                    self.output_text = (
                        "Este alimento no está configurado para medirse por unidad.\n"
                        "Usa gramos en vez de unidades."
                    )
                    return
                res = nc.calc_from_units(food, amount)
        except Exception as e:
            self.output_text = f"Error: {e}"
            return

        self.last_result = {"food": food, "res": res}

        self.output_text = (
            f"{food.name}\n"
            f"Equivalente crudo: {res['grams_raw']:.1f} g\n"
            f"Kcal: {res['kcal']:.1f}\n"
            f"Proteínas: {res['protein_g']:.1f} g\n"
            f"Grasas: {res['fat_g']:.1f} g\n"
            f"Carbohidratos: {res['carb_total_g']:.1f} g"
        )

    # ---------- LISTA DEL DÍA ----------
    def on_add_food(self):
        if not self.last_result:
            self.output_text = "Primero calcula un alimento y luego lo agregas."
            return

        food = self.last_result["food"]
        res = self.last_result["res"]

        item = {
            "name": food.name,
            "grams_raw": res["grams_raw"],
            "kcal": res["kcal"],
            "protein": res["protein_g"],
            "fat": res["fat_g"],
            "carb": res["carb_total_g"],
        }
        self.day_items.append(item)
        self._update_summary()
        self.output_text = f"{food.name} añadido a la lista del día."

    def on_clear_list(self):
        self.day_items = []
        self._update_summary()
        self.output_text = "Lista del día vaciada."

    def _update_summary(self):
        if not self.day_items:
            self.summary_text = (
                "[b]Lista del día[/b]\n"
                "Aún no has agregado alimentos."
            )
            return

        lines = ["[b]Lista del día[/b]"]
        total_kcal = total_p = total_f = total_c = 0.0

        for i in self.day_items:
            lines.append(
                f"• {i['name']} ({i['grams_raw']:.0f} g crudos) – "
                f"{i['kcal']:.0f} kcal"
            )
            total_kcal += i["kcal"]
            total_p += i["protein"]
            total_f += i["fat"]
            total_c += i["carb"]

        lines.append("")
        lines.append(
            f"[b]Totales:[/b] {total_kcal:.0f} kcal · "
            f"Prot {total_p:.1f} g · Grasas {total_f:.1f} g · "
            f"Carbs {total_c:.1f} g"
        )
        self.summary_text = "\n".join(lines)


class NutriMDApp(MDApp):
    def build(self):
        self.title = "NutriApp"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Orange"
        Builder.load_string(KV)
        return NutriRoot()
        

if __name__ == "__main__":
    NutriMDApp().run()
