import numpy as np

class RealQMMacroStellarVisualEngine:
    def __init__(self, grid_size=14, Rs=4.5, omega_0=100.0, K_0=450.0):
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
        
        # Define Crust Shell Boundaries
        self.crust_mask = (self.R >= 4.5) & (self.R <= 9.0)
        self.flat_indices = np.where(self.crust_mask.ravel())
        self.N_nodes = len(self.flat_indices[0])
        
        # Extract active node spatial positions
        self.x_active = self.X.ravel()[self.flat_indices]
        self.y_active = self.Y.ravel()[self.flat_indices]
        self.z_active = self.Z.ravel()[self.flat_indices]
        self.r_active = self.R.ravel()[self.flat_indices]
        
        # 2. Inject GRT Time Dilation
        self.omega_local = self.omega_0 * np.sqrt(1.0 - self.Rs / self.r_active)
        
        # 3. Geometric Toroidal Frustration
        phi = np.arctan2(self.y_active, self.x_active)
        self.alpha_local = 0.5 * np.sin(phi)
        
        # Initialize Arrays
        np.random.seed(42)  # <--- CRITICAL LINE FOR ACCURATE REPLICABILITY
        self.phases = np.random.uniform(0, 2*np.pi, self.N_nodes)
        self.strain = np.zeros(self.N_nodes)

        
    def build_interaction_matrix(self):
        dx = self.x_active[:, None] - self.x_active[None, :]
        dy = self.y_active[:, None] - self.y_active[None, :]
        dz = self.z_active[:, None] - self.z_active[None, :]
        dist = np.sqrt(dx**2 + dy**2 + dz**2)
        
        np.fill_diagonal(dist, np.inf)
        
        coupling_matrix = self.K_0 / (dist**3 + 1e-5)
        coupling_matrix[dist > 3.0] = 0.0
        
        strain_modulator = 1.0 - (self.strain[:, None] + self.strain[None, :]) / 2.0
        strain_modulator = np.clip(strain_modulator, 0.0, 1.0)
        
        return coupling_matrix * strain_modulator

    def inject_mechanical_fracture(self, intensity=0.99):
        """
        Simulates a complete global crust fracture by snapping an ENTIRE 
        outer layer of the star, creating a clear radial wave front.
        """
        # Target EVERY node sitting in the outermost layer (radial distance > 8.3)
        target_zone = (self.r_active > 8.3)
        self.strain[target_zone] = intensity
        print(f"\n[GLOBAL CRUST SNAP] The entire outer layer has fractured! ({np.sum(target_zone)} nodes broken)")

    def compute_dt(self, phases, coupling_matrix):
        d_phase = phases[None, :] - phases[:, None]
        phase_torques = np.sin(d_phase - self.alpha_local[:, None])
        network_pull = np.sum(coupling_matrix * phase_torques, axis=1)
        return self.omega_local - network_pull

    def render_spatial_profile(self, k1):
        """
        Maps 3D phase velocities into a 1D radial text profile.
        Splits the crust into 10 concentric layers from Core to Surface.
        """
        r_min, r_max = 4.5, 9.0
        bins = np.linspace(r_min, r_max, 11)
        profile_string = ""
        
        for i in range(10):
            # Isolate all nodes belonging to this radial layer
            layer_mask = (self.r_active >= bins[i]) & (self.r_active < bins[i+1])
            if np.sum(layer_mask) == 0:
                profile_string += " "
                continue
                
            # Measure the phase variance (velocity chaos) in this specific layer
            layer_velocities = k1[layer_mask]
            v_std = np.std(layer_velocities)
            
            # Determine visual symbol based on localized phase turbulence
            # New Recalibrated Thresholds

            if v_std < 100.0:
                    profile_string += "="  # Quiet baseline state
            elif v_std < 250.0:
                    profile_string += "~"  # Normal relativistic sloshing
            else:
                    profile_string += "*"  # True catastrophic phase-breakout            
                
        return profile_string

    def run_avalanche_simulation(self, dt=0.005, total_steps=40):
        print(f"=================================================================")
        print(f"REALQM MACROSCOPIC STELLAR ENGINE V2.0 - RADIAL WAVE MAPPING")
        print(f"=================================================================")
        print(f"Active Crust Nodes: {self.N_nodes} | Coupling Baseline (K_0): {self.K_0}")
        print(f"GRT Dilation Variance: Core={np.min(self.omega_local):.2f} Hz -> Surface={np.max(self.omega_local):.2f} Hz")
        print(f"-----------------------------------------------------------------")
        print(f"Step  | Alignment (R) | Avg Vel  | Radial Map [Core --------> Surface]")
        print(f"-----------------------------------------------------------------")
        
        K_mat = self.build_interaction_matrix()
        
        for step in range(total_steps):
            if step == 12:  # Inject fracture at step 12
                self.inject_mechanical_fracture()
                K_mat = self.build_interaction_matrix()
            
            # RK4 Solver Core
            k1 = self.compute_dt(self.phases, K_mat)
            k2 = self.compute_dt(self.phases + 0.5 * dt * k1, K_mat)
            k3 = self.compute_dt(self.phases + 0.5 * dt * k2, K_mat)
            k4 = self.compute_dt(self.phases + dt * k3, K_mat)
            
            self.phases += (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
            self.phases = np.mod(self.phases, 2*np.pi)
            
            R_order = np.abs(np.mean(np.exp(1j * self.phases)))
            
            # Print state every single step to track the wave front propagation
            spatial_map = self.render_spatial_profile(k1)
            print(f"Step {step:02d} | R: {R_order:.4f}     | {np.mean(k1):6.2f}     | [{spatial_map}]")

# Instantiate and execute the system
if __name__ == "__main__":
    try:
        engine = RealQMMacroStellarVisualEngine(grid_size=14, Rs=4.5, K_0=450.0)
        engine.run_avalanche_simulation(dt=0.005, total_steps=35)
    except Exception as e:
        print(f"\nExecution error: {e}")
    
    print(f"-----------------------------------------------------------------")
    input("Simulation complete. Press ENTER to close this window...")
