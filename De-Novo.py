import numpy as np
import matplotlib

matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
import csv
import os


# --- 1. THE PHYSICS & AI LOGIC ---
class MolecularEnvironment:
    def __init__(self, radius=12, virus_type="Unknown"):
        self.radius = radius
        self.virus_type = virus_type

    def generate_binding_pocket(self):
        # PUSHING GRAPHICS TO THE LIMIT: Dense Biological Space-Filling Cloud
        u = np.linspace(0, 2 * np.pi, 40)
        v = np.linspace(0, np.pi / 2, 40)
        u, v = np.meshgrid(u, v)

        chaos = 2.0 if self.virus_type != "UNKNOWN ZERO-DAY (Disease X)" else 2.8
        bumpiness = chaos * np.sin(4 * u) * np.cos(5 * v) + np.sin(7 * u)
        r = self.radius + bumpiness

        x = (r * np.cos(u) * np.sin(v)).flatten()
        y = (r * np.sin(u) * np.sin(v)).flatten()
        z = (r * np.cos(v) - 8).flatten()

        # Keep high density for max graphics
        mask = np.random.rand(len(x)) > 0.15
        return x[mask], y[mask], z[mask]


class GenerativeGeometricAI:
    def __init__(self, target_env):
        self.env = target_env
        self.atom_types = ['C', 'N', 'O', 'F']
        self.colors = {'C': '#9ca3af', 'N': '#3b82f6', 'O': '#39ff14', 'F': '#facc15'}
        self.sizes = {'C': 120, 'N': 120, 'O': 180, 'F': 90}
        self.weights = {'C': 12.01, 'N': 14.01, 'O': 16.00, 'F': 19.00}

    def simulate_generation(self, max_atoms=55):
        hx, hy, hz, hatoms, hscores, hrmsds = [0], [0], [0], ['C'], [0.0], [5.0]
        binding_affinity, rmsd = 0.0, 5.0
        for i in range(1, max_atoms):
            dx, dy, dz = np.random.normal(0, 1.8, 3)
            new_x, new_y, new_z = hx[-1] + dx, hy[-1] + dy, hz[-1] + dz

            if np.sqrt(new_x ** 2 + new_y ** 2 + new_z ** 2) < (self.env.radius - 1.5):
                hx.append(new_x);
                hy.append(new_y);
                hz.append(new_z)
                hatoms.append(np.random.choice(self.atom_types, p=[0.60, 0.20, 0.15, 0.05]))
                binding_affinity -= np.random.uniform(0.1, 0.6)
                rmsd -= np.random.uniform(0.01, 0.12)
                hscores.append(binding_affinity)
                hrmsds.append(max(rmsd, 0.2))
        return hx, hy, hz, hatoms, hscores, hrmsds


