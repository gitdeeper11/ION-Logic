"""Neural Nernst-Planck PDE solver for ion transport dynamics.

Equation: ∂c/∂t = -∇·J where J = -D∇c - (zF/RT)Dc∇φ + cv

Physical constants:
- F = 96485 C/mol (Faraday constant)
- R = 8.314 J/(mol·K) (Gas constant)
"""

import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple


@dataclass
class TransportProfile:
    """Ion transport profile at a point."""
    concentration: float  # mol/m³
    flux: float  # mol/(m²·s)
    gradient: float  # mol/m⁴
    potential: float  # V


class NernstPlanckSolver:
    """Nernst-Planck equation solver for ion transport."""

    F = 96485.0  # Faraday constant (C/mol)
    R = 8.314  # Gas constant (J/(mol·K))

    def __init__(
        self,
        temperature: float = 298.15,  # K
        ionic_valence: int = 1,
        diffusion_coefficient: float = 1.8e-9,  # m²/s
        convection_velocity: float = 0.0,  # m/s
    ):
        self.T = temperature
        self.z = ionic_valence
        self.D = diffusion_coefficient
        self.v = convection_velocity
        self.RT = self.R * self.T

    def flux(
        self,
        concentration: float,  # mol/m³
        gradient: float,  # mol/m⁴
        potential_gradient: float,  # V/m
    ) -> float:
        """Compute ion flux J = -D∇c - (zF/RT)Dc∇φ + cv."""
        diffusion = -self.D * gradient
        electromigration = -(self.z * self.F / self.RT) * self.D * concentration * potential_gradient
        convection = concentration * self.v
        return diffusion + electromigration + convection

    def time_derivative(
        self,
        concentration: float,
        gradient: float,
        potential_gradient: float,
        divergence: float = 0.0,
    ) -> float:
        """Compute ∂c/∂t = -∇·J."""
        J = self.flux(concentration, gradient, potential_gradient)
        return -divergence * J

    def solve_1d(
        self,
        initial_concentration: List[float],
        x_grid: List[float],
        potential: Callable[[float], float],
        dt: float = 0.001,
        n_steps: int = 100,
    ) -> List[List[float]]:
        """Solve 1D Nernst-Planck equation using finite differences.

        Args:
            initial_concentration: c(x, t=0) at each grid point
            x_grid: spatial grid positions (m)
            potential: function φ(x) returning potential at x
            dt: time step (s)
            n_steps: number of time steps

        Returns:
            List of concentration profiles at each time step
        """
        n_points = len(x_grid)
        dx = x_grid[1] - x_grid[0] if n_points > 1 else 0.01

        c = initial_concentration.copy()
        history = [c.copy()]

        for _ in range(n_steps):
            c_new = c.copy()

            for i in range(1, n_points - 1):
                # Compute gradients using finite differences
                grad_c = (c[i + 1] - c[i - 1]) / (2 * dx)
                phi = potential(x_grid[i])
                phi_next = potential(x_grid[i + 1])
                phi_prev = potential(x_grid[i - 1])
                grad_phi = (phi_next - phi_prev) / (2 * dx)

                # Compute flux divergence
                J_left = self.flux(c[i - 1], grad_c, grad_phi)
                J_right = self.flux(c[i + 1], grad_c, grad_phi)
                div_J = (J_right - J_left) / dx

                # Update concentration
                c_new[i] = c[i] - dt * div_J

            # Boundary conditions: no-flux
            c_new[0] = c_new[1]
            c_new[-1] = c_new[-2]

            c = c_new
            history.append(c.copy())

        return history

    def compute_nifp(
        self,
        concentration: float,
        concentration_gradient: float,
        potential_gradient: float,
    ) -> float:
        """Compute Neural Ion-Flux Path (NIFP) value."""
        return self.flux(concentration, concentration_gradient, potential_gradient)
