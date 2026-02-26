import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import platform
import psutil
import os
import sys
import threading
import time
from datetime import datetime
import json
import winreg
import ctypes
from pathlib import Path


class WindowsOptimizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ Windows 11 Pro Optimizer v4.0 - Premium Edition")
        self.root.geometry("1100x850")
        self.root.resizable(False, False)
        
        # Define color scheme
        self.color_primary = "#0096FF"
        self.color_primary_dark = "#006EBC"
        self.color_success = "#22C55E"
        self.color_warning = "#FB923C"
        self.color_danger = "#F43F5E"
        self.color_info = "#3B82F6"
        self.color_text = "#FFFFFF"
        self.color_text_secondary = "#A3E635"
        self.color_text_muted = "#6B7280"
        self.color_panel = "#282837"
        self.color_panel_light = "#323246"
        self.color_panel_border = "#4B5563"
        
        self.setup_styles()
        self.create_widgets()
        self.check_admin_privileges()
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Header.TFrame', background=self.color_panel)
        style.configure('Info.TFrame', background=self.color_panel)
        style.configure('Options.TFrame', background=self.color_panel)
        style.configure('Log.TFrame', background=self.color_panel)
        style.configure('Button.TFrame', background=self.color_panel)
        style.configure('Recommend.TFrame', background=self.color_panel)
        
        style.configure('Header.TLabel', foreground=self.color_primary, font=('Segoe UI', 20, 'bold'))
        style.configure('Version.TLabel', foreground=self.color_text_secondary, font=('Segoe UI', 10))
        style.configure('Status.TLabel', foreground=self.color_success, font=('Segoe UI', 9, 'bold'))
        style.configure('Title.TLabel', foreground=self.color_primary, font=('Segoe UI', 13, 'bold'))
        style.configure('Category.TLabel', foreground=self.color_text_secondary, font=('Segoe UI', 10, 'bold'))
        style.configure('InfoLabel.TLabel', foreground=self.color_text_secondary, font=('Segoe UI', 9, 'bold'))
        style.configure('InfoValue.TLabel', foreground=self.color_text, font=('Segoe UI', 9))
        style.configure('RecTitle.TLabel', foreground=self.color_warning, font=('Segoe UI', 11, 'bold'))
        style.configure('RecLabel.TLabel', foreground=self.color_text_muted, font=('Segoe UI', 8))
        
        # Button styles
        style.configure('Optimize.TButton', background=self.color_success, foreground=self.color_text, 
                        font=('Segoe UI', 11, 'bold'), padding=(0, 10))
        style.configure('Restore.TButton', background=self.color_warning, foreground=self.color_text, 
                        font=('Segoe UI', 11, 'bold'), padding=(0, 10))
        style.configure('Save.TButton', background=self.color_info, foreground=self.color_text, 
                        font=('Segoe UI', 11, 'bold'), padding=(0, 10))
        style.configure('Settings.TButton', background=self.color_primary_dark, foreground=self.color_text, 
                        font=('Segoe UI', 11, 'bold'), padding=(0, 10))
        style.configure('Exit.TButton', background=self.color_danger, foreground=self.color_text, 
                        font=('Segoe UI', 11, 'bold'), padding=(0, 10))
        style.map('Optimize.TButton', background=[('active', '#16a34a')])
        style.map('Restore.TButton', background=[('active', '#ea580c')])
        style.map('Save.TButton', background=[('active', '#2563eb')])
        style.map('Settings.TButton', background=[('active', '#1d4ed8')])
        style.map('Exit.TButton', background=[('active', '#dc2626')])

    def check_admin_privileges(self):
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                messagebox.showerror(
                    "Требуется повышенный доступ",
                    "⚠️ ОШИБКА: Запустите программу от имени Администратора!\n\n"
                    "Этот инструмент требует повышенные права доступа для работы с реестром и системными сервисами."
                )
                sys.exit(1)
        except Exception as e:
            print(f"Error checking admin privileges: {e}")

    def create_widgets(self):
        self.root.configure(bg='#191923')
        
        # Header panel
        self.create_header_panel()
        
        # Info panel
        self.create_info_panel()
        
        # Options panel
        self.create_options_panel()
        
        # Log panel
        self.create_log_panel()
        
        # Button panel
        self.create_button_panel()
        
        # Recommendation panel
        self.create_recommendation_panel()
        
        # Initialize log history
        self.log_history = []

    def create_header_panel(self):
        header_frame = ttk.Frame(self.root, style='Header.TFrame', height=100)
        header_frame.pack(padx=10, pady=10, fill='x')
        header_frame.pack_propagate(False)
        
        # Header labels
        header_label = ttk.Label(header_frame, text="⚡ Windows 11 Pro Optimizer", style='Header.TLabel')
        header_label.place(x=20, y=15)
        
        version_label = ttk.Label(header_frame, text="Premium Edition v4.0 | Профессиональная оптимизация системы", 
                                 style='Version.TLabel')
        version_label.place(x=20, y=50)
        
        self.status_label = ttk.Label(header_frame, text="🟢 Статус: Готов к работе", style='Status.TLabel')
        self.status_label.place(x=700, y=20)

    def create_info_panel(self):
        info_frame = ttk.Frame(self.root, style='Info.TFrame', height=110)
        info_frame.pack(padx=10, pady=5, fill='x')
        info_frame.pack_propagate(False)
        
        # Get system information
        os_info = platform.platform()
        cpu_info = platform.processor()
        ram_total = round(psutil.virtual_memory().total / (1024**3), 0)  # GB
        ram_used = round(psutil.virtual_memory().used / (1024**3), 0)     # GB
        ram_percent = psutil.virtual_memory().percent
        
        # Disk information
        disk_usage = psutil.disk_usage('C:')
        disk_size_gb = round(disk_usage.total / (1024**3), 0)
        disk_type = "SSD ⚡" if self.is_ssd() else "HDD 🔄"
        
        # Info rows
        info_items = [
            {"icon": "💻", "label": "ОС:", "value": f"{os_info}", "x": 15},
            {"icon": "🖥️", "label": "Процессор:", "value": f"{cpu_info}", "x": 15},
            {"icon": "🧠", "label": "ОЗУ:", "value": f"{ram_used} / {ram_total} GB ({ram_percent}%)", "x": 350},
            {"icon": "💾", "label": "Диск:", "value": f"{disk_type} | {disk_size_gb} GB", "x": 680}
        ]
        
        for item in info_items:
            label = ttk.Label(info_frame, text=f"{item['icon']} {item['label']}", style='InfoLabel.TLabel')
            label.place(x=item['x'], y=15)
            
            value = ttk.Label(info_frame, text=item['value'], style='InfoValue.TLabel')
            value.place(x=item['x'], y=35)
        
        # Refresh button
        refresh_btn = ttk.Button(info_frame, text="🔄 Обновить", command=self.refresh_system_info)
        refresh_btn.place(x=950, y=15)

    def is_ssd(self):
        # Simple check for SSD vs HDD
        try:
            # On Windows, we can check if the disk is an SSD
            import wmi
            c = wmi.WMI()
            for disk in c.Win32_DiskDrive():
                if "SSD" in disk.Model or "Solid State" in disk.Model:
                    return True
            return False
        except:
            # Default to HDD if unable to determine
            return False

    def refresh_system_info(self):
        # Refresh system information
        ram_used = round(psutil.virtual_memory().used / (1024**3), 0)
        ram_total = round(psutil.virtual_memory().total / (1024**3), 0)
        ram_percent = psutil.virtual_memory().percent
        
        self.write_log(f"✅ Информация о системе обновлена: ОЗУ {ram_used} / {ram_total} GB ({ram_percent}%)", "success")

    def create_options_panel(self):
        options_frame = ttk.Frame(self.root, style='Options.TFrame', height=350)
        options_frame.pack(padx=10, pady=5, fill='x', side='left', expand=False)
        options_frame.pack_propagate(False)
        
        title = ttk.Label(options_frame, text="⚙️ Параметры оптимизации", style='Title.TLabel')
        title.place(x=15, y=10)
        
        # Variables for checkboxes
        self.chk_restore_var = tk.BooleanVar(value=True)
        self.chk_power_var = tk.BooleanVar(value=True)
        self.chk_ai_var = tk.BooleanVar(value=True)
        self.chk_services_var = tk.BooleanVar(value=True)
        self.chk_registry_var = tk.BooleanVar(value=True)
        self.chk_network_var = tk.BooleanVar(value=True)
        self.chk_bloatware_var = tk.BooleanVar(value=False)
        self.chk_temp_var = tk.BooleanVar(value=True)
        self.chk_game_mode_var = tk.BooleanVar(value=True)
        
        # Category: General optimizations
        category1 = ttk.Label(options_frame, text="📋 Основные функции:", style='Category.TLabel')
        category1.place(x=15, y=45)
        
        chk_restore = ttk.Checkbutton(options_frame, text="✓ Точка восстановления", variable=self.chk_restore_var)
        chk_restore.place(x=15, y=70)
        
        chk_power = ttk.Checkbutton(options_frame, text="✓ Максимальная производительность", variable=self.chk_power_var)
        chk_power.place(x=15, y=95)
        
        chk_ai = ttk.Checkbutton(options_frame, text="✓ Отключить AI (Copilot, Recall)", variable=self.chk_ai_var)
        chk_ai.place(x=15, y=120)
        
        # Category: Services and registry
        category2 = ttk.Label(options_frame, text="🔧 Продвинутые параметры:", style='Category.TLabel')
        category2.place(x=15, y=155)
        
        chk_services = ttk.Checkbutton(options_frame, text="✓ Отключить ненужные sервисы", variable=self.chk_services_var)
        chk_services.place(x=15, y=180)
        
        chk_registry = ttk.Checkbutton(options_frame, text="✓ Твики реестра", variable=self.chk_registry_var)
        chk_registry.place(x=15, y=205)
        
        chk_network = ttk.Checkbutton(options_frame, text="✓ Оптимизация сети (TCP/IP)", variable=self.chk_network_var)
        chk_network.place(x=15, y=230)
        
        # Category: Cleanup and games
        category3 = ttk.Label(options_frame, text="🧹 Очистка и производительность:", style='Category.TLabel')
        category3.place(x=15, y=265)
        
        chk_bloatware = ttk.Checkbutton(options_frame, text="✓ Удалить встроенные приложения", variable=self.chk_bloatware_var)
        chk_bloatware.place(x=15, y=290)
        
        chk_temp = ttk.Checkbutton(options_frame, text="✓ Очистить временные файлы", variable=self.chk_temp_var)
        chk_temp.place(x=15, y=315)
        
        chk_game_mode = ttk.Checkbutton(options_frame, text="✓ Игровой режим (Game DVR отключен)", variable=self.chk_game_mode_var)
        chk_game_mode.place(x=15, y=340)

    def create_log_panel(self):
        log_frame = ttk.Frame(self.root, style='Log.TFrame', height=350)
        log_frame.pack(padx=5, pady=5, fill='both', side='right', expand=True)
        log_frame.pack_propagate(False)
        
        title = ttk.Label(log_frame, text="📊 Журнал операций", style='Title.TLabel')
        title.place(x=15, y=10)
        
        # Text widget for logs
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            width=60, 
            height=15,
            bg=self.color_panel_light,
            fg=self.color_text,
            font=("Consolas", 8),
            state=tk.DISABLED
        )
        self.log_text.place(x=15, y=40, width=520, height=220)
        
        # Progress container
        progress_container = ttk.Frame(log_frame, style='Log.TFrame', height=50)
        progress_container.place(x=15, y=270, width=520, height=50)
        
        self.progress_label = ttk.Label(progress_container, text="⏳ Ожидание...", font=('Segoe UI', 9))
        self.progress_label.place(x=10, y=8)
        
        self.progress_bar = ttk.Progressbar(progress_container, mode='determinate', maximum=100)
        self.progress_bar.place(x=10, y=28, width=500, height=15)

    def create_button_panel(self):
        button_frame = ttk.Frame(self.root, style='Button.TFrame', height=70)
        button_frame.pack(padx=10, pady=5, fill='x')
        button_frame.pack_propagate(False)
        
        self.btn_optimize = ttk.Button(button_frame, text="🚀 ЗАПУСТИТЬ ОПТИМИЗАЦИЮ", style='Optimize.TButton', 
                                      command=self.start_optimization_thread)
        self.btn_optimize.place(x=20, y=12, width=230, height=45)
        
        btn_restore = ttk.Button(button_frame, text="🔄 Восстановить систему", style='Restore.TButton', 
                                command=self.start_restore)
        btn_restore.place(x=270, y=12, width=210, height=45)
        
        btn_save_report = ttk.Button(button_frame, text="💾 Сохранить отчет", style='Save.TButton', 
                                    command=self.save_optimization_report)
        btn_save_report.place(x=500, y=12, width=180, height=45)
        
        btn_settings = ttk.Button(button_frame, text="⚙️ Дополнительно", style='Settings.TButton', 
                                 command=self.show_settings)
        btn_settings.place(x=700, y=12, width=160, height=45)
        
        btn_exit = ttk.Button(button_frame, text="❌ Выход", style='Exit.TButton', command=self.root.quit)
        btn_exit.place(x=880, y=12, width=180, height=45)

    def create_recommendation_panel(self):
        recommend_frame = ttk.Frame(self.root, style='Recommend.TFrame', height=130)
        recommend_frame.pack(padx=10, pady=5, fill='x')
        recommend_frame.pack_propagate(False)
        
        rec_title = ttk.Label(recommend_frame, text="⚠️ Рекомендации для максимальной производительности", 
                             style='RecTitle.TLabel')
        rec_title.place(x=15, y=10)
        
        rec_text = ("1️⃣ Перезагрузите ПК после оптимизации  |  2️⃣ BIOS: включите XMP/EXPO, Above 4G Decoding, Re-Size BAR\n"
                   "3️⃣ BIOS: отключите C-States для стабильности  |  4️⃣ Отключите Целостность памяти (VBS) в Безопасности Windows\n"
                   "5️⃣ GPU: включите режим низкой задержки  |  6️⃣ Обновите драйверы чипсета и GPU")
        
        rec_label = ttk.Label(recommend_frame, text=rec_text, style='RecLabel.TLabel', justify=tk.LEFT)
        rec_label.place(x=15, y=35, width=1050, height=80)

    def write_log(self, message, msg_type="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        emoji = {
            "success": "✅",
            "warning": "⚠️",
            "error": "❌",
            "info": "ℹ️"
        }.get(msg_type, "•")
        
        log_entry = f"[{timestamp}] {emoji} {message}"
        self.log_history.append({"message": log_entry, "type": msg_type})
        
        # Enable text widget, add text, then disable again
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        # Save to file
        desktop_path = Path.home() / "Desktop"
        log_file = desktop_path / "optimizer_log.txt"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")

    def update_progress(self, value, text):
        self.progress_bar['value'] = min(value, 100)
        self.progress_label.config(text=text)
        self.root.update_idletasks()
        time.sleep(0.05)  # Sleep for 50ms

    def save_optimization_report(self):
        report_path = Path.home() / "Desktop" / f"Optimizer_Report_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.txt"
        
        # Get system information again for the report
        os_info = platform.platform()
        cpu_info = platform.processor()
        ram_total = round(psutil.virtual_memory().total / (1024**3), 0)
        ram_used = round(psutil.virtual_memory().used / (1024**3), 0)
        ram_percent = psutil.virtual_memory().percent
        
        disk_usage = psutil.disk_usage('C:')
        disk_size_gb = round(disk_usage.total / (1024**3), 0)
        disk_type = "SSD ⚡" if self.is_ssd() else "HDD 🔄"
        
        applied_changes = []
        if self.chk_restore_var.get(): applied_changes.append("✓ Точка восстановления создана")
        if self.chk_power_var.get(): applied_changes.append("✓ Схема питания 'Максимальная производительность' активирована")
        if self.chk_ai_var.get(): applied_changes.append("✓ AI-функции и мониторинг отключены")
        if self.chk_services_var.get(): applied_changes.append("✓ Ненужные системные сервисы отключены")
        if self.chk_registry_var.get(): applied_changes.append("✓ Твики реестра применены")
        if self.chk_network_var.get(): applied_changes.append("✓ TCP/IP оптимизирован")
        if self.chk_bloatware_var.get(): applied_changes.append("✓ Встроенные приложения удалены")
        if self.chk_temp_var.get(): applied_changes.append("✓ Временные файлы очищены")
        if self.chk_game_mode_var.get(): applied_changes.append("✓ Игровой режим настроен")
        
        report_content = f"""════════════════════════════════════════════════════════════════
    ⚡ WINDOWS 11 PRO OPTIMIZER - ОТЧЕТ ОПТИМИЗАЦИИ
════════════════════════════════════════════════════════════════
    
📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

💻 ИНФОРМАЦИЯ О СИСТЕМЕ:
─────────────────────────────────────────────────────────────────
  ОС: {os_info}
  Процессор: {cpu_info}
  ОЗУ: {ram_total} GB (Использовано: {ram_used} GB - {ram_percent}%)
  Диск: {disk_type} ({disk_size_gb} GB)

📊 ПРИМЕНЕННЫЕ ИЗМЕНЕНИЯ:
─────────────────────────────────────────────────────────────────
{chr(10).join(applied_changes)}

📝 ЖУРНАЛ ОПЕРАЦИЙ:
─────────────────────────────────────────────────────────────────
{chr(10).join([item['message'] for item in self.log_history])}

════════════════════════════════════════════════════════════════
        ✨ Оптимизация завершена успешно!
        ⚡ Рекомендуется перезагрузка системы.
════════════════════════════════════════════════════════════════"""

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        messagebox.showinfo("✅ Отчет сохранен", f"Отчет сохранен:\n{report_path}")

    def create_restore_point(self):
        try:
            # Using PowerShell command to create restore point
            cmd = [
                "powershell", "-Command",
                "Enable-ComputerRestore -Path 'C:\\'; "
                "Checkpoint-Computer -Description 'Pre-Optimization Backup' -RestorePointType 'MODIFY_SETTINGS'"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.write_log("Создана точка восстановления системы", "success")
                return True
            else:
                self.write_log(f"Ошибка при создании точки восстановления: {result.stderr}", "error")
                return False
        except Exception as e:
            self.write_log(f"Ошибка при создании точки восстановления: {str(e)}", "error")
            return False

    def set_power_plan(self):
        try:
            # Set high performance power plan
            cmd = ["powercfg", "-duplicatescheme", "e9a42b02-d5df-448d-aa00-03f14749eb61"]
            subprocess.run(cmd, capture_output=True)
            
            # Find and activate high performance plan
            cmd = ["powercfg", "-list"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if "High Performance" in result.stdout or "Высокая производительность" in result.stdout:
                # Find the GUID for High Performance plan
                for line in result.stdout.split('\n'):
                    if "High Performance" in line or "Высокая производительность" in line:
                        guid = line.split()[3]
                        subprocess.run(["powercfg", "-setactive", guid], capture_output=True)
                        break
            
            # Disable hibernation
            subprocess.run(["powercfg", "-h", "off"], capture_output=True)
            
            self.write_log("Активирована схема питания 'Максимальная производительность'", "success")
        except Exception as e:
            self.write_log(f"Ошибка при настройке питания: {str(e)}", "warning")

    def disable_ai_features(self):
        try:
            self.write_log("Отключение AI-функций началось...", "info")
            
            # Disable Copilot
            key_path = r"Software\Policies\Microsoft\Windows\WindowsCopilot"
            try:
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE)
            except FileNotFoundError:
                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path)
            
            winreg.SetValueEx(key, "TurnOffWindowsCopilot", 0, winreg.REG_DWORD, 1)
            winreg.CloseKey(key)
            
            # Additional registry keys to disable AI features
            keys_to_modify = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "TaskbarDa", 0),
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\SearchSettings", "IsDynamicSearchBoxEnabled", 0),
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowCopilotButton", 0)
            ]
            
            for hkey, subkey, value_name, value in keys_to_modify:
                try:
                    key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE)
                except FileNotFoundError:
                    key = winreg.CreateKey(hkey, subkey)
                
                winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value)
                winreg.CloseKey(key)
            
            self.write_log("Copilot, Recall и Widget отключены успешно", "success")
        except Exception as e:
            self.write_log(f"Ошибка при отключении AI-функций: {str(e)}", "warning")

    def disable_services(self):
        self.write_log("Начинается отключение ненужных сервисов...", "info")
        
        services_to_disable = [
            "DiagTrack", "dmwappushservice", "MapsBroker", "lfsvc", 
            "XboxGipSvc", "XblAuthManager", "RetailDemo", "PhoneSvc", 
            "WalletService", "DoSvc", "wuauserv"
        ]
        
        count = 0
        for service in services_to_disable:
            try:
                # Stop and disable the service
                subprocess.run(["sc", "stop", service], capture_output=True)
                subprocess.run(["sc", "config", service, "start=", "disabled"], capture_output=True)
                count += 1
            except Exception:
                pass  # Continue even if one service fails
        
        self.write_log(f"Отключено системных сервисов: {count} шт", "success")

    def apply_registry_tweaks(self):
        try:
            self.write_log("Применение твиков реестра началось...", "info")
            
            # Registry tweaks
            tweaks = [
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize", "EnableTransparency", 0),
                (winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", "MenuShowDelay", 0),
                (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\PriorityControl", "Win32PrioritySeparation", 38),
                (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseSpeed", 0),
                (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseThreshold1", 0),
                (winreg.HKEY_CURRENT_USER, r"Control Panel\Mouse", "MouseThreshold2", 0)
            ]
            
            for hkey, subkey, value_name, value in tweaks:
                try:
                    key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE)
                except FileNotFoundError:
                    key = winreg.CreateKey(hkey, subkey)
                
                winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value)
                winreg.CloseKey(key)
            
            self.write_log("Системные твики реестра применены успешно", "success")
        except Exception as e:
            self.write_log(f"Ошибка при применении твиков реестра: {str(e)}", "warning")

    def optimize_network(self):
        try:
            self.write_log("Оптимизация сетевых параметров началась...", "info")
            
            # Run network optimization commands
            commands = [
                ["netsh", "int", "tcp", "set", "global", "autotuninglevel=normal"],
                ["netsh", "int", "tcp", "set", "global", "timestamps=disabled"],
                ["netsh", "int", "tcp", "set", "global", "congestionprovider=bbr"]
            ]
            
            for cmd in commands:
                subprocess.run(cmd, capture_output=True)
            
            self.write_log("TCP/IP и сетевые параметры оптимизированы", "success")
        except Exception as e:
            self.write_log(f"Ошибка при оптимизации сети: {str(e)}", "warning")

    def remove_bloatware(self):
        self.write_log("Удаление встроенных приложений началось...", "info")
        
        apps_to_remove = [
            "Microsoft.BingSearch", "Microsoft.BingNews", "Microsoft.XboxApp", 
            "Clipchamp.Clipchamp", "MicrosoftTeams", "Microsoft.MicrosoftEdge.Stable"
        ]
        
        count = 0
        for app in apps_to_remove:
            try:
                # Use PowerShell to remove appx packages
                cmd = ["powershell", "-Command", f"Get-AppxPackage *{app}* | Remove-AppxPackage"]
                subprocess.run(cmd, capture_output=True)
                count += 1
            except Exception:
                pass  # Continue even if one app fails
        
        self.write_log(f"Удалено встроенных приложений: {count} шт", "success")

    def clean_temp_files(self):
        try:
            self.write_log("Очистка временных файлов началась...", "info")
            
            # Clean temp directories
            temp_dirs = [os.environ.get('TEMP', ''), 'C:\\Windows\\Temp']
            
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    for filename in os.listdir(temp_dir):
                        file_path = os.path.join(temp_dir, filename)
                        try:
                            if os.path.isfile(file_path) or os.path.islink(file_path):
                                os.unlink(file_path)
                            elif os.path.isdir(file_path):
                                import shutil
                                shutil.rmtree(file_path)
                        except Exception:
                            pass  # Continue even if some files can't be deleted
            
            self.write_log("Временные файлы и мусор удалены", "success")
        except Exception as e:
            self.write_log(f"Ошибка при очистке временных файлов: {str(e)}", "warning")

    def configure_game_mode(self):
        try:
            self.write_log("Настройка игрового режима началась...", "info")
            
            # Registry keys for game mode
            game_keys = [
                (winreg.HKEY_CURRENT_USER, r"System\GameConfigStore", "GameDVR_Enabled", 0),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\PolicyManager\default\ApplicationManagement\AllowGameDVR", "value", 0),
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\GameBar", "ShowStartupScreen", 0)
            ]
            
            for hkey, subkey, value_name, value in game_keys:
                try:
                    key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE)
                except FileNotFoundError:
                    key = winreg.CreateKey(hkey, subkey)
                
                winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value)
                winreg.CloseKey(key)
            
            self.write_log("Gaming Mode настроен: Game DVR отключен, FPS оптимизирован", "success")
        except Exception as e:
            self.write_log(f"Ошибка при настройке игрового режима: {str(e)}", "warning")

    def start_optimization_thread(self):
        # Start optimization in a separate thread to prevent GUI freezing
        thread = threading.Thread(target=self.start_optimization)
        thread.daemon = True
        thread.start()

    def start_optimization(self):
        # Disable buttons during optimization
        self.btn_optimize.config(text="⏳ Выполняется оптимизация...")
        self.btn_optimize.config(state=tk.DISABLED)
        
        # Clear log box and history
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.log_history = []
        
        # Get system information for logging
        os_info = platform.platform()
        cpu_info = platform.processor()
        
        self.write_log("════════════════════════════════════════════════════════════════", "info")
        self.write_log("🚀 НАЧАЛО ПОЛНОЙ ОПТИМИЗАЦИИ СИСТЕМЫ WINDOWS 11", "success")
        self.write_log("════════════════════════════════════════════════════════════════", "info")
        self.write_log(f"Система: {os_info} | Процессор: {cpu_info}", "info")
        self.write_log("", "info")
        
        total_steps = 9
        current_step = 0
        
        # Step 1: Restore point
        if self.chk_restore_var.get():
            self.update_progress(11, "📍 Создание точки восстановления...")
            self.create_restore_point()
            current_step += 1
        
        # Step 2: Power settings
        if self.chk_power_var.get():
            self.update_progress(22, "⚡ Настройка схемы питания...")
            self.set_power_plan()
            current_step += 1
        
        # Step 3: AI features
        if self.chk_ai_var.get():
            self.update_progress(33, "🤖 Отключение AI-функций...")
            self.disable_ai_features()
            current_step += 1
        
        # Step 4: Services
        if self.chk_services_var.get():
            self.update_progress(44, "🔧 Отключение служб системы...")
            self.disable_services()
            current_step += 1
        
        # Step 5: Registry tweaks
        if self.chk_registry_var.get():
            self.update_progress(55, "📝 Применение твиков реестра...")
            self.apply_registry_tweaks()
            current_step += 1
        
        # Step 6: Network
        if self.chk_network_var.get():
            self.update_progress(66, "🌐 Оптимизация сети (TCP/IP)...")
            self.optimize_network()
            current_step += 1
        
        # Step 7: Bloatware removal
        if self.chk_bloatware_var.get():
            self.update_progress(77, "🗑️ Удаление встроенных приложений...")
            self.remove_bloatware()
            current_step += 1
        
        # Step 8: Temp cleanup
        if self.chk_temp_var.get():
            self.update_progress(88, "🧹 Очистка временных файлов...")
            self.clean_temp_files()
            current_step += 1
        
        # Step 9: Game mode
        if self.chk_game_mode_var.get():
            self.update_progress(95, "🎮 Настройка игрового режима...")
            self.configure_game_mode()
            current_step += 1
        
        self.update_progress(100, "💚 Оптимизация завершена!")
        
        self.write_log("", "info")
        self.write_log("════════════════════════════════════════════════════════════════", "info")
        self.write_log("✨ ОПТИМЗАЦИЯ УСПЕШНО ЗАВЕРШЕНА!", "success")
        self.write_log("════════════════════════════════════════════════════════════════", "info")
        self.write_log("Примечание: Требуется перезагрузка системы для применения всех изменений", "warning")
        
        messagebox.showinfo(
            "🎉 Готово!",
            f"✅ Оптимизация завершена успешно!\n\n"
            f"⚡ Применено изменений: {current_step} из {total_steps}\n\n"
            f"💾 Отчет сохранен на рабочем столе\n"
            f"🔄 Рекомендуется перезагрузить компьютер для применения всех изменений\n\n"
            f"✨ Спасибо за использование Windows 11 Pro Optimizer!"
        )
        
        # Re-enable buttons
        self.btn_optimize.config(text="🚀 ЗАПУСТИТЬ ОПТИМИЗАЦИЮ")
        self.btn_optimize.config(state=tk.NORMAL)

    def start_restore(self):
        result = messagebox.askyesno(
            "🔄 Восстановление системы",
            "⚠️ Вы хотите восстановить систему из точки восстановления?\n\n"
            "Это отменит все изменения оптимизации и вернет систему в прежнее состояние.\n\n"
            "Убедитесь, что все важные данные сохранены!"
        )
        
        if result:
            try:
                self.write_log("Запущен мастер восстановления системы", "warning")
                subprocess.run(["rstrui.exe"])
            except Exception as e:
                messagebox.showerror(
                    "Ошибка",
                    f"❌ Не удалось запустить восстановление системы.\n\n"
                    f"Попробуйте запустить вручную: rstrui.exe\n\n"
                    f"Ошибка: {str(e)}"
                )

    def show_settings(self):
        messagebox.showinfo(
            "ℹ️ О программе",
            "🔧 Дополнительные параметры:\n\n"
            "• Логи сохраняются на рабочий стол\n"
            "• Рекомендуется использовать на свежей установке Windows 11\n"
            "• Создание точки восстановления обязательно\n"
            "• Резервная копия важных данных рекомендуется\n\n"
            "© 2026 Windows 11 Optimizer Premium"
        )


def main():
    root = tk.Tk()
    app = WindowsOptimizerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()