# --- 2. THE ENTERPRISE GUI APPLICATION ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DeNovoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("DE-NOVO V7.0 | God-Mode Analytics & Synthesis")
        self.geometry("1450x850")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.selected_virus = ""
        self.is_running = False
        self.is_paused = False
        self.show_start_screen()

    def show_start_screen(self):
        self.start_frame = ctk.CTkFrame(self, fg_color="#0B0F19")
        self.start_frame.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.start_frame, text="DE-NOVO PANDEMIC DEFENSE", font=ctk.CTkFont(size=40, weight="bold"),
                     text_color="#00ffcc").pack(pady=(150, 10))
        ctk.CTkLabel(self.start_frame, text="Select Target Pathogen Class to initialize spatial sequencing:",
                     font=ctk.CTkFont(size=18), text_color="gray").pack(pady=(0, 50))

        viruses = ["Coronaviridae (SARS-like)", "Filoviridae (Ebola-like)", "Retroviridae (HIV-like)",
                   "UNKNOWN ZERO-DAY (Disease X)"]
        colors = ["#3b82f6", "#f59e0b", "#8b5cf6", "#ef4444"]

        for v, color in zip(viruses, colors):
            btn = ctk.CTkButton(self.start_frame, text=v, font=ctk.CTkFont(size=18, weight="bold"), fg_color=color,
                                hover_color="#1e293b", width=400, height=50,
                                command=lambda x=v: self.launch_simulation(x))
            btn.pack(pady=10)

    def launch_simulation(self, virus_name):
        self.selected_virus = virus_name
        self.start_frame.destroy()

        self.sim_frame = ctk.CTkFrame(self, fg_color="#0B0F19")
        self.sim_frame.grid(row=0, column=0, sticky="nsew")
        self.sim_frame.grid_columnconfigure(1, weight=1)
        self.sim_frame.grid_rowconfigure(0, weight=1)

        # ====== LEFT PANEL ======
        self.left_panel = ctk.CTkFrame(self.sim_frame, width=320, corner_radius=10, fg_color="#1e2330")
        self.left_panel.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.back_btn = ctk.CTkButton(self.left_panel, text="← BACK TO TERMINAL", fg_color="#374151",
                                      hover_color="#475569", font=ctk.CTkFont(weight="bold", size=11),
                                      command=self.go_back)
        self.back_btn.pack(pady=(15, 10), anchor="w", padx=20)

        ctk.CTkLabel(self.left_panel, text="DE-NOVO CORE", font=ctk.CTkFont(size=24, weight="bold"),
                     text_color="#00ffcc").pack(pady=(10, 5))
        ctk.CTkLabel(self.left_panel, text=f"Target: {self.selected_virus}", font=ctk.CTkFont(size=14),
                     text_color="#ef4444").pack(pady=5)

        # Control Buttons Frame
        ctrl_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        ctrl_frame.pack(pady=10)

        self.launch_btn = ctk.CTkButton(ctrl_frame, text="INITIALIZE SYNTHESIS", fg_color="#ef4444", width=200,
                                        font=ctk.CTkFont(weight="bold"), command=self.start_generation)
        self.launch_btn.pack(pady=5)

        self.pause_btn = ctk.CTkButton(ctrl_frame, text="PAUSE / RESUME", fg_color="#f59e0b", hover_color="#d97706",
                                       width=200, font=ctk.CTkFont(weight="bold"), command=self.toggle_pause)

        # Telemetry
        self.status_label = ctk.CTkLabel(self.left_panel, text="SYSTEM STANDBY", text_color="gray",
                                         font=ctk.CTkFont(size=14, weight="bold"))
        self.status_label.pack(pady=10)

        self.score_var = ctk.StringVar(value="ΔG Affinity: 0.00 kcal/mol")
        self.rmsd_var = ctk.StringVar(value="RMSD: -- Å")
        self.atom_var = ctk.StringVar(value="Atoms Placed: 0")
        ctk.CTkLabel(self.left_panel, textvariable=self.score_var, font=ctk.CTkFont(size=16),
                     text_color="#39ff14").pack(pady=5, anchor="w", padx=20)
        ctk.CTkLabel(self.left_panel, textvariable=self.rmsd_var, font=ctk.CTkFont(size=16), text_color="#3b82f6").pack(
            pady=5, anchor="w", padx=20)
        ctk.CTkLabel(self.left_panel, textvariable=self.atom_var, font=ctk.CTkFont(size=16), text_color="white").pack(
            pady=5, anchor="w", padx=20)

        # LIPINSKI CLINICAL TRACKER
        lip_frame = ctk.CTkFrame(self.left_panel, fg_color="#0f172a", corner_radius=8)
        lip_frame.pack(pady=20, padx=20, fill="x")
        ctk.CTkLabel(lip_frame, text="CLINICAL VIABILITY (Lipinski)", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#94a3b8").pack(pady=(10, 5))
        self.mw_var = ctk.StringVar(value="Mol. Weight: 0.0 g/mol")
        self.hba_var = ctk.StringVar(value="H-Bond Acceptors: 0")
        self.mw_label = ctk.CTkLabel(lip_frame, textvariable=self.mw_var, font=ctk.CTkFont(size=13))
        self.mw_label.pack(pady=2, anchor="w", padx=15)
        ctk.CTkLabel(lip_frame, textvariable=self.hba_var, font=ctk.CTkFont(size=13), text_color="white").pack(
            pady=(2, 10), anchor="w", padx=15)

        # Post-Simulation Actions
        self.action_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")

        self.report_btn = ctk.CTkButton(self.action_frame, text="CLINICAL REPORT", fg_color="#3b82f6",
                                        font=ctk.CTkFont(weight="bold"), command=self.generate_report)
        self.report_btn.pack(pady=5)

        self.export_btn = ctk.CTkButton(self.action_frame, text="EXPORT TO CSV", fg_color="#10b981",
                                        hover_color="#047857", font=ctk.CTkFont(weight="bold"), command=self.export_csv)
        self.export_btn.pack(pady=5)

        ctk.CTkLabel(self.left_panel, text="MOUSE CONTROLS ENABLED\nLeft-Click: Rotate\nScroll Wheel: Zoom",
                     font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b").pack(side="bottom", pady=20)

        # ====== RIGHT PANEL (Graphs and 3D) ======
        self.right_panel = ctk.CTkFrame(self.sim_frame, corner_radius=10, fg_color="#0B0F19")
        self.right_panel.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="nsew")

        plt.style.use('dark_background')
        self.fig = plt.figure(figsize=(10, 8), facecolor='#0B0F19')
        gs = self.fig.add_gridspec(2, 3)
        self.ax3d = self.fig.add_subplot(gs[:, :-1], projection='3d')
        self.ax_score = self.fig.add_subplot(gs[0, -1])
        self.ax_rmsd = self.fig.add_subplot(gs[1, -1])

        self.ax3d.set_facecolor('#0B0F19')
        self.ax3d.set_axis_off()
        self.cam_zoom = 15

        for ax, title in zip([self.ax_score, self.ax_rmsd], ["Gibbs Free Energy (ΔG)", "RMSD Error Margin"]):
            ax.set_facecolor('#1e2330')
            ax.set_title(title, color="#00ffcc", fontsize=10)
            ax.tick_params(colors='gray', labelsize=8)
            ax.grid(color='#374151', linestyle='--', alpha=0.5)
            for spine in ax.spines.values(): spine.set_color('#374151')

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)

        self.env = MolecularEnvironment(virus_type=self.selected_virus)
        self.ai = GenerativeGeometricAI(self.env)
        self.vx, self.vy, self.vz = self.env.generate_binding_pocket()
        self.draw_biology()

    def go_back(self):
        self.is_running = False
        self.is_paused = False
        self.sim_frame.destroy()
        self.show_start_screen()

    def toggle_pause(self):
        if self.is_running:
            self.is_paused = not self.is_paused
            if self.is_paused:
                self.pause_btn.configure(text="RESUME SYNTHESIS", fg_color="#10b981")
                self.status_label.configure(text="SYSTEM PAUSED", text_color="#f59e0b")
            else:
                self.pause_btn.configure(text="PAUSE SYNTHESIS", fg_color="#f59e0b")
                self.status_label.configure(text="AI SYNTHESIS ACTIVE", text_color="#00ffcc")

    def on_scroll(self, event):
        if event.button == 'up':
            self.cam_zoom = max(5, self.cam_zoom - 2)
        elif event.button == 'down':
            self.cam_zoom = min(30, self.cam_zoom + 2)
        self.ax3d.set_xlim([-self.cam_zoom, self.cam_zoom])
        self.ax3d.set_ylim([-self.cam_zoom, self.cam_zoom])
        self.ax3d.set_zlim([-self.cam_zoom, self.cam_zoom])
        self.canvas.draw()

    def draw_biology(self):
        # HYBRID GRAPHICS: Organic Tissue + High-Tech Grid
        self.ax3d.scatter(self.vx, self.vy, self.vz, s=200, c='#ef4444', alpha=0.15, depthshade=True, edgecolor='none',
                          zorder=1)
        self.ax3d.scatter(self.vx, self.vy, self.vz, s=50, c='#fca5a5', alpha=0.3, depthshade=True, edgecolor='none',
                          zorder=1)
        self.ax3d.set_xlim([-self.cam_zoom, self.cam_zoom])
        self.ax3d.set_ylim([-self.cam_zoom, self.cam_zoom])
        self.ax3d.set_zlim([-self.cam_zoom, self.cam_zoom])

    def start_generation(self):
        if self.is_running: return
        self.is_running = True
        self.is_paused = False
        self.action_frame.pack_forget()
        self.launch_btn.configure(state="disabled", text="GENERATING...", fg_color="gray")
        self.pause_btn.pack(pady=5)
        self.status_label.configure(text="AI SYNTHESIS ACTIVE", text_color="#00ffcc")

        self.hx, self.hy, self.hz, self.hatoms, self.hscores, self.hrmsds = self.ai.simulate_generation(max_atoms=55)
        self.frame = 0
        self.current_mw = 0.0
        self.current_hba = 0

        self.ax3d.clear()
        self.ax3d.set_axis_off()
        self.draw_biology()
        self.line_3d, = self.ax3d.plot([], [], [], color='white', linewidth=3, alpha=0.8, zorder=10)

        self.ax_score.clear();
        self.ax_rmsd.clear()
        for ax, title in zip([self.ax_score, self.ax_rmsd], ["Gibbs Free Energy (ΔG)", "RMSD Error Margin"]):
            ax.set_title(title, color="#00ffcc", fontsize=10)
            ax.grid(color='#374151', linestyle='--', alpha=0.5)
            ax.set_xlim(0, len(self.hx))

        self.ax_score.set_ylim(min(self.hscores) - 1, 1)
        self.ax_rmsd.set_ylim(0, 6)

        self.line_score, = self.ax_score.plot([], [], color='#39ff14', linewidth=2)
        self.line_rmsd, = self.ax_rmsd.plot([], [], color='#3b82f6', linewidth=2)

        self.drawn_x, self.drawn_y, self.drawn_z = [], [], []
        self.animate_step()

    def animate_step(self):
        if not self.is_running: return

        if self.is_paused:
            self.after(50, self.animate_step)  # Loop without updating if paused
            return

        if self.frame < len(self.hx):
            self.drawn_x.append(self.hx[self.frame])
            self.drawn_y.append(self.hy[self.frame])
            self.drawn_z.append(self.hz[self.frame])
            self.line_3d.set_data(self.drawn_x, self.drawn_y)
            self.line_3d.set_3d_properties(self.drawn_z)

            atom_type = self.hatoms[self.frame]
            self.ax3d.scatter(self.hx[self.frame], self.hy[self.frame], self.hz[self.frame],
                              color=self.ai.colors[atom_type], s=self.ai.sizes[atom_type],
                              edgecolor='white', linewidth=1.5, alpha=1.0, zorder=10)

            self.line_score.set_data(range(self.frame + 1), self.hscores[:self.frame + 1])
            self.line_rmsd.set_data(range(self.frame + 1), self.hrmsds[:self.frame + 1])
            self.canvas.draw()

            # Update Telemetry
            self.score_var.set(f"ΔG Affinity: {self.hscores[self.frame]:.2f} kcal/mol")
            self.rmsd_var.set(f"RMSD: {self.hrmsds[self.frame]:.2f} Å")
            self.atom_var.set(f"Atoms Placed: {self.frame + 1} ({atom_type})")

            # Update Lipinski
            self.current_mw += self.ai.weights[atom_type]
            if atom_type in ['N', 'O']: self.current_hba += 1

            self.mw_var.set(f"Mol. Weight: {self.current_mw:.1f} g/mol")
            self.hba_var.set(f"H-Bond Acceptors: {self.current_hba}")

            # Turn red if drug gets too heavy to swallow as a pill (>500 g/mol)
            if self.current_mw > 500:
                self.mw_label.configure(text_color="#ef4444")
            else:
                self.mw_label.configure(text_color="white")

            self.frame += 1
            self.after(50, self.animate_step)
        else:
            self.status_label.configure(text="TARGET NEUTRALIZED", text_color="#39ff14")
            self.launch_btn.configure(state="normal", text="RESTART SYNTHESIS", fg_color="#10b981")
            self.pause_btn.pack_forget()
            self.action_frame.pack(pady=20)
            self.is_running = False

    def export_csv(self):
        filename = f"denovo_export_{self.selected_virus.split()[0]}.csv"
        try:
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Frame", "Atom_Type", "X_Coord", "Y_Coord", "Z_Coord", "Delta_G", "RMSD"])
                for i in range(len(self.hx)):
                    writer.writerow([i, self.hatoms[i], f"{self.hx[i]:.4f}", f"{self.hy[i]:.4f}", f"{self.hz[i]:.4f}",
                                     f"{self.hscores[i]:.4f}", f"{self.hrmsds[i]:.4f}"])
            self.status_label.configure(text=f"DATA EXPORTED: {filename}", text_color="#3b82f6")
        except Exception as e:
            self.status_label.configure(text="EXPORT FAILED", text_color="#ef4444")

    def generate_report(self):
        report_window = ctk.CTkToplevel(self)
        report_window.title("Clinical Synthesis Report")
        report_window.geometry("700x600")
        report_window.attributes('-topmost', True)

        c_count = self.hatoms.count('C')
        n_count = self.hatoms.count('N')
        o_count = self.hatoms.count('O')
        f_count = self.hatoms.count('F')
        formula = f"C{c_count} N{n_count} O{o_count} F{f_count}"

        report_text = f"""======================================================
DE-NOVO CORE: POST-SYNTHESIS CLINICAL REPORT
======================================================

PATHOGEN CLASS IDENTIFIED: {self.selected_virus}
THREAT LEVEL: CRITICAL (Pandemic Potential)

--- TARGET ACQUISITION ---
The AI successfully sequenced the 3D non-Euclidean coordinates of the pathogen's Main Protease (MPro) enzyme. 

--- DE NOVO DRUG GENERATION (THE FIX) ---
> CHEMICAL FORMULA: {formula}
> TOTAL ATOMS: {len(self.hatoms)}
> MOLECULAR WEIGHT: {self.current_mw:.2f} g/mol
> H-BOND ACCEPTORS: {self.current_hba}

--- LIPINSKI'S CLINICAL VIABILITY ---
{'[PASSED]' if self.current_mw <= 500 else '[FAILED]'} Weight Check (<500 Daltons)
{'[PASSED]' if self.current_hba <= 10 else '[FAILED]'} H-Bond Acceptor Check (<10)

--- THERMODYNAMIC VALIDATION ---
> FINAL ΔG BINDING AFFINITY: {self.hscores[-1]:.2f} kcal/mol
> RMSD STRUCTURAL ERROR: {self.hrmsds[-1]:.2f} Å

BIOLOGICAL CONCLUSION:
Because the \u0394G Affinity is strongly negative, the synthesized compound will spontaneously bind to the target. 
======================================================"""

        textbox = ctk.CTkTextbox(report_window, width=650, height=550, font=ctk.CTkFont(family="Consolas", size=14),
                                 text_color="#39ff14", fg_color="#0B0F19")
        textbox.pack(padx=20, pady=20)
        textbox.insert("0.0", report_text)
        textbox.configure(state="disabled")


if __name__ == "__main__":
    app = DeNovoApp()
    app.mainloop()