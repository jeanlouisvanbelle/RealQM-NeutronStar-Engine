import numpy as np

class RealQMMacroStellarEngine:
    def __init__(self, grid_size=14, Rs=4.5, omega_0=100.0, K_0=450.0):
        """
        Initializes the General Relativistic Kuramoto Network Engine.
        """
        self.grid_size = grid_size
        self.Rs = Rs
        self.omega_0 = omega_0
        self.K_0 = K_0
        
        # 1. Generate 3D Spatial Grid
        x = np.linspace(-10, 10, grid_size)
        y = np.linspace(-10, 10, grid_size)
        z = np.linspace(-10, 10, grid_size)
        self.X, self.Y, self.Z = np.meshgrid(x, y, z, indexing='ij')
        self.R = np.sqrt(self.X**2 + self.Y**2 + self.Z**2)
        
        # Define Crust Shell Boundaries (Isolating the high-density lattice)
        self.crust_mask = (self.R >= 4.5) & (self.R <= 9.0)
        self.flat_indices = np.where(self.crust_mask.ravel())[0]
        self.N_nodes = len(self.flat_indices)
        
        # Extract active node spatial positions
        self.x_active = self.X.ravel()[self.flat_indices]
        self.y_active = self.Y.ravel()[self.flat_indices]
        self.z_active = self.Z.ravel()[self.flat_indices]
        self.r_active = self.R.ravel()[self.flat_indices]
        
        # 2. Inject GRT Time Dilation to derive Local Natural Frequencies
        self.omega_local = self.omega_0 * np.sqrt(1.0 - self.Rs / self.r_active)
        
        # 3. Geometric Frustration (Toroidal Torques for Magnetar fields)
        phi = np.arctan2(self.y_active, self.x_active)
        self.alpha_local = 0.5 * np.sin(phi)
        
        # Initialize Dynamic Arrays
        self.phases = np.random.uniform(0, 2*np.pi, self.N_nodes)
        self.strain = np.zeros(self.N_nodes)  # Mechanical shear strain
        
    def build_interaction_matrix(self):
        """
        Constructs a sparse interaction adjacency tensor based on spatial 
        proximity, dynamically scaled by mechanical strain.
        """
        dx = self.x_active[:, None] - self.x_active[None, :]
        dy = self.y_active[:, None] - self.y_active[None, :]
        dz = self.z_active[:, None] - self.z_active[None, :]
        dist = np.sqrt(dx**2 + dy**2 + dz**2)
        
        np.fill_diagonal(dist, np.inf)
        
        coupling_matrix = self.K_0 / (dist**3 + 1e-5)
        coupling_matrix[dist > 3.0] = 0.0  # Compact physical cut-off
        
        strain_modulator = 1.0 - (self.strain[:, None] + self.strain[None, :]) / 2.0
        strain_modulator = np.clip(strain_modulator, 0.0, 1.0)
        
        return coupling_matrix * strain_modulator

    def inject_mechanical_fracture(self, intensity=0.95):
        """
        Simulates a localized crust fracture by spiking strain beyond the critical yield.
        """
        target_zone = (self.x_active > 5.0) & (self.y_active > 5.0)
        self.strain[target_zone] = intensity
        print(f"\n[ALERT] Mechanical Fracture Injected! Severed coupling at {np.sum(target_zone)} nodes.")

    def compute_dt(self, phases, coupling_matrix):
        """
        Evaluates the instantaneous General Relativistic Kuramoto phase velocity.
        """
        d_phase = phases[None, :] - phases[:, None]
        phase_torques = np.sin(d_phase - self.alpha_local[:, None])
        network_pull = np.sum(coupling_matrix * phase_torques, axis=1)
        return self.omega_local - network_pull

    def run_avalanche_simulation(self, dt=0.005, total_steps=40):
        """
        Executes explicit Runge-Kutta 4th Order numerical integration.
        """
        print(f"==========================================================")
        print(f"REALQM MACROSCOPIC STELLAR ENGINE V1.0")
        print(f"==========================================================")
        print(f"Active Macro-Nucleon Crust Nodes: {self.N_nodes}")
        print(f"GRT Frequency Variance: Min={np.min(self.omega_local):.2f} Hz, Max={np.max(self.omega_local):.2f} Hz\n")
        
        K_mat = self.build_interaction_matrix()
        
        for step in range(total_steps):
            if step == 10:
                self.inject_mechanical_fracture()
                K_mat = self.build_interaction_matrix()  # Rebuild degraded matrix
            
            # RK4 Integration Steps
            k1 = self.compute_dt(self.phases, K_mat)
            k2 = self.compute_dt(self.phases + 0.5 * dt * k1, K_mat)
            k3 = self.compute_dt(self.phases + 0.5 * dt * k2, K_mat)
            k4 = self.compute_dt(self.phases + dt * k3, K_mat)
            
            self.phases += (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
            self.phases = np.mod(self.phases, 2*np.pi)
            
            # Monitor Phase Coherence (Kuramoto Order Parameter R)
            R_order = np.abs(np.mean(np.exp(1j * self.phases)))
            
            if step % 5 == 0 or step == total_steps - 1:
                print(f"Step {step:02d} | Phase Alignment (R): {R_order:.4f} | Avg Velocity: {np.mean(k1):.2f} rad/s")

# Instantiate and execute the engine
if __name__ == "__main__":
    try:
        engine = RealQMMacroStellarEngine(grid_size=14, Rs=4.5, K_0=450.0)
        engine.run_avalanche_simulation(dt=0.005, total_steps=40)
    except Exception as e:
        print(f"\nExecution error encountered: {e}")
    
    # CRITICAL: This wrapper line holds the exe-window open in Windows environments
    print(f"\n==========================================================")
    input("Simulation complete. Press ENTER to close this window...")
