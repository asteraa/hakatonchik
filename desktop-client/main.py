import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, ttk
import requests
import json
import threading
import time
import os
import sys
from datetime import datetime, timedelta
import pystray
from PIL import Image, ImageDraw
import webbrowser
from plyer import notification
import websocket
import queue

# Настройка темы
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class KeyKeeperApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("KeyKeeper - Система управления секретами")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Настройка иконки
        self.setup_icon()
        
        # Переменные
        self.api_base_url = "http://localhost:8000"
        self.auth_token = None
        self.current_user = None
        self.secrets_cache = {}
        self.notifications_queue = queue.Queue()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Запуск фоновых задач
        self.start_background_tasks()
        
        # Обработка закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Создание системного трея
        self.create_system_tray()
    
    def setup_icon(self):
        """Создание иконки приложения"""
        try:
            # Создаем простую иконку
            image = Image.new('RGB', (64, 64), color='#1f538d')
            draw = ImageDraw.Draw(image)
            draw.rectangle([16, 16, 48, 48], fill='#ffffff', outline='#1f538d', width=2)
            draw.text((20, 20), "K", fill='#1f538d', font_size=20)
            
            # Сохраняем временную иконку
            icon_path = os.path.join(os.path.dirname(__file__), "temp_icon.ico")
            image.save(icon_path, "ICO")
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Не удалось установить иконку: {e}")
    
    def create_widgets(self):
        """Создание основного интерфейса"""
        # Главный контейнер
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Заголовок
        self.title_label = ctk.CTkLabel(
            self.main_frame, 
            text="🔐 KeyKeeper", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.title_label.pack(pady=(20, 10))
        
        self.subtitle_label = ctk.CTkLabel(
            self.main_frame, 
            text="Система управления корпоративными секретами", 
            font=ctk.CTkFont(size=14)
        )
        self.subtitle_label.pack(pady=(0, 20))
        
        # Создание вкладок
        self.create_tabs()
        
        # Статус бар
        self.create_status_bar()
    
    def create_tabs(self):
        """Создание вкладок интерфейса"""
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Вкладка входа
        self.login_tab = self.tabview.add("Вход")
        self.create_login_tab()
        
        # Вкладка секретов
        self.secrets_tab = self.tabview.add("Секреты")
        self.create_secrets_tab()
        
        # Вкладка заявок
        self.requests_tab = self.tabview.add("Заявки")
        self.create_requests_tab()
        
        # Вкладка уведомлений
        self.notifications_tab = self.tabview.add("Уведомления")
        self.create_notifications_tab()
        
        # Вкладка настроек
        self.settings_tab = self.tabview.add("Настройки")
        self.create_settings_tab()
    
    def create_login_tab(self):
        """Создание вкладки входа"""
        login_frame = ctk.CTkFrame(self.login_tab)
        login_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Заголовок входа
        login_title = ctk.CTkLabel(
            login_frame, 
            text="Вход в систему", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        login_title.pack(pady=(30, 20))
        
        # Поля ввода
        self.username_entry = ctk.CTkEntry(
            login_frame, 
            placeholder_text="Имя пользователя",
            width=300,
            height=40
        )
        self.username_entry.pack(pady=10)
        
        self.password_entry = ctk.CTkEntry(
            login_frame, 
            placeholder_text="Пароль",
            show="*",
            width=300,
            height=40
        )
        self.password_entry.pack(pady=10)
        
        # Кнопка входа
        self.login_button = ctk.CTkButton(
            login_frame,
            text="Войти",
            command=self.login,
            width=300,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.login_button.pack(pady=20)
        
        # Информация о тестовых пользователях
        test_info = ctk.CTkLabel(
            login_frame,
            text="Тестовые пользователи:\n• user1 / password123\n• manager1 / password123\n• admin / password123",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        test_info.pack(pady=20)
    
    def create_secrets_tab(self):
        """Создание вкладки секретов"""
        secrets_frame = ctk.CTkFrame(self.secrets_tab)
        secrets_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Заголовок и кнопки
        header_frame = ctk.CTkFrame(secrets_frame)
        header_frame.pack(fill="x", pady=(0, 20))
        
        secrets_title = ctk.CTkLabel(
            header_frame, 
            text="🔑 Доступные секреты", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        secrets_title.pack(side="left", padx=20, pady=15)
        
        refresh_button = ctk.CTkButton(
            header_frame,
            text="🔄 Обновить",
            command=self.refresh_secrets,
            width=100
        )
        refresh_button.pack(side="right", padx=20, pady=15)
        
        # Поиск
        search_frame = ctk.CTkFrame(secrets_frame)
        search_frame.pack(fill="x", pady=(0, 20))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Поиск секретов...",
            width=400
        )
        self.search_entry.pack(side="left", padx=20, pady=15)
        self.search_entry.bind("<KeyRelease>", self.filter_secrets)
        
        search_button = ctk.CTkButton(
            search_frame,
            text="🔍 Поиск",
            command=self.search_secrets,
            width=100
        )
        search_button.pack(side="right", padx=20, pady=15)
        
        # Список секретов
        self.secrets_listbox = tk.Listbox(
            secrets_frame,
            font=("Arial", 12),
            bg="#2b2b2b",
            fg="white",
            selectbackground="#1f538d",
            height=15
        )
        self.secrets_listbox.pack(fill="both", expand=True, pady=(0, 20))
        self.secrets_listbox.bind("<Double-Button-1>", self.view_secret)
        
        # Кнопки действий
        actions_frame = ctk.CTkFrame(secrets_frame)
        actions_frame.pack(fill="x")
        
        view_button = ctk.CTkButton(
            actions_frame,
            text="👁 Просмотр",
            command=self.view_secret,
            width=120
        )
        view_button.pack(side="left", padx=10, pady=15)
        
        copy_button = ctk.CTkButton(
            actions_frame,
            text="📋 Копировать",
            command=self.copy_secret,
            width=120
        )
        copy_button.pack(side="left", padx=10, pady=15)
        
        request_button = ctk.CTkButton(
            actions_frame,
            text="📝 Запросить доступ",
            command=self.create_access_request,
            width=150
        )
        request_button.pack(side="right", padx=10, pady=15)
    
    def create_requests_tab(self):
        """Создание вкладки заявок"""
        requests_frame = ctk.CTkFrame(self.requests_tab)
        requests_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Заголовок
        requests_title = ctk.CTkLabel(
            requests_frame, 
            text="📝 Мои заявки на доступ", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        requests_title.pack(pady=(0, 20))
        
        # Список заявок
        self.requests_tree = ttk.Treeview(
            requests_frame,
            columns=("resource", "status", "created", "duration"),
            show="headings",
            height=15
        )
        
        self.requests_tree.heading("resource", text="Ресурс")
        self.requests_tree.heading("status", text="Статус")
        self.requests_tree.heading("created", text="Создано")
        self.requests_tree.heading("duration", text="Срок (дни)")
        
        self.requests_tree.column("resource", width=200)
        self.requests_tree.column("status", width=100)
        self.requests_tree.column("created", width=150)
        self.requests_tree.column("duration", width=100)
        
        self.requests_tree.pack(fill="both", expand=True, pady=(0, 20))
        
        # Кнопки
        buttons_frame = ctk.CTkFrame(requests_frame)
        buttons_frame.pack(fill="x")
        
        refresh_requests_button = ctk.CTkButton(
            buttons_frame,
            text="🔄 Обновить",
            command=self.refresh_requests,
            width=120
        )
        refresh_requests_button.pack(side="left", padx=10, pady=15)
        
        new_request_button = ctk.CTkButton(
            buttons_frame,
            text="➕ Новая заявка",
            command=self.create_access_request,
            width=150
        )
        new_request_button.pack(side="right", padx=10, pady=15)
    
    def create_notifications_tab(self):
        """Создание вкладки уведомлений"""
        notifications_frame = ctk.CTkFrame(self.notifications_tab)
        notifications_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Заголовок
        notifications_title = ctk.CTkLabel(
            notifications_frame, 
            text="🔔 Уведомления", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        notifications_title.pack(pady=(0, 20))
        
        # Список уведомлений
        self.notifications_listbox = tk.Listbox(
            notifications_frame,
            font=("Arial", 11),
            bg="#2b2b2b",
            fg="white",
            selectbackground="#1f538d",
            height=15
        )
        self.notifications_listbox.pack(fill="both", expand=True, pady=(0, 20))
        
        # Кнопки
        buttons_frame = ctk.CTkFrame(notifications_frame)
        buttons_frame.pack(fill="x")
        
        refresh_notifications_button = ctk.CTkButton(
            buttons_frame,
            text="🔄 Обновить",
            command=self.refresh_notifications,
            width=120
        )
        refresh_notifications_button.pack(side="left", padx=10, pady=15)
        
        mark_read_button = ctk.CTkButton(
            buttons_frame,
            text="✅ Отметить прочитанным",
            command=self.mark_notification_read,
            width=180
        )
        mark_read_button.pack(side="right", padx=10, pady=15)
    
    def create_settings_tab(self):
        """Создание вкладки настроек"""
        settings_frame = ctk.CTkFrame(self.settings_tab)
        settings_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Заголовок
        settings_title = ctk.CTkLabel(
            settings_frame, 
            text="⚙️ Настройки", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        settings_title.pack(pady=(0, 30))
        
        # Настройки API
        api_frame = ctk.CTkFrame(settings_frame)
        api_frame.pack(fill="x", pady=(0, 20))
        
        api_label = ctk.CTkLabel(
            api_frame,
            text="Настройки API",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        api_label.pack(pady=(15, 10))
        
        self.api_url_entry = ctk.CTkEntry(
            api_frame,
            placeholder_text="URL API сервера",
            width=400
        )
        self.api_url_entry.insert(0, self.api_base_url)
        self.api_url_entry.pack(pady=10)
        
        # Информация о пользователе
        user_frame = ctk.CTkFrame(settings_frame)
        user_frame.pack(fill="x", pady=(0, 20))
        
        user_label = ctk.CTkLabel(
            user_frame,
            text="Информация о пользователе",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        user_label.pack(pady=(15, 10))
        
        self.user_info_label = ctk.CTkLabel(
            user_frame,
            text="Не авторизован",
            font=ctk.CTkFont(size=12)
        )
        self.user_info_label.pack(pady=10)
        
        # Кнопки
        buttons_frame = ctk.CTkFrame(settings_frame)
        buttons_frame.pack(fill="x")
        
        save_settings_button = ctk.CTkButton(
            buttons_frame,
            text="💾 Сохранить настройки",
            command=self.save_settings,
            width=150
        )
        save_settings_button.pack(side="left", padx=10, pady=15)
        
        logout_button = ctk.CTkButton(
            buttons_frame,
            text="🚪 Выйти",
            command=self.logout,
            width=120
        )
        logout_button.pack(side="right", padx=10, pady=15)
    
    def create_status_bar(self):
        """Создание статус бара"""
        self.status_frame = ctk.CTkFrame(self.root)
        self.status_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Готов к работе",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="left", padx=20, pady=10)
        
        self.connection_label = ctk.CTkLabel(
            self.status_frame,
            text="❌ Не подключен",
            font=ctk.CTkFont(size=12)
        )
        self.connection_label.pack(side="right", padx=20, pady=10)
    
    def create_system_tray(self):
        """Создание иконки в системном трее"""
        try:
            # Создаем изображение для трея
            image = Image.new('RGB', (64, 64), color='#1f538d')
            draw = ImageDraw.Draw(image)
            draw.rectangle([16, 16, 48, 48], fill='#ffffff', outline='#1f538d', width=2)
            draw.text((20, 20), "K", fill='#1f538d', font_size=20)
            
            # Создаем меню трея
            menu = pystray.Menu(
                pystray.MenuItem("Показать KeyKeeper", self.show_window),
                pystray.MenuItem("Веб-портал", self.open_web_portal),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Выход", self.quit_app)
            )
            
            # Создаем иконку трея
            self.tray_icon = pystray.Icon("KeyKeeper", image, "KeyKeeper", menu)
            
            # Запускаем трей в отдельном потоке
            tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
            tray_thread.start()
            
        except Exception as e:
            print(f"Не удалось создать системный трей: {e}")
    
    def start_background_tasks(self):
        """Запуск фоновых задач"""
        # Проверка соединения
        self.check_connection()
        
        # Обновление уведомлений
        self.update_notifications()
    
    def check_connection(self):
        """Проверка соединения с API"""
        def check():
            try:
                response = requests.get(f"{self.api_base_url}/health", timeout=5)
                if response.status_code == 200:
                    self.connection_label.configure(text="✅ Подключен")
                else:
                    self.connection_label.configure(text="⚠️ Ошибка API")
            except:
                self.connection_label.configure(text="❌ Не подключен")
            
            # Повторная проверка через 30 секунд
            self.root.after(30000, check)
        
        check()
    
    def update_notifications(self):
        """Обновление уведомлений"""
        def update():
            if self.auth_token:
                try:
                    headers = {"Authorization": f"Bearer {self.auth_token}"}
                    response = requests.get(
                        f"{self.api_base_url}/notifications?unread_only=true",
                        headers=headers,
                        timeout=5
                    )
                    
                    if response.status_code == 200:
                        notifications = response.json()
                        for notification in notifications:
                            self.show_notification(notification)
                            
                except Exception as e:
                    print(f"Ошибка получения уведомлений: {e}")
            
            # Повторная проверка через 60 секунд
            self.root.after(60000, update)
        
        update()
    
    def show_notification(self, notification_data):
        """Показ уведомления"""
        try:
            notification.notify(
                title=notification_data.get("title", "KeyKeeper"),
                message=notification_data.get("message", ""),
                timeout=10
            )
        except Exception as e:
            print(f"Ошибка показа уведомления: {e}")
    
    def login(self):
        """Вход в систему"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Ошибка", "Введите имя пользователя и пароль")
            return
        
        def login_thread():
            try:
                self.status_label.configure(text="Вход в систему...")
                
                response = requests.post(
                    f"{self.api_base_url}/auth/login",
                    json={"username": username, "password": password},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.auth_token = data["access_token"]
                    
                    # Получение информации о пользователе
                    headers = {"Authorization": f"Bearer {self.auth_token}"}
                    user_response = requests.get(
                        f"{self.api_base_url}/auth/me",
                        headers=headers,
                        timeout=10
                    )
                    
                    if user_response.status_code == 200:
                        self.current_user = user_response.json()
                        
                        # Обновление интерфейса
                        self.root.after(0, self.on_login_success)
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось получить информацию о пользователе"))
                else:
                    error_msg = "Неверное имя пользователя или пароль"
                    if response.status_code == 401:
                        try:
                            error_data = response.json()
                            error_msg = error_data.get("detail", error_msg)
                        except:
                            pass
                    self.root.after(0, lambda: messagebox.showerror("Ошибка входа", error_msg))
                    
            except requests.exceptions.RequestException as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к серверу: {e}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Произошла ошибка: {e}"))
            finally:
                self.root.after(0, lambda: self.status_label.configure(text="Готов к работе"))
        
        threading.Thread(target=login_thread, daemon=True).start()
    
    def on_login_success(self):
        """Обработка успешного входа"""
        # Переключение на вкладку секретов
        self.tabview.set("Секреты")
        
        # Обновление информации о пользователе
        if self.current_user:
            user_info = f"Пользователь: {self.current_user['full_name']} ({self.current_user['role']})"
            self.user_info_label.configure(text=user_info)
        
        # Обновление секретов
        self.refresh_secrets()
        
        # Обновление заявок
        self.refresh_requests()
        
        # Обновление уведомлений
        self.refresh_notifications()
        
        messagebox.showinfo("Успех", "Вы успешно вошли в систему!")
    
    def logout(self):
        """Выход из системы"""
        self.auth_token = None
        self.current_user = None
        
        # Очистка интерфейса
        self.secrets_listbox.delete(0, tk.END)
        self.requests_tree.delete(*self.requests_tree.get_children())
        self.notifications_listbox.delete(0, tk.END)
        self.user_info_label.configure(text="Не авторизован")
        
        # Переключение на вкладку входа
        self.tabview.set("Вход")
        
        # Очистка полей входа
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        
        messagebox.showinfo("Выход", "Вы вышли из системы")
    
    def refresh_secrets(self):
        """Обновление списка секретов"""
        if not self.auth_token:
            messagebox.showwarning("Предупреждение", "Необходимо войти в систему")
            return
        
        def refresh_thread():
            try:
                self.status_label.configure(text="Обновление секретов...")
                
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(
                    f"{self.api_base_url}/secrets",
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    secrets = data.get("secrets", [])
                    
                    # Обновление списка секретов
                    self.root.after(0, lambda: self.update_secrets_list(secrets))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось получить список секретов"))
                    
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка получения секретов: {e}"))
            finally:
                self.root.after(0, lambda: self.status_label.configure(text="Готов к работе"))
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def update_secrets_list(self, secrets):
        """Обновление списка секретов в интерфейсе"""
        self.secrets_listbox.delete(0, tk.END)
        
        if not secrets:
            self.secrets_listbox.insert(tk.END, "Секреты не найдены")
            return
        
        for secret in secrets:
            self.secrets_listbox.insert(tk.END, f"🔑 {secret}")
    
    def search_secrets(self):
        """Поиск секретов"""
        search_term = self.search_entry.get().lower()
        if not search_term:
            self.refresh_secrets()
            return
        
        # Фильтрация уже загруженных секретов
        items = self.secrets_listbox.get(0, tk.END)
        filtered_items = [item for item in items if search_term in item.lower()]
        
        self.secrets_listbox.delete(0, tk.END)
        for item in filtered_items:
            self.secrets_listbox.insert(tk.END, item)
    
    def filter_secrets(self, event):
        """Фильтрация секретов при вводе"""
        self.search_secrets()
    
    def view_secret(self, event=None):
        """Просмотр секрета"""
        selection = self.secrets_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите секрет для просмотра")
            return
        
        secret_name = self.secrets_listbox.get(selection[0]).replace("🔑 ", "")
        
        if not self.auth_token:
            messagebox.showwarning("Предупреждение", "Необходимо войти в систему")
            return
        
        def view_thread():
            try:
                self.status_label.configure(text="Получение секрета...")
                
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(
                    f"{self.api_base_url}/secrets/{secret_name}",
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    secret_data = data.get("secret", {})
                    
                    # Показ секрета в новом окне
                    self.root.after(0, lambda: self.show_secret_window(secret_name, secret_data))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось получить секрет"))
                    
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка получения секрета: {e}"))
            finally:
                self.root.after(0, lambda: self.status_label.configure(text="Готов к работе"))
        
        threading.Thread(target=view_thread, daemon=True).start()
    
    def show_secret_window(self, secret_name, secret_data):
        """Показ окна с секретом"""
        secret_window = ctk.CTkToplevel(self.root)
        secret_window.title(f"Секрет: {secret_name}")
        secret_window.geometry("500x400")
        secret_window.transient(self.root)
        secret_window.grab_set()
        
        # Заголовок
        title_label = ctk.CTkLabel(
            secret_window,
            text=f"🔑 {secret_name}",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Предупреждение
        warning_label = ctk.CTkLabel(
            secret_window,
            text="⚠️ Секрет будет скрыт через 30 секунд",
            font=ctk.CTkFont(size=12),
            text_color="orange"
        )
        warning_label.pack(pady=10)
        
        # Отображение секрета
        secret_text = ctk.CTkTextbox(secret_window, height=200)
        secret_text.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Форматирование секрета
        secret_content = ""
        for key, value in secret_data.items():
            secret_content += f"{key}: {value}\n"
        
        secret_text.insert("1.0", secret_content)
        secret_text.configure(state="disabled")
        
        # Кнопки
        buttons_frame = ctk.CTkFrame(secret_window)
        buttons_frame.pack(fill="x", padx=20, pady=20)
        
        copy_button = ctk.CTkButton(
            buttons_frame,
            text="📋 Копировать",
            command=lambda: self.copy_to_clipboard(secret_content),
            width=120
        )
        copy_button.pack(side="left", padx=10)
        
        close_button = ctk.CTkButton(
            buttons_frame,
            text="❌ Закрыть",
            command=secret_window.destroy,
            width=120
        )
        close_button.pack(side="right", padx=10)
        
        # Автоматическое скрытие через 30 секунд
        def hide_secret():
            secret_text.configure(state="normal")
            secret_text.delete("1.0", tk.END)
            secret_text.insert("1.0", "*** СЕКРЕТ СКРЫТ ***")
            secret_text.configure(state="disabled")
            warning_label.configure(text="🔒 Секрет скрыт")
        
        secret_window.after(30000, hide_secret)
    
    def copy_secret(self):
        """Копирование секрета"""
        selection = self.secrets_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите секрет для копирования")
            return
        
        secret_name = self.secrets_listbox.get(selection[0]).replace("🔑 ", "")
        
        if not self.auth_token:
            messagebox.showwarning("Предупреждение", "Необходимо войти в систему")
            return
        
        def copy_thread():
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(
                    f"{self.api_base_url}/secrets/{secret_name}",
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    secret_data = data.get("secret", {})
                    
                    # Форматирование для копирования
                    secret_content = ""
                    for key, value in secret_data.items():
                        secret_content += f"{key}: {value}\n"
                    
                    self.root.after(0, lambda: self.copy_to_clipboard(secret_content))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось получить секрет"))
                    
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка получения секрета: {e}"))
        
        threading.Thread(target=copy_thread, daemon=True).start()
    
    def copy_to_clipboard(self, text):
        """Копирование текста в буфер обмена"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Успех", "Секрет скопирован в буфер обмена")
    
    def create_access_request(self):
        """Создание заявки на доступ"""
        if not self.auth_token:
            messagebox.showwarning("Предупреждение", "Необходимо войти в систему")
            return
        
        # Создание окна заявки
        request_window = ctk.CTkToplevel(self.root)
        request_window.title("Новая заявка на доступ")
        request_window.geometry("500x600")
        request_window.transient(self.root)
        request_window.grab_set()
        
        # Заголовок
        title_label = ctk.CTkLabel(
            request_window,
            text="📝 Новая заявка на доступ",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Форма заявки
        form_frame = ctk.CTkFrame(request_window)
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Название ресурса
        resource_label = ctk.CTkLabel(form_frame, text="Название ресурса:")
        resource_label.pack(anchor="w", pady=(20, 5))
        
        resource_entry = ctk.CTkEntry(form_frame, placeholder_text="Например: Production DB")
        resource_entry.pack(fill="x", pady=(0, 20))
        
        # Тип ресурса
        type_label = ctk.CTkLabel(form_frame, text="Тип ресурса:")
        type_label.pack(anchor="w", pady=(0, 5))
        
        type_entry = ctk.CTkEntry(form_frame, placeholder_text="Например: Database")
        type_entry.pack(fill="x", pady=(0, 20))
        
        # Обоснование
        justification_label = ctk.CTkLabel(form_frame, text="Обоснование:")
        justification_label.pack(anchor="w", pady=(0, 5))
        
        justification_text = ctk.CTkTextbox(form_frame, height=100)
        justification_text.pack(fill="x", pady=(0, 20))
        
        # Срок доступа
        duration_label = ctk.CTkLabel(form_frame, text="Срок доступа (дни):")
        duration_label.pack(anchor="w", pady=(0, 5))
        
        duration_entry = ctk.CTkEntry(form_frame, placeholder_text="30")
        duration_entry.pack(fill="x", pady=(0, 20))
        
        # Приоритет
        priority_label = ctk.CTkLabel(form_frame, text="Приоритет:")
        priority_label.pack(anchor="w", pady=(0, 5))
        
        priority_var = ctk.StringVar(value="medium")
        priority_menu = ctk.CTkOptionMenu(
            form_frame,
            values=["low", "medium", "high", "critical"],
            variable=priority_var
        )
        priority_menu.pack(fill="x", pady=(0, 20))
        
        # Кнопки
        buttons_frame = ctk.CTkFrame(request_window)
        buttons_frame.pack(fill="x", padx=20, pady=20)
        
        def submit_request():
            resource_name = resource_entry.get()
            resource_type = type_entry.get()
            justification = justification_text.get("1.0", tk.END).strip()
            duration = duration_entry.get()
            
            if not all([resource_name, resource_type, justification, duration]):
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            try:
                duration_int = int(duration)
            except ValueError:
                messagebox.showerror("Ошибка", "Срок доступа должен быть числом")
                return
            
            # Отправка заявки
            def submit_thread():
                try:
                    headers = {"Authorization": f"Bearer {self.auth_token}"}
                    data = {
                        "resource_name": resource_name,
                        "resource_type": resource_type,
                        "justification": justification,
                        "requested_access_duration": duration_int,
                        "priority": priority_var.get()
                    }
                    
                    response = requests.post(
                        f"{self.api_base_url}/requests",
                        json=data,
                        headers=headers,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        self.root.after(0, lambda: messagebox.showinfo("Успех", "Заявка создана успешно"))
                        self.root.after(0, request_window.destroy)
                        self.root.after(0, self.refresh_requests)
                    else:
                        error_msg = "Не удалось создать заявку"
                        try:
                            error_data = response.json()
                            error_msg = error_data.get("detail", error_msg)
                        except:
                            pass
                        self.root.after(0, lambda: messagebox.showerror("Ошибка", error_msg))
                        
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка создания заявки: {e}"))
            
            threading.Thread(target=submit_thread, daemon=True).start()
        
        submit_button = ctk.CTkButton(
            buttons_frame,
            text="📤 Отправить заявку",
            command=submit_request,
            width=150
        )
        submit_button.pack(side="left", padx=10)
        
        cancel_button = ctk.CTkButton(
            buttons_frame,
            text="❌ Отмена",
            command=request_window.destroy,
            width=120
        )
        cancel_button.pack(side="right", padx=10)
    
    def refresh_requests(self):
        """Обновление списка заявок"""
        if not self.auth_token:
            return
        
        def refresh_thread():
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(
                    f"{self.api_base_url}/requests",
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    requests_data = response.json()
                    
                    # Обновление списка заявок
                    self.root.after(0, lambda: self.update_requests_list(requests_data))
                    
            except Exception as e:
                print(f"Ошибка получения заявок: {e}")
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def update_requests_list(self, requests_data):
        """Обновление списка заявок в интерфейсе"""
        # Очистка существующих записей
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)
        
        # Добавление новых записей
        for request in requests_data:
            created_date = datetime.fromisoformat(request["created_at"].replace("Z", "+00:00")).strftime("%d.%m.%Y")
            
            self.requests_tree.insert("", "end", values=(
                request["resource_name"],
                request["status"],
                created_date,
                request["requested_access_duration"]
            ))
    
    def refresh_notifications(self):
        """Обновление списка уведомлений"""
        if not self.auth_token:
            return
        
        def refresh_thread():
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(
                    f"{self.api_base_url}/notifications",
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    notifications_data = response.json()
                    
                    # Обновление списка уведомлений
                    self.root.after(0, lambda: self.update_notifications_list(notifications_data))
                    
            except Exception as e:
                print(f"Ошибка получения уведомлений: {e}")
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def update_notifications_list(self, notifications_data):
        """Обновление списка уведомлений в интерфейсе"""
        self.notifications_listbox.delete(0, tk.END)
        
        if not notifications_data:
            self.notifications_listbox.insert(tk.END, "Уведомлений нет")
            return
        
        for notification in notifications_data:
            status_icon = "🔔" if not notification["is_read"] else "✅"
            created_date = datetime.fromisoformat(notification["created_at"].replace("Z", "+00:00")).strftime("%d.%m.%Y %H:%M")
            
            self.notifications_listbox.insert(tk.END, f"{status_icon} {notification['title']} ({created_date})")
    
    def mark_notification_read(self):
        """Отметка уведомления как прочитанного"""
        selection = self.notifications_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите уведомление")
            return
        
        # Здесь можно добавить логику для отметки конкретного уведомления
        messagebox.showinfo("Успех", "Уведомление отмечено как прочитанное")
        self.refresh_notifications()
    
    def save_settings(self):
        """Сохранение настроек"""
        new_api_url = self.api_url_entry.get()
        if new_api_url:
            self.api_base_url = new_api_url
            messagebox.showinfo("Успех", "Настройки сохранены")
        else:
            messagebox.showerror("Ошибка", "Введите URL API сервера")
    
    def show_window(self, icon=None, item=None):
        """Показ главного окна"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def open_web_portal(self, icon=None, item=None):
        """Открытие веб-портала"""
        webbrowser.open("http://localhost:3000")
    
    def quit_app(self, icon=None, item=None):
        """Выход из приложения"""
        self.root.quit()
    
    def on_closing(self):
        """Обработка закрытия окна"""
        # Сворачиваем в трей вместо закрытия
        self.root.withdraw()
    
    def run(self):
        """Запуск приложения"""
        self.root.mainloop()

if __name__ == "__main__":
    app = KeyKeeperApp()
    app.run()

