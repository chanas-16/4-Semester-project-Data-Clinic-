import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd

class MainWindow:
    """Modern CustomTkinter main window for DataClinic / CodeClinic with sidebar, dynamic preview, KPI dashboard, and dynamic visualizer."""
    
    def __init__(self, root: ctk.CTk, controller=None):
        self.root = root
        self.controller = controller
        
        self.root.title("DataClinic - AI Dataset & Code Healer")
        self.root.geometry("1100x780")
        
        # Enable grid layout on root window
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Store state for dynamic theme redraws
        self.last_issues = None
        self.last_file_type = None
        self.canvas = None
        
        # --- Sidebar (Left Control Panel) ---
        self.sidebar = ctk.CTkFrame(self.root, width=240, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)  # Spacer row pushes theme selector to bottom
        
        # Sidebar Logo and Title
        title_lbl = ctk.CTkLabel(self.sidebar, text="DataClinic", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        title_lbl.grid(row=0, column=0, padx=20, pady=(25, 5), sticky="w")
        
        subtitle_lbl = ctk.CTkLabel(self.sidebar, text="✨ AI Code & Data Healer", font=ctk.CTkFont(family="Segoe UI", size=12, slant="italic"), text_color="gray")
        subtitle_lbl.grid(row=1, column=0, padx=20, pady=(0, 25), sticky="w")
        
        # Control Buttons
        self.btn_load = ctk.CTkButton(self.sidebar, text="📂 Load File", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                                      command=self.on_load_clicked)
        self.btn_load.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_diagnose = ctk.CTkButton(self.sidebar, text="🔍 Diagnose Errors", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                                          command=self.on_diagnose_clicked, state="disabled", fg_color="#d35400", hover_color="#b33600")
        self.btn_diagnose.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_heal = ctk.CTkButton(self.sidebar, text="✨ Auto-Heal File", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                                      command=self.on_heal_clicked, state="disabled", fg_color="#27ae60", hover_color="#1e7b43")
        self.btn_heal.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_export = ctk.CTkButton(self.sidebar, text="💾 Export Clean File", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                                        command=self.on_export_clicked, state="disabled", fg_color="#8e44ad", hover_color="#6c3483")
        self.btn_export.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        # API Key Input
        api_lbl = ctk.CTkLabel(self.sidebar, text="Groq API Key:", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color="gray")
        api_lbl.grid(row=6, column=0, padx=20, pady=(15, 0), sticky="w")
        
        env_key = os.environ.get("GROQ_API_KEY", "")
        self.entry_api_key = ctk.CTkEntry(self.sidebar, placeholder_text="gsk_...", show="*")
        self.entry_api_key.grid(row=7, column=0, padx=20, pady=(5, 15), sticky="ew")
        if env_key:
            self.entry_api_key.insert(0, env_key)
            
        # Sidebar Theme Switcher
        theme_lbl = ctk.CTkLabel(self.sidebar, text="Theme Mode:", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color="gray")
        theme_lbl.grid(row=11, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.theme_menu = ctk.CTkOptionMenu(self.sidebar, values=["System", "Dark", "Light"], command=self.change_appearance_mode_event)
        self.theme_menu.grid(row=12, column=0, padx=20, pady=(5, 25), sticky="ew")
        
        # --- Workspace (Right Work Area) ---
        self.workspace = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.workspace.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.workspace.grid_rowconfigure(1, weight=1)
        self.workspace.grid_columnconfigure(0, weight=1)
        
        # Status Bar Header
        self.top_panel = ctk.CTkFrame(self.workspace, height=45, corner_radius=8)
        self.top_panel.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        self.top_panel.grid_columnconfigure(0, weight=1)
        self.top_panel.grid_rowconfigure(0, weight=1)
        
        self.lbl_status = ctk.CTkLabel(self.top_panel, text="Please load a dataset or code file to begin.", 
                                       font=ctk.CTkFont(family="Segoe UI", size=13, slant="italic"), text_color="gray")
        self.lbl_status.grid(row=0, column=0, padx=15, pady=8, sticky="w")
        
        # Workspace Tabs
        self.tabview = ctk.CTkTabview(self.workspace)
        self.tabview.grid(row=1, column=0, sticky="nsew")
        
        self.tabview.add("📊 Preview")
        self.tabview.add("🩺 Diagnostics")
        self.tabview.add("📈 Visualizer")
        
        # Set up Tab Layouts
        self.setup_preview_tab()
        self.setup_diagnostics_tab()
        self.setup_visualizer_tab()
        
        # Set initial styling for modern treeviews
        self.update_treeview_styles()

    def set_controller(self, controller):
        self.controller = controller

    def get_api_key(self) -> str:
        return self.entry_api_key.get().strip()

    def setup_preview_tab(self):
        tab = self.tabview.tab("📊 Preview")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        # Container for dataset view
        self.tree_frame = ctk.CTkFrame(tab, corner_radius=8)
        self.tree_frame.grid_columnconfigure(0, weight=1)
        self.tree_frame.grid_rowconfigure(0, weight=1)
        
        tree_scroll_y = ctk.CTkScrollbar(self.tree_frame, orientation="vertical")
        tree_scroll_y.grid(row=0, column=1, sticky="ns")
        tree_scroll_x = ctk.CTkScrollbar(self.tree_frame, orientation="horizontal")
        tree_scroll_x.grid(row=1, column=0, sticky="ew")
        
        self.tree = ttk.Treeview(self.tree_frame, 
                                 yscrollcommand=tree_scroll_y.set, 
                                 xscrollcommand=tree_scroll_x.set, 
                                 show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")
        tree_scroll_y.configure(command=self.tree.yview)
        tree_scroll_x.configure(command=self.tree.xview)
        
        # Container for code view
        self.textbox_code = ctk.CTkTextbox(tab, font=ctk.CTkFont(family="Consolas", size=12), wrap="none")
        
        # Initially grid the dataset preview layout as placeholder
        self.tree_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

    def setup_diagnostics_tab(self):
        tab = self.tabview.tab("🩺 Diagnostics")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # KPI Dashboard Panel
        kpi_frame = ctk.CTkFrame(tab, fg_color="transparent")
        kpi_frame.grid(row=0, column=0, sticky="ew", pady=(5, 15))
        kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # KPI Card 1: Rows/Lines
        self.card_rows = ctk.CTkFrame(kpi_frame)
        self.card_rows.grid(row=0, column=0, padx=5, sticky="ew")
        self.card_rows.grid_columnconfigure(0, weight=1)
        self.card_rows_title = ctk.CTkLabel(self.card_rows, text="📋 TOTAL ROWS", font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"), text_color="gray")
        self.card_rows_title.grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")
        self.lbl_kpi_rows = ctk.CTkLabel(self.card_rows, text="-", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        self.lbl_kpi_rows.grid(row=1, column=0, padx=15, pady=(0, 12), sticky="w")
        
        # KPI Card 2: Columns/Language
        self.card_cols = ctk.CTkFrame(kpi_frame)
        self.card_cols.grid(row=0, column=1, padx=5, sticky="ew")
        self.card_cols.grid_columnconfigure(0, weight=1)
        self.card_cols_title = ctk.CTkLabel(self.card_cols, text="📊 TOTAL COLUMNS", font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"), text_color="gray")
        self.card_cols_title.grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")
        self.lbl_kpi_cols = ctk.CTkLabel(self.card_cols, text="-", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        self.lbl_kpi_cols.grid(row=1, column=0, padx=15, pady=(0, 12), sticky="w")
        
        # KPI Card 3: Duplicates/Issues
        self.card_dups = ctk.CTkFrame(kpi_frame)
        self.card_dups.grid(row=0, column=2, padx=5, sticky="ew")
        self.card_dups.grid_columnconfigure(0, weight=1)
        self.card_dups_title = ctk.CTkLabel(self.card_dups, text="👯 DUPLICATES", font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"), text_color="gray")
        self.card_dups_title.grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")
        self.lbl_kpi_dups = ctk.CTkLabel(self.card_dups, text="-", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        self.lbl_kpi_dups.grid(row=1, column=0, padx=15, pady=(0, 12), sticky="w")
        
        # KPI Card 4: Health Score
        self.card_health = ctk.CTkFrame(kpi_frame)
        self.card_health.grid(row=0, column=3, padx=5, sticky="ew")
        self.card_health.grid_columnconfigure(0, weight=1)
        self.card_health_title = ctk.CTkLabel(self.card_health, text="🩺 HEALTH SCORE", font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"), text_color="gray")
        self.card_health_title.grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")
        self.lbl_kpi_health = ctk.CTkLabel(self.card_health, text="-", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        self.lbl_kpi_health.grid(row=1, column=0, padx=15, pady=(0, 12), sticky="w")
        
        # Detailed Issues Table
        self.issues_frame = ctk.CTkFrame(tab, corner_radius=8)
        self.issues_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.issues_frame.grid_columnconfigure(0, weight=1)
        self.issues_frame.grid_rowconfigure(1, weight=1)
        
        table_lbl = ctk.CTkLabel(self.issues_frame, text="Detailed Diagnostic Issues Report", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"))
        table_lbl.grid(row=0, column=0, padx=15, pady=(12, 5), sticky="w")
        
        diag_scroll_y = ctk.CTkScrollbar(self.issues_frame, orientation="vertical")
        diag_scroll_y.grid(row=1, column=1, sticky="ns")
        
        self.tree_diag = ttk.Treeview(self.issues_frame, yscrollcommand=diag_scroll_y.set, show="headings")
        self.tree_diag.grid(row=1, column=0, sticky="nsew")
        diag_scroll_y.configure(command=self.tree_diag.yview)
        
        # Setup initial dataset columns
        self.configure_diagnostics_columns('dataset')

    def configure_diagnostics_columns(self, file_type):
        """Reconfigures Treeview columns dynamically based on loaded type (dataset vs code)."""
        if file_type == 'dataset':
            self.tree_diag["columns"] = ("column", "type", "nulls", "outliers", "health")
            self.tree_diag.heading("column", text="Column Name")
            self.tree_diag.heading("type", text="Data Type")
            self.tree_diag.heading("nulls", text="Missing (Null) Values")
            self.tree_diag.heading("outliers", text="Outliers Detected")
            self.tree_diag.heading("health", text="Health Score (%)")
            
            for col in ("column", "type", "nulls", "outliers", "health"):
                self.tree_diag.column(col, width=120, anchor=tk.CENTER)
        else:  # code
            self.tree_diag["columns"] = ("line", "category", "description", "severity")
            self.tree_diag.heading("line", text="Line")
            self.tree_diag.heading("category", text="Category")
            self.tree_diag.heading("description", text="Issue Description")
            self.tree_diag.heading("severity", text="Severity")
            
            self.tree_diag.column("line", width=60, anchor=tk.CENTER)
            self.tree_diag.column("category", width=120, anchor=tk.CENTER)
            self.tree_diag.column("description", width=420, anchor=tk.W)
            self.tree_diag.column("severity", width=100, anchor=tk.CENTER)

    def setup_visualizer_tab(self):
        tab = self.tabview.tab("📈 Visualizer")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        self.visualizer_frame = ctk.CTkFrame(tab, corner_radius=8)
        self.visualizer_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.visualizer_frame.grid_columnconfigure(0, weight=1)
        self.visualizer_frame.grid_rowconfigure(0, weight=1)
        
        self.lbl_visualizer_placeholder = ctk.CTkLabel(
            self.visualizer_frame, 
            text="Please load a file and run diagnostics to generate charts.",
            font=ctk.CTkFont(family="Segoe UI", size=14, slant="italic"),
            text_color="gray"
        )
        self.lbl_visualizer_placeholder.grid(row=0, column=0, padx=20, pady=20)

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
        self.root.after(15, self.apply_appearance_theme)
        
    def apply_appearance_theme(self):
        resolved_mode = ctk.get_appearance_mode()
        self.update_treeview_styles(resolved_mode)
        if self.last_issues:
            self.update_visualizer_chart(self.last_issues, self.last_file_type)

    def update_treeview_styles(self, mode=None):
        """Forces the global Tkinter ttk style map to match CustomTkinter color schemas."""
        if mode is None:
            mode = ctk.get_appearance_mode()
            
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
            
        if mode == "Dark":
            bg_color = "#2a2d2e"
            fg_color = "#ffffff"
            field_bg = "#2a2d2e"
            selected_bg = "#1f538d"
            selected_fg = "#ffffff"
            heading_bg = "#1b1d1e"
            heading_fg = "#ffffff"
        else:  # Light
            bg_color = "#ffffff"
            fg_color = "#000000"
            field_bg = "#ffffff"
            selected_bg = "#3a7ebf"
            selected_fg = "#ffffff"
            heading_bg = "#f2f2f2"
            heading_fg = "#000000"
            
        style.configure("Treeview", 
                        background=bg_color,
                        foreground=fg_color,
                        fieldbackground=field_bg,
                        rowheight=28,
                        font=("Segoe UI", 10))
                        
        style.map("Treeview", 
                  background=[("selected", selected_bg)],
                  foreground=[("selected", selected_fg)])
                  
        style.configure("Treeview.Heading",
                        background=heading_bg,
                        foreground=heading_fg,
                        relief="flat",
                        font=("Segoe UI", 10, "bold"))
                        
        style.map("Treeview.Heading",
                  background=[("active", heading_bg)],
                  foreground=[("active", heading_fg)])

    def update_visualizer_chart(self, issues, file_type=None):
        """Generates and embeds a matplotlib quality status chart."""
        if file_type is None:
            file_type = self.last_file_type
            
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
            
        self.lbl_visualizer_placeholder.grid_forget()
        
        mode = ctk.get_appearance_mode()
        is_dark = (mode == "Dark")
        frame_bg = "#2b2b2b" if is_dark else "#f4f5f7"
        text_color = "#ffffff" if is_dark else "#2c3e50"
        
        self.visualizer_frame.configure(fg_color=frame_bg)
        
        if file_type == 'dataset':
            cols = list(issues["columns"].keys())
            scores = [issues["columns"][c]["health_score"] for c in cols]
            
            num_cols = len(cols)
            fig_height = max(4, min(7, num_cols * 0.45))
            
            fig, ax = plt.subplots(figsize=(7.5, fig_height), dpi=100)
            fig.patch.set_facecolor(frame_bg)
            ax.set_facecolor(frame_bg)
            
            bar_colors = []
            for s in scores:
                if s >= 80:
                    bar_colors.append("#2ecc71")
                elif s >= 50:
                    bar_colors.append("#f1c40f")
                else:
                    bar_colors.append("#e74c3c")
                    
            bars = ax.barh(cols, scores, color=bar_colors, height=0.55)
            
            ax.tick_params(colors=text_color, labelsize=9)
            ax.xaxis.label.set_color(text_color)
            ax.yaxis.label.set_color(text_color)
            ax.set_title("Column Quality Health Scores (%)", color=text_color, fontsize=12, fontweight="bold", pad=15)
            ax.set_xlabel("Health Score (%)", color=text_color, fontsize=10)
            ax.set_xlim(0, 108)
            
            for bar in bars:
                width = bar.get_width()
                ax.text(width + 1.5, bar.get_y() + bar.get_height()/2, f"{int(width)}%", 
                        va='center', ha='left', color=text_color, fontsize=9, fontweight='bold')
                
            for spine in ["top", "right", "left", "bottom"]:
                ax.spines[spine].set_color("none")
                
            ax.grid(axis='x', linestyle='--', alpha=0.3, color=text_color)
            
        else:  # code
            severities = {"Critical": 0, "Warning": 0, "Info": 0}
            for issue in issues.get("issues", []):
                sev = issue.get("severity", "Info")
                if sev in severities:
                    severities[sev] += 1
                else:
                    severities["Info"] += 1
                    
            labels = list(severities.keys())
            counts = list(severities.values())
            
            fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=100)
            fig.patch.set_facecolor(frame_bg)
            ax.set_facecolor(frame_bg)
            
            colors = ["#e74c3c", "#f1c40f", "#3498db"]  # Red, Yellow, Blue
            bars = ax.bar(labels, counts, color=colors, width=0.45)
            
            ax.tick_params(colors=text_color, labelsize=10)
            ax.xaxis.label.set_color(text_color)
            ax.yaxis.label.set_color(text_color)
            ax.set_title("Code Issues Severity Breakdown", color=text_color, fontsize=13, fontweight="bold", pad=15)
            ax.set_ylabel("Count", color=text_color, fontsize=11)
            
            max_count = max(counts) if counts else 0
            ax.set_ylim(0, max_count + 1 if max_count > 0 else 5)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.15, f"{int(height)}", 
                        ha='center', va='bottom', color=text_color, fontsize=10, fontweight='bold')
                
            for spine in ["top", "right", "left", "bottom"]:
                ax.spines[spine].set_color("none")
                
            ax.grid(axis='y', linestyle='--', alpha=0.3, color=text_color)
            
        fig.tight_layout()
        
        self.canvas = FigureCanvasTkAgg(fig, master=self.visualizer_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        self.visualizer_frame.grid_columnconfigure(0, weight=1)
        self.visualizer_frame.grid_rowconfigure(0, weight=1)
        
        plt.close(fig)

    def on_load_clicked(self):
        if not self.controller:
            return
            
        filetypes = (
            ("All Supported Files", "*.csv *.xlsx *.xls *.json *.py *.js *.ts *.html *.css *.cpp *.c *.h *.java *.cs *.go *.rs *.php *.sh *.sql"),
            ("Tabular Datasets", "*.csv *.xlsx *.xls *.json"),
            ("Programming Code Files", "*.py *.js *.ts *.html *.css *.cpp *.c *.h *.java *.cs *.go *.rs *.php *.sh *.sql"),
            ("All files", "*.*")
        )
        filepath = filedialog.askopenfilename(parent=self.root, title="Open File", initialdir="/", filetypes=filetypes)
        
        if filepath:
            self.lbl_status.configure(text="Loading file...", text_color="#34495e")
            self.root.update_idletasks()
            self.controller.load_dataset(filepath)
            
    def on_diagnose_clicked(self):
        if self.controller:
            self.controller.run_diagnostics()
            
    def on_heal_clicked(self):
        if self.controller:
            self.controller.heal_dataset()
            
    def on_export_clicked(self):
        if not self.controller:
            return
            
        file_type = getattr(self, 'last_file_type', 'dataset')
        if file_type == 'dataset':
            filetypes = (
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx"),
                ("JSON files", "*.json")
            )
            filepath = filedialog.asksaveasfilename(parent=self.root, title="Export Cleaned Dataset", defaultextension=".csv", filetypes=filetypes)
        else:
            filepath = filedialog.asksaveasfilename(parent=self.root, title="Export Cleaned Code")
            
        if filepath:
            self.controller.export_dataset(filepath)

    def display_data(self, df_or_code, file_type):
        """Switches dynamically between dataset table and code textbox viewer."""
        self.last_file_type = file_type
        
        self.btn_diagnose.configure(state="normal")
        self.btn_heal.configure(state="normal")
        self.btn_export.configure(state="normal")
        
        if file_type == 'dataset':
            # Toggle widget packing
            self.textbox_code.grid_forget()
            self.tree_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            
            # Clear & populate grid
            self.tree.delete(*self.tree.get_children())
            columns = list(df_or_code.columns)
            self.tree["columns"] = columns
            
            for col in columns:
                self.tree.heading(col, text=str(col))
                self.tree.column(col, width=120, minwidth=100)
                
            preview_df = df_or_code.head(100)
            for index, row in preview_df.iterrows():
                values = [str(val) for val in row.values]
                self.tree.insert("", tk.END, values=values)
                
        else:  # code
            # Toggle widget packing
            self.tree_frame.grid_forget()
            self.textbox_code.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            
            # Populate text box
            self.textbox_code.configure(state="normal")
            self.textbox_code.delete("1.0", tk.END)
            self.textbox_code.insert("1.0", df_or_code)
            self.textbox_code.configure(state="disabled")
            
        # Shift focus to preview tab
        self.tabview.set("📊 Preview")
            
    def display_diagnostics(self, issues, file_type):
        """Displays diagnostic results, updates KPI cards and tables, renders charts."""
        self.last_issues = issues
        self.last_file_type = file_type
        
        if file_type == 'dataset':
            self.configure_diagnostics_columns('dataset')
            
            col_scores = [c["health_score"] for c in issues["columns"].values()]
            avg_health = sum(col_scores) / len(col_scores) if col_scores else 100
            avg_health = round(avg_health)
            
            # Reset card properties to standard
            self.card_rows_title.configure(text="📋 TOTAL ROWS")
            self.lbl_kpi_rows.configure(text=f"{issues['total_rows']:,}")
            
            self.card_cols_title.configure(text="📊 TOTAL COLUMNS")
            self.lbl_kpi_cols.configure(text=f"{issues['total_cols']:,}")
            
            dup_val = issues['duplicates']
            self.card_dups_title.configure(text="👯 DUPLICATES")
            self.lbl_kpi_dups.configure(text=f"{dup_val:,}")
            if dup_val > 0:
                self.lbl_kpi_dups.configure(text_color="#e74c3c")
            else:
                self.lbl_kpi_dups.configure(text_color="#2ecc71")
                
            self.card_health_title.configure(text="🩺 HEALTH SCORE")
            self.lbl_kpi_health.configure(text=f"{avg_health}%")
            if avg_health >= 80:
                self.lbl_kpi_health.configure(text_color="#2ecc71")
            elif avg_health >= 50:
                self.lbl_kpi_health.configure(text_color="#f1c40f")
            else:
                self.lbl_kpi_health.configure(text_color="#e74c3c")
                
            # Populate table
            self.tree_diag.delete(*self.tree_diag.get_children())
            for col, col_info in issues["columns"].items():
                self.tree_diag.insert("", tk.END, values=(
                    col,
                    col_info["dtype"],
                    col_info["nulls"],
                    col_info["outliers"],
                    f"{col_info['health_score']}%"
                ))
                
        else:  # code
            self.configure_diagnostics_columns('code')
            health_score = issues.get("health_score", 100)
            
            # Update KPI Cards
            self.card_rows_title.configure(text="📝 TOTAL LINES")
            self.lbl_kpi_rows.configure(text=f"{issues.get('total_lines', 0):,}")
            
            self.card_cols_title.configure(text="💻 LANGUAGE")
            self.lbl_kpi_cols.configure(text=issues.get("language", "Unknown"))
            
            issues_count = issues.get("issues_count", 0)
            self.card_dups_title.configure(text="⚠️ DETECTED ISSUES")
            self.lbl_kpi_dups.configure(text=f"{issues_count:,}")
            if issues_count > 0:
                self.lbl_kpi_dups.configure(text_color="#e74c3c")
            else:
                self.lbl_kpi_dups.configure(text_color="#2ecc71")
                
            self.card_health_title.configure(text="🩺 CODE HEALTH")
            self.lbl_kpi_health.configure(text=f"{health_score}%")
            if health_score >= 80:
                self.lbl_kpi_health.configure(text_color="#2ecc71")
            elif health_score >= 50:
                self.lbl_kpi_health.configure(text_color="#f1c40f")
            else:
                self.lbl_kpi_health.configure(text_color="#e74c3c")
                
            # Populate table
            self.tree_diag.delete(*self.tree_diag.get_children())
            for issue in issues.get("issues", []):
                self.tree_diag.insert("", tk.END, values=(
                    issue.get("line") if issue.get("line") is not None else "N/A",
                    issue.get("type", "N/A"),
                    issue.get("description", "N/A"),
                    issue.get("severity", "N/A")
                ))
                
        # Render visual charts
        self.update_visualizer_chart(issues, file_type)
        
        # Switch tab focus
        self.tabview.set("🩺 Diagnostics")
        self.set_status("Diagnostics completed successfully!", is_error=False)
        
    def set_status(self, message, is_error=False):
        color = "#e74c3c" if is_error else "#2ecc71"
        self.lbl_status.configure(text=message, text_color=color)
        
    def show_error(self, title, message):
        messagebox.showerror(title, message, parent=self.root)
        
    def show_info(self, title, message):
        messagebox.showinfo(title, message, parent=self.root)
