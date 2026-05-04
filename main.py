import os

# === DESACTIVAR CLIC DERECHO / MULTITOUCH RARO ===
from kivy.config import Config
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')
# ================================================

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, ListProperty, ObjectProperty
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

<Card@BoxLayout>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    size_hint_y: None
    height: self.minimum_height + dp(10)
    canvas.before:
        Color:
            rgba: rgba("#3A1D09")  # tarjeta marrón medio
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14, 14, 14, 14]

<NutriRoot>:
    orientation: "vertical"
    canvas.before:
        Color:
            rgba: rgba("#1B0E07")   # fondo general
        Rectangle:
            pos: self.pos
            size: self.size

    # HEADER
    BoxLayout:
        size_hint_y: None
        height: dp(60)
        padding: dp(15)
        spacing: dp(10)
        canvas.before:
            Color:
                rgba: rgba("#5A2810")  # barra superior
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: "NutriApp"
            color: rgba("#FFEFD2")
            font_size: "22sp"
            bold: True
        Label:
            text: "Perú · macros crudos"
            color: rgba("#FFD588")
            font_size: "13sp"
            size_hint_x: None
            width: dp(180)

    # BUSCADOR
    BoxLayout:
        size_hint_y: None
        height: dp(75)
        padding: dp(12)
        spacing: dp(8)
        TextInput:
            id: search_box
            size_hint_x: 0.78
            hint_text: "Buscar alimento o 'lista carnes', 'lista frutas'..."
            multiline: False
            background_color: rgba("#261208")
            cursor_color: rgba("#FFB020")
            foreground_color: rgba("#FFF7E0")
            font_size: "16sp"
            padding: [dp(10), dp(18)]
            on_text_validate: root.on_search()
        Button:
            text: "Buscar"
            size_hint_x: 0.22
            background_color: rgba("#FFB020")
            color: rgba("#2A1509")
            bold: True
            font_size: "16sp"
            on_release: root.on_search()

    # SCROLL PRINCIPAL
    ScrollView:
        do_scroll_x: False
        bar_width: dp(4)
        GridLayout:
            cols: 1
            padding: dp(12)
            spacing: dp(12)
            size_hint_y: None
            height: self.minimum_height

            # RESULTADOS
            Card:
                Label:
                    id: selected_label
                    text: root.selected_food.name if root.selected_food else "Selecciona un alimento o usa 'lista ...'"
                    color: rgba("#FFEFD2")
                    font_size: "18sp"
                    bold: True
                    halign: "center"
                    valign: "middle"
                    text_size: self.width, None
                    size_hint_y: None
                    height: self.texture_size[1] + dp(8)

                Spinner:
                    id: results_spinner
                    text: "Resultados"
                    values: root.results_names
                    background_color: rgba("#261208")
                    color: rgba("#FFF7E0")
                    font_size: "16sp"
                    size_hint_y: None
                    height: dp(42)
                    on_text: root.on_select(self.text)

            # OPCIONES
            Card:
                BoxLayout:
                    size_hint_y: None
                    height: dp(40)
                    spacing: dp(8)
                    Label:
                        text: "Modo:"
                        color: rgba("#FFEFD2")
                        size_hint_x: None
                        width: dp(90)
                        font_size: "16sp"
                    Spinner:
                        id: mode_spinner
                        text: "crudo"
                        values: ["crudo", "cocido", "unidad"]
                        background_color: rgba("#261208")
                        color: rgba("#FFF7E0")
                        font_size: "16sp"
                        on_text: root.update_visible_fields()

                BoxLayout:
                    size_hint_y: None
                    height: dp(40)
                    spacing: dp(8)
                    Label:
                        id: cook_label
                        text: "Cocción:"
                        color: rgba("#FFEFD2")
                        size_hint_x: None
                        width: dp(90)
                        font_size: "16sp"
                    Spinner:
                        id: cook_spinner
                        text: "hervido"
                        values: ["hervido", "plancha", "frito", "guisado", "horno", "sancochado"]
                        background_color: rgba("#261208")
                        color: rgba("#FFF7E0")
                        font_size: "16sp"

                BoxLayout:
                    size_hint_y: None
                    height: dp(40)
                    spacing: dp(8)
                    Label:
                        text: "Cantidad:"
                        color: rgba("#FFEFD2")
                        size_hint_x: None
                        width: dp(90)
                        font_size: "16sp"
                    TextInput:
                        id: amount_box
                        text: "100"
                        multiline: False
                        input_filter: "float"
                        background_color: rgba("#261208")
                        foreground_color: rgba("#FFF7E0")
                        cursor_color: rgba("#FFB020")
                        font_size: "18sp"
                        padding: [dp(10), dp(10)]

            # BOTÓN CALCULAR
            Card:
                size_hint_y: None
                height: dp(60)
                Button:
                    text: "Calcular macros"
                    font_size: "18sp"
                    bold: True
                    background_color: rgba("#FFB020")
                    color: rgba("#2A1509")
                    on_press: root.on_calculate()

            # AGREGAR A LISTA DEL DÍA
            Card:
                BoxLayout:
                    size_hint_y: None
                    height: dp(50)
                    spacing: dp(8)
                    Label:
                        text: "Lista del día:"
                        color: rgba("#FFEFD2")
                        size_hint_x: None
                        width: dp(110)
                        font_size: "16sp"
                    Button:
                        text: "Agregar alimento"
                        background_color: rgba("#FFB020")
                        color: rgba("#2A1509")
                        font_size: "16sp"
                        bold: True
                        on_press: root.on_add_food()
                    Button:
                        text: "Limpiar lista"
                        background_color: rgba("#261208")
                        color: rgba("#FFF7E0")
                        font_size: "14sp"
                        on_press: root.on_clear_list()

            # RESUMEN DEL DÍA
            Card:
                Label:
                    id: summary_label
                    text: root.summary_text
                    markup: True
                    color: rgba("#FFF7E0")
                    font_size: "15sp"
                    text_size: self.width - dp(20), None
                    halign: "left"
                    valign: "top"
                    size_hint_y: None
                    height: self.texture_size[1] + dp(20)

            # RESULTADO DEL ÚLTIMO CÁLCULO
            Card:
                Label:
                    id: output_label
                    text: root.output_text
                    color: rgba("#FFF7E0")
                    font_size: "16sp"
                    text_size: self.width - dp(20), None
                    halign: "left"
                    valign: "top"
                    size_hint_y: None
                    height: self.texture_size[1] + dp(20)
"""

class NutriRoot(BoxLayout):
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
        base_path = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(base_path, "tabla_peru_macros_crudo.csv")
        self.foods = nc.load_foods(csv_path)

        # lista de alimentos agregados
        self.day_items = []   # cada item: dict con name, grams_raw, kcal, protein, fat, carb
        self.last_result = None

    def on_kv_post(self, widget):
        self.update_visible_fields()

    def update_visible_fields(self):
        mode = self.ids.mode_spinner.text
        if mode == "crudo":
            self.ids.cook_spinner.disabled = True
            self.ids.cook_spinner.opacity = 0.3
            self.ids.cook_label.opacity = 0.3
        else:
            self.ids.cook_spinner.disabled = False
            self.ids.cook_spinner.opacity = 1
            self.ids.cook_label.opacity = 1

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
        except:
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

class NutriApp(App):
    def build(self):
        self.title = "NutriApp"
        Builder.load_string(KV)
        return NutriRoot()

if __name__ == "__main__":
    NutriApp().run()

