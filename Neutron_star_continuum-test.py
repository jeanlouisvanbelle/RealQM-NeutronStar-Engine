import numpy as np

class RealQMNormalizedScalingEngine:
    def __init__(self, grid_size=14, Rs=4.5, omega_0=100.0, K_0=450.0):
        self.grid_size = grid_size
        self.Rs = Rs
        self.omega_0 = omega_0
        self.K_0 = K_0
        
        # 1. Continuous Coordinate Spatial Sizing
        x = np.linspace(-10, 10, grid_size)
        y = np.linspace(-10, 10, grid_size)
        z = np.linspace(-10, 10, grid_size)
        
        # Calculate the localized differential volume element: dV = dx * dy * dz
        self.dx = x[1] - x[0]
        self.dV = self.dx ** 3  
        
        self.X, self.Y, self.Z = np.meshgrid(x, y, z, indexing='ij')
        self.R = np.sqrt(self.X**2 + self.Y**2 + self.Z**2)
        
        # 2. Extract Crust Shell Lattice
        self.crust_mask = (self.R >= 4.5) & (self.R <= 9.0)
        self.flat_indices = np.where(self.crust_mask.ravel())
        self.N_nodes = len(self.flat_indices[0])
        
        self.x_active = self.X.ravel()[self.flat_indices]
        self.y_active = self.Y.ravel()[self.flat_indices]
        self.z_active = self.Z.ravel()[self.flat_indices]
        self.r_active = self.R.ravel()[self.flat_indices]
        
        # 3. Time Dilation & Rotational Torques
        self.omega_local = self.omega_0 * np.sqrt(1.0 - self.Rs / self.r_active)
        phi = np.arctan2(self.y_active, self.x_active)
        self.alpha_local = 0.5 * np.sin(phi)
        
        # Seeded Initial Positions
        np.random.seed(42)
        self.phases = np.random.uniform(0, 2*np.pi, self.N_nodes)
        self.strain = np.zeros(self.N_nodes)
        
    def build_interaction_matrix(self):
        dx = self.x_active[:, None] - self.x_active[None, :]
        dy = self.y_active[:, None] - self.y_active[None, :]
        dz = self.z_active[:, None] - self.z_active[None, :]
        dist = np.sqrt(dx**2 + dy**2 + dz**2)
        np.fill_diagonal(dist, np.inf)
        
        # Near-field interactions mapping field integrations
        coupling_matrix = self.K_0 / (dist**3 + 1e-5)
        coupling_matrix[dist > 3.0] = 0.0
        
        strain_modulator = 1.0 - (self.strain[:, None] + self.strain[None, :]) / 2.0
        strain_modulator = np.clip(strain_modulator, 0.0, 1.0)
        return coupling_matrix * strain_modulator

    def inject_global_fracture(self):
        target_zone = (self.r_active > 8.3)
        self.strain[target_zone] = 0.99

    def compute_dt(self, phases, coupling_matrix):
        d_phase = phases[None, :] - phases[:, None]
        phase_torques = np.sin(d_phase - self.alpha_local[:, None])
        
        # CRITICAL CONTINUUM FIELD STEP: Multiply by dV to turn discrete sum into spatial integral
        network_pull = np.sum(coupling_matrix * phase_torques, axis=1) * self.dV
        return self.omega_local - network_pull

    def simulate_post_snap_variance(self, dt=0.005, steps=15):
        K_mat = self.build_interaction_matrix()
        for step in range(steps):
            if step == 12:
                self.inject_global_fracture()
                K_mat = self.build_interaction_matrix()
                
            k1 = self.compute_dt(self.phases, K_mat)
            k2 = self.compute_dt(self.phases + 0.5 * dt * k1, K_mat)
            k3 = self.compute_dt(self.phases + 0.5 * dt * k2, K_mat)
            k4 = self.compute_dt(self.phases + dt * k3, K_mat)
            self.phases = np.mod(self.phases + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4), 2*np.pi)
            
        decoupled_mask = (self.r_active > 8.3)
        final_velocities = self.compute_dt(self.phases, K_mat)
        return np.std(final_velocities[decoupled_mask])

if __name__ == "__main__":
    print("=================================================================")
    print(" VOLUME-NORMALIZED REALQM SCALING SIMULATOR - CONTINUUM STUDY")
    print("=================================================================\n")
    
    resolutions = [14, 20, 26, 32]
    
    for res in resolutions:
        try:
            engine = RealQMNormalizedScalingEngine(grid_size=res, Rs=4.5, K_0=450.0)
            post_snap_var = engine.simulate_post_snap_variance()
            print(f"Grid Density: {res:2d}^3 | Total Nodes: {engine.N_nodes:4d} | Differential Volume (dV): {engine.dV:6.4f} | Shell Post-Snap Variance: {post_snap_var:8.4f} rad/s")
        except Exception as e:
            print(f"Grid Density: {res:2d}^3 | Run aborted: {e}")
            
    print("\n-----------------------------------------------------------------")
    input("Field continuum sweep complete. Press ENTER to close...")

