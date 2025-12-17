# Конфигуратор ПК PRO
# CustomTkinter • Проверка совместимости • Проверка мощности БП
# Переключение валют • Автоподбор под бюджет • Расширенный ассортимент

import customtkinter as ctk
from tkinter import messagebox, filedialog
import json

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Курсы валют (условные, можно обновлять)
CURRENCY_RATES = {
    "₽": 1,
    "$": 0.011,
    "€": 0.01
}

class PCConfiguratorGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PC Configurator PRO")
        self.geometry("620x680")

        self.currency = "₽"
        self.selected = {}
        self.combos = {}

        # Расширенный ассортимент + энергопотребление (TDP)
        self.components = {
            "CPU": {
                "Intel i3-12100F": {"price": 9000, "socket": "LGA1700", "tdp": 58},
                "Intel i5-12400F": {"price": 14500, "socket": "LGA1700", "tdp": 65},
                "Intel i7-12700F": {"price": 26500, "socket": "LGA1700", "tdp": 125},
                "Intel i9-12900K": {"price": 42000, "socket": "LGA1700", "tdp": 241},
                "Ryzen 5 3600": {"price": 11000, "socket": "AM4", "tdp": 65},
                "Ryzen 5 5600": {"price": 13500, "socket": "AM4", "tdp": 65},
                "Ryzen 7 5800X": {"price": 26000, "socket": "AM4", "tdp": 105},
                "Ryzen 9 5900X": {"price": 38000, "socket": "AM4", "tdp": 105}
            },
            "Motherboard": {
                "H610 DDR4": {"price": 8000, "socket": "LGA1700", "ram": "DDR4"},
                "B660 DDR4": {"price": 11000, "socket": "LGA1700", "ram": "DDR4"},
                "Z690 DDR5": {"price": 20000, "socket": "LGA1700", "ram": "DDR5"},
                "B450 DDR4": {"price": 9000, "socket": "AM4", "ram": "DDR4"},
                "B550 DDR4": {"price": 12000, "socket": "AM4", "ram": "DDR4"},
                "X570 DDR4": {"price": 18000, "socket": "AM4", "ram": "DDR4"}
            },
            "RAM": {
                "16 GB DDR4": {"price": 4500, "type": "DDR4"},
                "32 GB DDR4": {"price": 8000, "type": "DDR4"},
                "16 GB DDR5": {"price": 9000, "type": "DDR5"},
                "32 GB DDR5": {"price": 12000, "type": "DDR5"},
                "64 GB DDR5": {"price": 22000, "type": "DDR5"}
            },
            "GPU": {
                "GTX 1660 Super": {"price": 20000, "tdp": 125},
                "RTX 3060": {"price": 28000, "tdp": 170},
                "RTX 4060": {"price": 33000, "tdp": 115},
                "RTX 4070": {"price": 60000, "tdp": 200},
                "RTX 4080": {"price": 95000, "tdp": 320},
                "RX 6600": {"price": 24000, "tdp": 132},
                "RX 7600": {"price": 32000, "tdp": 165},
                "RX 7800 XT": {"price": 58000, "tdp": 263}
            },
            "Storage": {
                "500 GB SATA SSD": {"price": 3500},
                "1 TB SATA SSD": {"price": 5500},
                "1 TB NVMe": {"price": 6000},
                "2 TB NVMe": {"price": 11000},
                "4 TB NVMe": {"price": 22000}
            },
            "PSU": {
                "500W Bronze": {"price": 4500, "power": 500},
                "600W Bronze": {"price": 5500, "power": 600},
                "750W Gold": {"price": 9000, "power": 750},
                "850W Gold": {"price": 13000, "power": 850},
                "1000W Gold": {"price": 18000, "power": 1000}
            }
        }

        self.build_ui()

    # ---------- UI ----------
    def build_ui(self):
        ctk.CTkLabel(self, text="PC Configurator PRO", font=("Arial", 22, "bold")).pack(pady=10)

        # Валюта
        currency_frame = ctk.CTkFrame(self)
        currency_frame.pack(padx=20, pady=5, fill="x")
        ctk.CTkLabel(currency_frame, text="Валюта").pack(side="left", padx=10)
        self.currency_box = ctk.CTkComboBox(currency_frame, values=list(CURRENCY_RATES.keys()), command=self.change_currency)
        self.currency_box.set(self.currency)
        self.currency_box.pack(side="right", padx=10)

        # Компоненты
        for category in self.components:
            frame = ctk.CTkFrame(self)
            frame.pack(fill="x", padx=20, pady=5)

            ctk.CTkLabel(frame, text=category, width=140, anchor="w").pack(side="left", padx=10)
            combo = ctk.CTkComboBox(frame, values=list(self.components[category].keys()), width=350,
                                    command=lambda val, c=category: self.select_component(c, val))
            combo.pack(side="right", padx=10)
            self.combos[category] = combo

        # Бюджет
        budget_frame = ctk.CTkFrame(self)
        budget_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(budget_frame, text="Бюджет").pack(side="left", padx=10)
        self.budget_entry = ctk.CTkEntry(budget_frame, placeholder_text="Введите сумму")
        self.budget_entry.pack(side="left", padx=10)
        ctk.CTkButton(budget_frame, text="Автоподбор", command=self.auto_build).pack(side="right", padx=10)

        self.total_label = ctk.CTkLabel(self, text="Итого: 0", font=("Arial", 16, "bold"))
        self.total_label.pack(pady=15)

        ctk.CTkButton(self, text="Сохранить сборку", command=self.save_build).pack(pady=10)

    # ---------- Logic ----------
    def select_component(self, category, name):
        self.selected[category] = self.components[category][name] | {"name": name}
        if not self.check_compatibility() or not self.check_power():
            messagebox.showerror("Ошибка", "Несовместимые компоненты или недостаточная мощность БП")
            self.selected.pop(category)
            self.combos[category].set("")
            return
        self.update_total()

    def check_compatibility(self):
        cpu = self.selected.get("CPU")
        mb = self.selected.get("Motherboard")
        ram = self.selected.get("RAM")
        if cpu and mb and cpu.get("socket") != mb.get("socket"):
            return False
        if mb and ram and ram.get("type") != mb.get("ram"):
            return False
        return True

    def check_power(self):
        psu = self.selected.get("PSU")
        if not psu:
            return True
        cpu = self.selected.get("CPU", {})
        gpu = self.selected.get("GPU", {})
        required = cpu.get("tdp", 0) + gpu.get("tdp", 0) + 100
        return psu.get("power", 0) >= required

    def update_total(self):
        total_rub = sum(item["price"] for item in self.selected.values())
        total = int(total_rub * CURRENCY_RATES[self.currency])
        self.total_label.configure(text=f"Итого: {total} {self.currency}")

    def change_currency(self, value):
        self.currency = value
        self.update_total()

    def auto_build(self):
        try:
            budget_rub = float(self.budget_entry.get()) / CURRENCY_RATES[self.currency]
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный бюджет")
            return

        # Сброс
        self.selected.clear()
        for combo in self.combos.values():
            combo.set("")

        total = 0

        # 1. CPU (самый важный)
        for name, data in sorted(self.components["CPU"].items(), key=lambda x: x[1]["price"], reverse=True):
            if total + data["price"] <= budget_rub:
                self.selected["CPU"] = data | {"name": name}
                self.combos["CPU"].set(name)
                total += data["price"]
                break

        # 2. Материнка под CPU
        cpu = self.selected.get("CPU")
        if not cpu:
            messagebox.showerror("Ошибка", "Бюджет слишком мал")
            return

        for name, data in sorted(self.components["Motherboard"].items(), key=lambda x: x[1]["price"]):
            if data["socket"] == cpu["socket"] and total + data["price"] <= budget_rub:
                self.selected["Motherboard"] = data | {"name": name}
                self.combos["Motherboard"].set(name)
                total += data["price"]
                break

        # 3. RAM под материнку
        mb = self.selected.get("Motherboard")
        for name, data in sorted(self.components["RAM"].items(), key=lambda x: x[1]["price"]):
            if mb and data["type"] == mb["ram"] and total + data["price"] <= budget_rub:
                self.selected["RAM"] = data | {"name": name}
                self.combos["RAM"].set(name)
                total += data["price"]
                break

        # 4. GPU (максимально возможная)
        for name, data in sorted(self.components["GPU"].items(), key=lambda x: x[1]["price"], reverse=True):
            if total + data["price"] <= budget_rub:
                self.selected["GPU"] = data | {"name": name}
                self.combos["GPU"].set(name)
                total += data["price"]
                break

        # 5. Накопитель (минимум 1 TB)
        for name, data in sorted(self.components["Storage"].items(), key=lambda x: x[1]["price"]):
            if total + data["price"] <= budget_rub:
                self.selected["Storage"] = data | {"name": name}
                self.combos["Storage"].set(name)
                total += data["price"]
                break

        # 6. БП с запасом
        required_power = self.selected.get("CPU", {}).get("tdp", 0) + \
                         self.selected.get("GPU", {}).get("tdp", 0) + 100

        for name, data in sorted(self.components["PSU"].items(), key=lambda x: x[1]["power"]):
            if data["power"] >= required_power and total + data["price"] <= budget_rub:
                self.selected["PSU"] = data | {"name": name}
                self.combos["PSU"].set(name)
                total += data["price"]
                break

        self.update_total()

    def save_build(self):
        if not self.selected:
            messagebox.showwarning("Ошибка", "Сборка пуста")
            return
        data = {
            "currency": self.currency,
            "components": self.selected,
            "total_rub": sum(v["price"] for v in self.selected.values())
        }
        path = filedialog.asksaveasfilename(defaultextension=".json")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Готово", "Сборка сохранена")


if __name__ == "__main__":
    app = PCConfiguratorGUI()
    app.mainloop()
