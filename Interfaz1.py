import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import json
import os
from datetime import datetime
import csv
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch

class ImageSegmentationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Segmentación de Imágenes")
        self.root.geometry("1200x700")
        
        # Variables de usuario
        self.users_file = "users.json"
        self.projects_file = "projects.json"
        self.current_user = None
        self.current_user_role = None  # 'admin' o 'analyst'
        self.current_project = None
        self.model_path = None
        
        # Variables de imágenes
        self.images = []
        self.current_image_index = 0
        self.analysis_results = []
        
        # Cargar datos
        self.load_users()
        self.load_projects()
        self.load_model_config()
        
        # Mostrar pantalla de login
        self.show_login()
    
    def load_users(self):
        """Cargar usuarios desde archivo JSON"""
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r') as f:
                self.users = json.load(f)
        else:
            # Crear usuarios por defecto
            self.users = {
                "admin": {"password": "admin123", "role": "admin"},
                "analista1": {"password": "analista123", "role": "analyst"}
            }
            self.save_users()
    
    def save_users(self):
        """Guardar usuarios en archivo JSON"""
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=4)
    
    def load_projects(self):
        """Cargar proyectos desde archivo JSON"""
        if os.path.exists(self.projects_file):
            with open(self.projects_file, 'r') as f:
                self.projects = json.load(f)
        else:
            self.projects = {}
            self.save_projects()
    
    def save_projects(self):
        """Guardar proyectos en archivo JSON"""
        with open(self.projects_file, 'w') as f:
            json.dump(self.projects, f, indent=4)
    
    def load_model_config(self):
        """Cargar configuración del modelo"""
        config_file = "model_config.json"
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.model_path = config.get('model_path', None)
        else:
            self.model_path = None
    
    def save_model_config(self):
        """Guardar configuración del modelo"""
        config_file = "model_config.json"
        with open(config_file, 'w') as f:
            json.dump({'model_path': self.model_path}, f, indent=4)
    
    def show_login(self):
        """CU01 - Pantalla de inicio de sesión"""
        self.login_frame = tk.Frame(self.root, bg="#f0f0f0")
        self.login_frame.pack(fill="both", expand=True)
        
        container = tk.Frame(self.login_frame, bg="white", padx=40, pady=30)
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(container, text="🔬 Sistema de Segmentación", 
                font=("Arial", 20, "bold"), bg="white", fg="#2c3e50").pack(pady=(0, 20))
        
        tk.Label(container, text="Usuario:", font=("Arial", 12), 
                bg="white", fg="#34495e").pack(anchor="w", pady=(10, 5))
        self.username_entry = tk.Entry(container, font=("Arial", 11), width=30)
        self.username_entry.pack(pady=(0, 15))
        
        tk.Label(container, text="Contraseña:", font=("Arial", 12), 
                bg="white", fg="#34495e").pack(anchor="w", pady=(0, 5))
        self.password_entry = tk.Entry(container, font=("Arial", 11), 
                                      width=30, show="●")
        self.password_entry.pack(pady=(0, 20))
        
        btn_frame = tk.Frame(container, bg="white")
        btn_frame.pack()
        
        tk.Button(btn_frame, text="Iniciar Sesión", command=self.login,
                 bg="#3498db", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Registrar", command=self.show_register_message,
                 bg="#95a5a6", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side="left", padx=5)
        
        self.password_entry.bind("<Return>", lambda e: self.login())
    
    def login(self):
        """CU01 - Iniciar sesión"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Advertencia", "Complete todos los campos")
            return
        
        if username in self.users and self.users[username]['password'] == password:
            self.current_user = username
            self.current_user_role = self.users[username]['role']
            self.login_frame.destroy()
            self.show_main_app()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
    
    def show_register_message(self):
        """Mensaje para solicitar registro"""
        messagebox.showinfo("Registro de Usuario", 
                          "Para crear una cuenta nueva, por favor contacte a su administrador.\n\n"
                          "El administrador podrá crear su usuario desde el panel de administración.")
    
    def logout(self):
        """CU02 - Cerrar sesión"""
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de cerrar la sesión actual?"):
            # Registrar hora de cierre
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"Sesión cerrada - Usuario: {self.current_user} - Hora: {timestamp}")
            
            # Limpiar variables
            self.current_user = None
            self.current_user_role = None
            self.current_project = None
            self.images = []
            self.analysis_results = []
            
            # Destruir ventana principal y volver a login
            for widget in self.root.winfo_children():
                widget.destroy()
            
            self.show_login()
    
    def show_main_app(self):
        """Interfaz principal de la aplicación"""
        main_frame = tk.Frame(self.root, bg="#ecf0f1")
        main_frame.pack(fill="both", expand=True)
        
        # Barra superior con menú
        header = tk.Frame(main_frame, bg="#34495e", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🔬 Sistema de Segmentación y Caracterización", 
                font=("Arial", 16, "bold"), bg="#34495e", fg="white").pack(side="left", padx=20, pady=15)
        
        # Información de usuario y botones
        user_frame = tk.Frame(header, bg="#34495e")
        user_frame.pack(side="right", padx=20)
        
        role_text = "👤 Admin" if self.current_user_role == "admin" else "👤 Analista"
        tk.Label(user_frame, text=f"{role_text}: {self.current_user}", 
                font=("Arial", 10), bg="#34495e", fg="#ecf0f1").pack(side="left", padx=10)
        
        # Botones de menú
        if self.current_user_role == "admin":
            tk.Button(user_frame, text="👥 Usuarios", command=self.show_user_management,
                     bg="#9b59b6", fg="white", font=("Arial", 9),
                     padx=10, pady=5, cursor="hand2").pack(side="left", padx=2)
            
            tk.Button(user_frame, text="🤖 Modelo", command=self.change_model,
                     bg="#e67e22", fg="white", font=("Arial", 9),
                     padx=10, pady=5, cursor="hand2").pack(side="left", padx=2)
        
        tk.Button(user_frame, text="⚙️ Mi Perfil", command=self.edit_own_profile,
                 bg="#16a085", fg="white", font=("Arial", 9),
                 padx=10, pady=5, cursor="hand2").pack(side="left", padx=2)
        
        tk.Button(user_frame, text="🚪 Cerrar Sesión", command=self.logout,
                 bg="#c0392b", fg="white", font=("Arial", 9),
                 padx=10, pady=5, cursor="hand2").pack(side="left", padx=2)
        
        # Contenedor principal
        content = tk.Frame(main_frame, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=10, pady=10)
        
        # === COLUMNA IZQUIERDA: Controles ===
        left_panel = tk.Frame(content, bg="white", width=250)
        left_panel.pack(side="left", fill="y", padx=(0, 5))
        left_panel.pack_propagate(False)
        
        # Gestión de proyectos
        tk.Label(left_panel, text="Gestión de Proyectos", font=("Arial", 12, "bold"),
                bg="white", fg="#2c3e50").pack(pady=(15, 10))
        
        tk.Button(left_panel, text="📁 Nuevo Proyecto", command=self.create_new_project,
                 bg="#27ae60", fg="white", font=("Arial", 10), 
                 width=20, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        tk.Button(left_panel, text="📂 Abrir Proyecto", command=self.open_project,
                 bg="#2980b9", fg="white", font=("Arial", 10),
                 width=20, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        # Proyecto actual
        self.project_label = tk.Label(left_panel, text="Proyecto: Ninguno", 
                                      font=("Arial", 9, "italic"), bg="white", fg="#7f8c8d")
        self.project_label.pack(pady=(5, 10))
        
        tk.Label(left_panel, text="────────────", bg="white", fg="#bdc3c7").pack(pady=5)
        
        # Cargar imágenes
        tk.Label(left_panel, text="Cargar Imágenes", font=("Arial", 12, "bold"),
                bg="white", fg="#2c3e50").pack(pady=(10, 10))
        
        tk.Button(left_panel, text="📁 Imagen Individual", command=self.load_single_image,
                 bg="#3498db", fg="white", font=("Arial", 10), 
                 width=20, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        tk.Button(left_panel, text="📂 Múltiples Imágenes", command=self.load_multiple_images,
                 bg="#9b59b6", fg="white", font=("Arial", 10),
                 width=20, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        tk.Label(left_panel, text="────────────", bg="white", fg="#bdc3c7").pack(pady=10)
        
        # Lista de imágenes
        tk.Label(left_panel, text="Imágenes Cargadas:", font=("Arial", 10, "bold"),
                bg="white", fg="#2c3e50").pack(pady=(5, 5))
        
        self.image_listbox = tk.Listbox(left_panel, font=("Arial", 9), 
                                        selectmode="single", height=10)
        self.image_listbox.pack(fill="both", expand=True, padx=10, pady=5)
        self.image_listbox.bind("<<ListboxSelect>>", self.on_image_select)
        
        tk.Button(left_panel, text="🗑️ Limpiar Todo", command=self.clear_all,
                 bg="#e74c3c", fg="white", font=("Arial", 9),
                 width=20, pady=5, cursor="hand2").pack(pady=(5, 15), padx=10)
        
        # === COLUMNA CENTRAL: Visualización ===
        center_panel = tk.Frame(content, bg="white")
        center_panel.pack(side="left", fill="both", expand=True, padx=5)
        
        tk.Label(center_panel, text="Vista Previa de Imagen", font=("Arial", 12, "bold"),
                bg="white", fg="#2c3e50").pack(pady=(15, 10))
        
        self.canvas_frame = tk.Frame(center_panel, bg="#ecf0f1", relief="sunken", bd=2)
        self.canvas_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.image_canvas = tk.Canvas(self.canvas_frame, bg="#ecf0f1")
        self.image_canvas.pack(fill="both", expand=True)
        
        # Navegación
        nav_frame = tk.Frame(center_panel, bg="white")
        nav_frame.pack(pady=(0, 15))
        
        tk.Button(nav_frame, text="◀ Anterior", command=self.prev_image,
                 bg="#95a5a6", fg="white", font=("Arial", 10),
                 padx=15, pady=5, cursor="hand2").pack(side="left", padx=5)
        
        self.image_counter_label = tk.Label(nav_frame, text="0 / 0", 
                                           font=("Arial", 10), bg="white")
        self.image_counter_label.pack(side="left", padx=15)
        
        tk.Button(nav_frame, text="Siguiente ▶", command=self.next_image,
                 bg="#95a5a6", fg="white", font=("Arial", 10),
                 padx=15, pady=5, cursor="hand2").pack(side="left", padx=5)
        
        # === COLUMNA DERECHA: Metadatos y Análisis ===
        right_panel = tk.Frame(content, bg="white", width=300)
        right_panel.pack(side="left", fill="y", padx=(5, 0))
        right_panel.pack_propagate(False)
        
        tk.Label(right_panel, text="Información", font=("Arial", 12, "bold"),
                bg="white", fg="#2c3e50").pack(pady=(15, 10))
        
        # Área de metadatos
        metadata_frame = tk.Frame(right_panel, bg="white")
        metadata_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(metadata_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.metadata_text = tk.Text(metadata_frame, font=("Courier", 9),
                                     wrap="word", yscrollcommand=scrollbar.set, height=12)
        self.metadata_text.pack(fill="both", expand=True)
        scrollbar.config(command=self.metadata_text.yview)
        
        tk.Label(right_panel, text="────────────", bg="white", fg="#bdc3c7").pack(pady=5)
        
        # Botones de análisis
        tk.Button(right_panel, text="🔍 Ejecutar Análisis", command=self.execute_analysis,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 width=25, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        tk.Button(right_panel, text="📊 Ver Resultados", command=self.view_results,
                 bg="#f39c12", fg="white", font=("Arial", 10, "bold"),
                 width=25, pady=8, cursor="hand2").pack(pady=5, padx=10)
        
        tk.Button(right_panel, text="💾 Exportar Reporte", command=self.export_report,
                 bg="#16a085", fg="white", font=("Arial", 10, "bold"),
                 width=25, pady=8, cursor="hand2").pack(pady=(15, 15), padx=10)
    
    def create_new_project(self):
        """CU03 - Crear nuevo proyecto"""
        project_name = simpledialog.askstring("Nuevo Proyecto", 
                                              "Ingrese el nombre del proyecto:",
                                              parent=self.root)
        
        if not project_name:
            return
        
        project_name = project_name.strip()
        
        if project_name in self.projects:
            messagebox.showerror("Error", "Ya existe un proyecto con ese nombre")
            return
        
        # Crear estructura del proyecto
        self.projects[project_name] = {
            'created_by': self.current_user,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'images': [],
            'results': []
        }
        
        self.save_projects()
        self.current_project = project_name
        self.project_label.config(text=f"Proyecto: {project_name}")
        
        messagebox.showinfo("Éxito", f"Proyecto '{project_name}' creado correctamente")
    
    def open_project(self):
        """Abrir proyecto existente"""
        if not self.projects:
            messagebox.showinfo("Información", "No hay proyectos disponibles")
            return
        
        project_window = tk.Toplevel(self.root)
        project_window.title("Abrir Proyecto")
        project_window.geometry("400x300")
        project_window.transient(self.root)
        project_window.grab_set()
        
        tk.Label(project_window, text="Seleccione un proyecto:", 
                font=("Arial", 12, "bold")).pack(pady=15)
        
        listbox = tk.Listbox(project_window, font=("Arial", 10))
        listbox.pack(fill="both", expand=True, padx=20, pady=10)
        
        for project in self.projects.keys():
            listbox.insert(tk.END, project)
        
        def open_selected():
            selection = listbox.curselection()
            if selection:
                project_name = listbox.get(selection[0])
                self.current_project = project_name
                self.project_label.config(text=f"Proyecto: {project_name}")
                project_window.destroy()
                messagebox.showinfo("Éxito", f"Proyecto '{project_name}' abierto")
        
        tk.Button(project_window, text="Abrir", command=open_selected,
                 bg="#3498db", fg="white", font=("Arial", 10),
                 padx=20, pady=8).pack(pady=10)
    
    def load_single_image(self):
        """CU04 - Cargar imagen individual"""
        if not self.current_project:
            messagebox.showwarning("Advertencia", "Debe crear o abrir un proyecto primero")
            return
        
        file = filedialog.askopenfilename(
            title="Seleccionar Imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff")]
        )
        if file:
            self.add_image(file)
    
    def load_multiple_images(self):
        """CU04 - Cargar múltiples imágenes"""
        if not self.current_project:
            messagebox.showwarning("Advertencia", "Debe crear o abrir un proyecto primero")
            return
        
        files = filedialog.askopenfilenames(
            title="Seleccionar Múltiples Imágenes",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff")]
        )
        for file in files:
            self.add_image(file)
    
    def add_image(self, filepath):
        """Agregar imagen al proyecto"""
        try:
            img = Image.open(filepath)
            image_data = {
                'path': filepath,
                'name': os.path.basename(filepath),
                'image': img,
                'metadata': self.extract_metadata(filepath, img)
            }
            self.images.append(image_data)
            self.image_listbox.insert(tk.END, os.path.basename(filepath))
            
            # Guardar en proyecto
            if self.current_project:
                self.projects[self.current_project]['images'].append(filepath)
                self.save_projects()
            
            if len(self.images) == 1:
                self.current_image_index = 0
                self.display_current_image()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{str(e)}")
    
    def extract_metadata(self, filepath, img):
        """Extraer metadatos de la imagen"""
        file_stats = os.stat(filepath)
        return {
            'Nombre': os.path.basename(filepath),
            'Ruta': filepath,
            'Formato': img.format,
            'Modo': img.mode,
            'Dimensiones': f"{img.width} x {img.height} px",
            'Tamaño Archivo': f"{file_stats.st_size / 1024:.2f} KB",
            'Fecha Creación': datetime.fromtimestamp(file_stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            'Fecha Modificación': datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def on_image_select(self, event):
        """Evento al seleccionar imagen de la lista"""
        selection = self.image_listbox.curselection()
        if selection:
            self.current_image_index = selection[0]
            self.display_current_image()
    
    def display_current_image(self):
        """Mostrar la imagen actual"""
        if not self.images:
            self.metadata_text.delete(1.0, tk.END)
            self.image_counter_label.config(text="0 / 0")
            return
        
        img_data = self.images[self.current_image_index]
        img = img_data['image']
        
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            img_copy = img.copy()
            img_copy.thumbnail((canvas_width - 20, canvas_height - 20), Image.Resampling.LANCZOS)
            
            self.photo = ImageTk.PhotoImage(img_copy)
            self.image_canvas.delete("all")
            self.image_canvas.create_image(
                canvas_width // 2, canvas_height // 2, 
                image=self.photo, anchor="center"
            )
        
        self.metadata_text.delete(1.0, tk.END)
        for key, value in img_data['metadata'].items():
            self.metadata_text.insert(tk.END, f"{key}:\n  {value}\n\n")
        
        self.image_counter_label.config(
            text=f"{self.current_image_index + 1} / {len(self.images)}"
        )
        
        self.image_listbox.selection_clear(0, tk.END)
        self.image_listbox.selection_set(self.current_image_index)
    
    def prev_image(self):
        """Imagen anterior"""
        if self.images and self.current_image_index > 0:
            self.current_image_index -= 1
            self.display_current_image()
    
    def next_image(self):
        """Siguiente imagen"""
        if self.images and self.current_image_index < len(self.images) - 1:
            self.current_image_index += 1
            self.display_current_image()
    
    def clear_all(self):
        """Limpiar todas las imágenes"""
        if messagebox.askyesno("Confirmar", "¿Eliminar todas las imágenes cargadas?"):
            self.images = []
            self.current_image_index = 0
            self.image_listbox.delete(0, tk.END)
            self.image_canvas.delete("all")
            self.metadata_text.delete(1.0, tk.END)
            self.image_counter_label.config(text="0 / 0")
    
    def execute_analysis(self):
        """CU05 - Ejecutar análisis de segmentación"""
        if not self.images:
            messagebox.showwarning("Advertencia", "No hay imágenes cargadas")
            return
        
        if not self.model_path:
            messagebox.showwarning("Advertencia", 
                                 "No hay modelo de reconocimiento configurado.\n"
                                 "El administrador debe cargar un modelo primero.")
            return
        
        # Simular análisis con barra de progreso
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Ejecutando Análisis")
        progress_window.geometry("400x150")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        tk.Label(progress_window, text="Procesando imágenes...", 
                font=("Arial", 12)).pack(pady=20)
        
        progress_bar = ttk.Progressbar(progress_window, length=300, mode='determinate')
        progress_bar.pack(pady=10)
        
        status_label = tk.Label(progress_window, text="", font=("Arial", 9))
        status_label.pack()
        
        # Simular procesamiento
        total_images = len(self.images)
        for i, img_data in enumerate(self.images):
            progress_bar['value'] = ((i + 1) / total_images) * 100
            status_label.config(text=f"Procesando: {img_data['name']}")
            progress_window.update()
            
            # Simular análisis (en producción aquí iría el modelo real)
            result = self.simulate_segmentation(img_data)
            self.analysis_results.append(result)
            
            self.root.after(500)  # Pausa simulada
        
        # Guardar resultados en proyecto
        if self.current_project:
            self.projects[self.current_project]['results'] = self.analysis_results
            self.save_projects()
        
        progress_window.destroy()
        messagebox.showinfo("Éxito", 
                          f"Análisis completado para {total_images} imagen(es)")
    
    def simulate_segmentation(self, img_data):
        """Simular segmentación (placeholder para el modelo real)"""
        img = img_data['image']
        
        # Simulación de resultados
        import random
        num_segments = random.randint(5, 15)
        
        segments = []
        for i in range(num_segments):
            segments.append({
                'id': i + 1,
                'area': random.uniform(100, 5000),
                'perimeter': random.uniform(50, 300),
                'centroid_x': random.uniform(0, img.width),
                'centroid_y': random.uniform(0, img.height)
            })
        
        return {
            'image_name': img_data['name'],
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'num_segments': num_segments,
            'segments': segments,
            'model_used': self.model_path if self.model_path else "Simulación"
        }
    
    def view_results(self):
        """CU06 - Visualizar resultados del análisis"""
        if not self.analysis_results:
            messagebox.showinfo("Información", 
                              "No hay resultados de análisis disponibles.\n"
                              "Ejecute primero un análisis.")
            return
        
        # Ventana de resultados
        results_window = tk.Toplevel(self.root)
        results_window.title("Resultados del Análisis")
        results_window.geometry("900x600")
        
        tk.Label(results_window, text="📊 Resultados del Análisis", 
                font=("Arial", 16, "bold")).pack(pady=15)
        
        # Frame con scrollbar
        container = tk.Frame(results_window)
        container.pack(fill="both", expand=True, padx=20, pady=10)
        
        scrollbar_y = tk.Scrollbar(container, orient="vertical")
        scrollbar_x = tk.Scrollbar(container, orient="horizontal")
        
        # Tabla de resultados
        results_text = tk.Text(container, font=("Courier", 9), 
                              wrap="none",
                              yscrollcommand=scrollbar_y.set,
                              xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.config(command=results_text.yview)
        scrollbar_x.config(command=results_text.xview)
        
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        results_text.pack(fill="both", expand=True)
        
        # Mostrar resultados
        for result in self.analysis_results:
            results_text.insert(tk.END, "="*80 + "\n")
            results_text.insert(tk.END, f"IMAGEN: {result['image_name']}\n")
            results_text.insert(tk.END, f"Fecha/Hora: {result['timestamp']}\n")
            results_text.insert(tk.END, f"Modelo: {result['model_used']}\n")
            results_text.insert(tk.END, f"Segmentos detectados: {result['num_segments']}\n")
            results_text.insert(tk.END, "-"*80 + "\n\n")
            
            # Encabezados
            results_text.insert(tk.END, f"{'ID':<6} {'Área (px²)':<15} {'Perímetro (px)':<18} {'Centro X':<12} {'Centro Y':<12}\n")
            results_text.insert(tk.END, "-"*80 + "\n")
            
            # Datos de segmentos
            for seg in result['segments']:
                results_text.insert(tk.END, 
                    f"{seg['id']:<6} {seg['area']:<15.2f} {seg['perimeter']:<18.2f} "
                    f"{seg['centroid_x']:<12.2f} {seg['centroid_y']:<12.2f}\n")
            
            results_text.insert(tk.END, "\n\n")
        
        results_text.config(state="disabled")
        
        # Botón cerrar
        tk.Button(results_window, text="Cerrar", command=results_window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 10),
                 padx=30, pady=8).pack(pady=15)
    
    def export_report(self):
        """CU07 - Exportar reporte del proyecto"""
        if not self.analysis_results:
            messagebox.showwarning("Advertencia", 
                                 "No hay resultados para exportar.\n"
                                 "Ejecute primero un análisis.")
            return
        
        # Seleccionar formato
        export_window = tk.Toplevel(self.root)
        export_window.title("Exportar Reporte")
        export_window.geometry("400x250")
        export_window.transient(self.root)
        export_window.grab_set()
        
        tk.Label(export_window, text="Seleccione el formato de exportación:", 
                font=("Arial", 12, "bold")).pack(pady=20)
        
        format_var = tk.StringVar(value="pdf")
        
        tk.Radiobutton(export_window, text="PDF - Reporte completo", 
                      variable=format_var, value="pdf",
                      font=("Arial", 11)).pack(pady=5)
        
        tk.Radiobutton(export_window, text="CSV - Datos tabulares", 
                      variable=format_var, value="csv",
                      font=("Arial", 11)).pack(pady=5)
        
        tk.Radiobutton(export_window, text="JSON - Datos estructurados", 
                      variable=format_var, value="json",
                      font=("Arial", 11)).pack(pady=5)
        
        def do_export():
            format_type = format_var.get()
            export_window.destroy()
            
            if format_type == "pdf":
                self.export_pdf()
            elif format_type == "csv":
                self.export_csv()
            else:
                self.export_json()
        
        tk.Button(export_window, text="Exportar", command=do_export,
                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                 padx=30, pady=10).pack(pady=20)
    
    def export_pdf(self):
        """Exportar reporte en PDF"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"reporte_{self.current_project}_{datetime.now().strftime('%Y%m%d')}.pdf"
        )
        
        if not filepath:
            return
        
        try:
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            # Título
            title = Paragraph(f"<b>Reporte de Análisis - {self.current_project}</b>", 
                            styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 0.3*inch))
            
            # Información general
            info_text = f"""
            <b>Usuario:</b> {self.current_user}<br/>
            <b>Fecha:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
            <b>Total de imágenes analizadas:</b> {len(self.analysis_results)}<br/>
            <b>Modelo utilizado:</b> {self.model_path if self.model_path else 'Simulación'}<br/>
            """
            elements.append(Paragraph(info_text, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Resultados por imagen
            for result in self.analysis_results:
                elements.append(Paragraph(f"<b>Imagen: {result['image_name']}</b>", 
                                        styles['Heading2']))
                elements.append(Spacer(1, 0.1*inch))
                
                # Tabla de resultados
                data = [['ID', 'Área (px²)', 'Perímetro (px)', 'Centro X', 'Centro Y']]
                for seg in result['segments']:
                    data.append([
                        str(seg['id']),
                        f"{seg['area']:.2f}",
                        f"{seg['perimeter']:.2f}",
                        f"{seg['centroid_x']:.2f}",
                        f"{seg['centroid_y']:.2f}"
                    ])
                
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                elements.append(table)
                elements.append(Spacer(1, 0.3*inch))
            
            doc.build(elements)
            messagebox.showinfo("Éxito", f"Reporte PDF exportado:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el PDF:\n{str(e)}")
    
    def export_csv(self):
        """Exportar resultados en CSV"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile=f"resultados_{self.current_project}_{datetime.now().strftime('%Y%m%d')}.csv"
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Encabezados
                writer.writerow(['Imagen', 'Timestamp', 'ID_Segmento', 'Area', 
                               'Perimetro', 'Centro_X', 'Centro_Y'])
                
                # Datos
                for result in self.analysis_results:
                    for seg in result['segments']:
                        writer.writerow([
                            result['image_name'],
                            result['timestamp'],
                            seg['id'],
                            f"{seg['area']:.2f}",
                            f"{seg['perimeter']:.2f}",
                            f"{seg['centroid_x']:.2f}",
                            f"{seg['centroid_y']:.2f}"
                        ])
            
            messagebox.showinfo("Éxito", f"Datos CSV exportados:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el CSV:\n{str(e)}")
    
    def export_json(self):
        """Exportar resultados en JSON"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile=f"resultados_{self.current_project}_{datetime.now().strftime('%Y%m%d')}.json"
        )
        
        if not filepath:
            return
        
        try:
            export_data = {
                'proyecto': self.current_project,
                'usuario': self.current_user,
                'fecha_exportacion': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'resultados': self.analysis_results
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=4, ensure_ascii=False)
            
            messagebox.showinfo("Éxito", f"Datos JSON exportados:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el JSON:\n{str(e)}")
    
    def show_user_management(self):
        """CU08, CU09, CU10 - Panel de gestión de usuarios (solo admin)"""
        if self.current_user_role != "admin":
            messagebox.showwarning("Acceso Denegado", 
                                 "Solo los administradores pueden gestionar usuarios")
            return
        
        admin_panel = tk.Toplevel(self.root)
        admin_panel.title("Gestión de Usuarios")
        admin_panel.geometry("750x550")
        admin_panel.configure(bg="#ecf0f1")
        
        # Header
        header = tk.Frame(admin_panel, bg="#c0392b", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="👥 Gestión de Usuarios", 
                font=("Arial", 16, "bold"), bg="#c0392b", fg="white").pack(pady=15)
        
        content = tk.Frame(admin_panel, bg="#ecf0f1")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # === CU08 - Agregar usuario ===
        add_frame = tk.LabelFrame(content, text="  Agregar Nuevo Usuario (CU08)  ", 
                                 font=("Arial", 11, "bold"), bg="white", 
                                 fg="#2c3e50", padx=20, pady=15)
        add_frame.pack(fill="x", pady=(0, 15))
        
        input_frame = tk.Frame(add_frame, bg="white")
        input_frame.pack()
        
        tk.Label(input_frame, text="Usuario:", font=("Arial", 10), 
                bg="white").grid(row=0, column=0, sticky="w", pady=5, padx=(0, 10))
        new_user_entry = tk.Entry(input_frame, font=("Arial", 10), width=18)
        new_user_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(input_frame, text="Contraseña:", font=("Arial", 10), 
                bg="white").grid(row=0, column=2, sticky="w", pady=5, padx=(15, 10))
        new_pass_entry = tk.Entry(input_frame, font=("Arial", 10), width=18, show="●")
        new_pass_entry.grid(row=0, column=3, pady=5, padx=5)
        
        tk.Label(input_frame, text="Rol:", font=("Arial", 10), 
                bg="white").grid(row=1, column=0, sticky="w", pady=5, padx=(0, 10))
        
        role_var = tk.StringVar(value="analyst")
        role_frame = tk.Frame(input_frame, bg="white")
        role_frame.grid(row=1, column=1, columnspan=3, sticky="w", pady=5)
        
        tk.Radiobutton(role_frame, text="Analista", variable=role_var, 
                      value="analyst", bg="white").pack(side="left", padx=10)
        tk.Radiobutton(role_frame, text="Administrador", variable=role_var, 
                      value="admin", bg="white").pack(side="left", padx=10)
        
        def add_user():
            username = new_user_entry.get().strip()
            password = new_pass_entry.get()
            role = role_var.get()
            
            if not username or not password:
                messagebox.showwarning("Advertencia", "Complete todos los campos", 
                                     parent=admin_panel)
                return
            
            if username in self.users:
                messagebox.showerror("Error", "El usuario ya existe", parent=admin_panel)
                return
            
            self.users[username] = {"password": password, "role": role}
            self.save_users()
            
            role_text = "Administrador" if role == "admin" else "Analista"
            messagebox.showinfo("Éxito", 
                              f"Usuario '{username}' creado como {role_text}", 
                              parent=admin_panel)
            
            new_user_entry.delete(0, tk.END)
            new_pass_entry.delete(0, tk.END)
            refresh_user_list()
        
        tk.Button(add_frame, text="➕ Agregar Usuario", command=add_user,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(pady=(10, 0))
        
        # === CU09 y CU10 - Lista y gestión de usuarios ===
        list_frame = tk.LabelFrame(content, text="  Usuarios Registrados (CU09/CU10)  ", 
                                  font=("Arial", 11, "bold"), bg="white", 
                                  fg="#2c3e50", padx=15, pady=15)
        list_frame.pack(fill="both", expand=True)
        
        list_container = tk.Frame(list_frame, bg="white")
        list_container.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side="right", fill="y")
        
        user_listbox = tk.Listbox(list_container, font=("Arial", 10), 
                                  yscrollcommand=scrollbar.set, height=10)
        user_listbox.pack(fill="both", expand=True, side="left")
        scrollbar.config(command=user_listbox.yview)
        
        def refresh_user_list():
            user_listbox.delete(0, tk.END)
            for username, data in sorted(self.users.items()):
                role_icon = "👑" if data['role'] == "admin" else "👤"
                role_text = "Admin" if data['role'] == "admin" else "Analista"
                user_listbox.insert(tk.END, f"{role_icon} {username} ({role_text})")
        
        def edit_user():
            """CU09 - Editar usuario"""
            selection = user_listbox.curselection()
            if not selection:
                messagebox.showwarning("Advertencia", 
                                     "Seleccione un usuario para editar", 
                                     parent=admin_panel)
                return
            
            selected_text = user_listbox.get(selection[0])
            username = selected_text.split(" ")[1]
            
            edit_window = tk.Toplevel(admin_panel)
            edit_window.title("Editar Usuario")
            edit_window.geometry("400x280")
            edit_window.transient(admin_panel)
            edit_window.grab_set()
            
            tk.Label(edit_window, text=f"Editando: {username}", 
                    font=("Arial", 14, "bold")).pack(pady=15)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(pady=10)
            
            tk.Label(form_frame, text="Nuevo Usuario:", 
                    font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=10, padx=10)
            new_username_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
            new_username_entry.insert(0, username)
            new_username_entry.grid(row=0, column=1, pady=10, padx=10)
            
            tk.Label(form_frame, text="Nueva Contraseña:", 
                    font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10, padx=10)
            new_password_entry = tk.Entry(form_frame, font=("Arial", 10), 
                                         width=25, show="●")
            new_password_entry.insert(0, self.users[username]['password'])
            new_password_entry.grid(row=1, column=1, pady=10, padx=10)
            
            tk.Label(form_frame, text="Rol:", 
                    font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=10, padx=10)
            
            edit_role_var = tk.StringVar(value=self.users[username]['role'])
            role_edit_frame = tk.Frame(form_frame)
            role_edit_frame.grid(row=2, column=1, sticky="w", pady=10, padx=10)
            
            tk.Radiobutton(role_edit_frame, text="Analista", 
                          variable=edit_role_var, value="analyst").pack(side="left", padx=5)
            tk.Radiobutton(role_edit_frame, text="Admin", 
                          variable=edit_role_var, value="admin").pack(side="left", padx=5)
            
            def save_changes():
                new_username = new_username_entry.get().strip()
                new_password = new_password_entry.get()
                new_role = edit_role_var.get()
                
                if not new_username or not new_password:
                    messagebox.showwarning("Advertencia", "Complete todos los campos", 
                                         parent=edit_window)
                    return
                
                if new_username != username and new_username in self.users:
                    messagebox.showerror("Error", "El nuevo nombre de usuario ya existe", 
                                       parent=edit_window)
                    return
                
                # Actualizar usuario
                if new_username != username:
                    del self.users[username]
                
                self.users[new_username] = {"password": new_password, "role": new_role}
                self.save_users()
                
                messagebox.showinfo("Éxito", "Usuario actualizado correctamente", 
                                  parent=edit_window)
                edit_window.destroy()
                refresh_user_list()
            
            tk.Button(edit_window, text="💾 Guardar Cambios", command=save_changes,
                     bg="#3498db", fg="white", font=("Arial", 10, "bold"),
                     padx=20, pady=8).pack(pady=15)
        
        def delete_user():
            """CU10 - Eliminar usuario"""
            selection = user_listbox.curselection()
            if not selection:
                messagebox.showwarning("Advertencia", 
                                     "Seleccione un usuario para eliminar", 
                                     parent=admin_panel)
                return
            
            selected_text = user_listbox.get(selection[0])
            username = selected_text.split(" ")[1]
            
            # Verificar que no sea el usuario actual
            if username == self.current_user:
                messagebox.showerror("Error", 
                                   "No puede eliminar su propio usuario mientras está en uso", 
                                   parent=admin_panel)
                return
            
            # Contar administradores
            admin_count = sum(1 for u in self.users.values() if u['role'] == 'admin')
            if self.users[username]['role'] == 'admin' and admin_count <= 1:
                messagebox.showerror("Error", 
                                   "No puede eliminar el último administrador del sistema", 
                                   parent=admin_panel)
                return
            
            if messagebox.askyesno("Confirmar", 
                                  f"¿Está seguro de eliminar al usuario '{username}'?", 
                                  parent=admin_panel):
                del self.users[username]
                self.save_users()
                messagebox.showinfo("Éxito", f"Usuario '{username}' eliminado", 
                                  parent=admin_panel)
                refresh_user_list()
        
        # Botones de acción
        btn_frame = tk.Frame(list_frame, bg="white")
        btn_frame.pack(pady=(10, 0))
        
        tk.Button(btn_frame, text="🔄 Actualizar", command=refresh_user_list,
                 bg="#3498db", fg="white", font=("Arial", 9),
                 padx=12, pady=6, cursor="hand2").pack(side="left", padx=3)
        
        tk.Button(btn_frame, text="✏️ Editar", command=edit_user,
                 bg="#f39c12", fg="white", font=("Arial", 9),
                 padx=12, pady=6, cursor="hand2").pack(side="left", padx=3)
        
        tk.Button(btn_frame, text="🗑️ Eliminar", command=delete_user,
                 bg="#e74c3c", fg="white", font=("Arial", 9),
                 padx=12, pady=6, cursor="hand2").pack(side="left", padx=3)
        
        refresh_user_list()
    
    def edit_own_profile(self):
        """CU09 - Editar perfil propio (analista o admin)"""
        profile_window = tk.Toplevel(self.root)
        profile_window.title("Editar Mi Perfil")
        profile_window.geometry("450x300")
        profile_window.transient(self.root)
        profile_window.grab_set()
        
        tk.Label(profile_window, text="⚙️ Editar Mi Perfil", 
                font=("Arial", 16, "bold")).pack(pady=20)
        
        form_frame = tk.Frame(profile_window)
        form_frame.pack(pady=10)
        
        tk.Label(form_frame, text="Usuario actual:", 
                font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", pady=10, padx=10)
        tk.Label(form_frame, text=self.current_user, 
                font=("Arial", 10)).grid(row=0, column=1, sticky="w", pady=10, padx=10)
        
        tk.Label(form_frame, text="Nueva Contraseña:", 
                font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10, padx=10)
        new_pass = tk.Entry(form_frame, font=("Arial", 10), width=25, show="●")
        new_pass.grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Confirmar Contraseña:", 
                font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=10, padx=10)
        confirm_pass = tk.Entry(form_frame, font=("Arial", 10), width=25, show="●")
        confirm_pass.grid(row=2, column=1, pady=10, padx=10)
        
        def save_profile():
            new_password = new_pass.get()
            confirm_password = confirm_pass.get()
            
            if not new_password:
                messagebox.showwarning("Advertencia", "Ingrese una contraseña", 
                                     parent=profile_window)
                return
            
            if new_password != confirm_password:
                messagebox.showerror("Error", "Las contraseñas no coinciden", 
                                   parent=profile_window)
                return
            
            self.users[self.current_user]['password'] = new_password
            self.save_users()
            
            messagebox.showinfo("Éxito", "Contraseña actualizada correctamente", 
                              parent=profile_window)
            profile_window.destroy()
        
        tk.Button(profile_window, text="💾 Guardar Cambios", command=save_profile,
                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                 padx=30, pady=10).pack(pady=20)
    
    def change_model(self):
        """CU11 - Cambiar modelo de reconocimiento (solo admin)"""
        if self.current_user_role != "admin":
            messagebox.showwarning("Acceso Denegado", 
                                 "Solo los administradores pueden cambiar el modelo")
            return
        
        model_window = tk.Toplevel(self.root)
        model_window.title("Gestión de Modelo")
        model_window.geometry("550x350")
        model_window.transient(self.root)
        model_window.grab_set()
        
        tk.Label(model_window, text="🤖 Gestión de Modelo de Reconocimiento", 
                font=("Arial", 14, "bold")).pack(pady=20)
        
        info_frame = tk.LabelFrame(model_window, text="Modelo Actual", 
                                   font=("Arial", 11, "bold"), padx=20, pady=15)
        info_frame.pack(fill="x", padx=20, pady=10)
        
        current_model_label = tk.Label(info_frame, 
                                       text=f"Ruta: {self.model_path if self.model_path else 'No configurado'}", 
                                       font=("Arial", 10), wraplength=450)
        current_model_label.pack()
        
        tk.Label(model_window, text="Cargar nuevo modelo:", 
                font=("Arial", 11, "bold")).pack(pady=(20, 10))
        
        def load_model():
            file = filedialog.askopenfilename(
                title="Seleccionar Archivo de Modelo",
                filetypes=[
                    ("Modelos", "*.h5 *.pkl *.pth *.pt *.onnx"),
                    ("Todos los archivos", "*.*")
                ]
            )
            
            if file:
                self.model_path = file
                self.save_model_config()
                current_model_label.config(text=f"Ruta: {self.model_path}")
                messagebox.showinfo("Éxito", 
                                  "Modelo cargado correctamente.\n"
                                  "El nuevo modelo será utilizado en los próximos análisis.", 
                                  parent=model_window)
        
        tk.Button(model_window, text="📁 Seleccionar Archivo de Modelo", 
                 command=load_model,
                 bg="#3498db", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=10, cursor="hand2").pack(pady=10)
        
        tk.Label(model_window, text="Formatos soportados: .h5, .pkl, .pth, .pt, .onnx", 
                font=("Arial", 9, "italic"), fg="#7f8c8d").pack(pady=5)
        
        tk.Button(model_window, text="Cerrar", command=model_window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 10),
                 padx=30, pady=8).pack(pady=20)

if __name__ == "__main__":
    root = tk.Tk()
    app = Image
