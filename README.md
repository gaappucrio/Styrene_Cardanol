# Styrene-Cardanol Copolymerization: Kinetic Parameter Estimation
Access the paper at: https://onlinelibrary.wiley.com/doi/10.1002/mren.201800065

This repository contains a robust, Python-based simulator for estimating kinetic parameters in the copolymerization of Styrene and Cardanol. Originally developed in legacy Fortran, this project has been fully modernized into Python, leveraging the power of `NumPy` and `SciPy` while maintaining 100% mathematical fidelity to the original models.

## 🚀 Features

* **Legacy Data Compatibility:** Includes a custom I/O reader (`FortranReader`) that seamlessly parses legacy Fortran `.dat` files, handling scientific notation (`d0`/`D0`), comments (`!`), and free-format spacing without requiring any changes to the input files.
* **Global Optimization:** Utilizes **Particle Swarm Optimization (PSO)** to escape local minima and find the best initial guesses for the kinetic parameters.
* **Local Refinement:** Implements a custom **Gauss-Newton Regression** algorithm with line search (Law & Bailey) and pseudo-inverse (Moore-Penrose) fallback for highly stable convergence.
* **Stiff ODE Integration:** Uses `scipy.integrate.solve_ivp` with the **Radau** method, specifically tuned for stiff chemical kinetics and complex gel-effect equations.
* **Statistical Analysis:** Automatically calculates degrees of freedom, confidence intervals (Student's t-test), Chi-Square limits, and generates data for Confidence Regions.

## 🧠 How It Works

The simulator architecture is divided into clear, modular components:

1. **Initialization (`leitura.py` & `principal.py`):** Reads the experimental data (`dadosexp.dat`) and the search configuration parameters (`dadosbusca.dat`).
2. **Optimization Engine (`enxame0.py` & `regres0.py`):** Orchestrates the search for the best kinetic parameters to minimize the objective function (the weighted difference between experimental and simulated data).
3. **Chemical Model (`modelo.py`):** Sets up the initial conditions (volumes, initiator concentrations) and calls the ODE solver.
4. **Kinetics & Gel Effect (`res.py`, `taxa_reac.py`, `gel.py`):** Contains the core thermodynamic rules, Arrhenius equations, free-volume theory for the gel effect, and the method of moments for calculating molecular weights ($Mn$ and $Mw$).

## 🛠️ Prerequisites

To run this project, you will need **Python 3.8+**. We highly recommend using `pyenv` and `pyenv-virtualenv` to manage your Python versions and isolate the project dependencies.

## 💻 Installation & Setup (Using `pyenv`)

Follow these steps to clone the repository and set up a clean, isolated environment.

**1. Clone the repository:**
```bash
git clone https://github.com/gaappucrio/Styrene_Cardanol.git
cd Styrene_Cardanol
```
(Note: Replace the URL with your actual GitHub repository URL).

2. Install the required Python version:
If you don't have a modern Python version installed via pyenv, install one (e.g., 3.11.0):

```bash
pyenv install 3.11.0
```
3. Create a virtual environment:
Create an isolated environment specifically for this simulator:

```bash
pyenv virtualenv 3.11.0 kinetics-sim
```
4. Activate the environment locally:
Bind the virtual environment to the project folder so it activates automatically whenever you enter the directory:

```bash
pyenv local kinetics-sim
```
5. Install dependencies:
With the environment activated, install the required mathematical libraries:

```bash
pip install numpy scipy
```
⚙️ Usage
To run a simulation, ensure that your configuration files (dadosexp.dat and dadosbusca.dat) are located in the root directory alongside the Python scripts.

Execute the main orchestrator script:
Example EstimaParCinetico_T110_Copolimerizacao0.4g
```bash
cd EstimaParCinetico_T110_Copolimerizacao0.4gCardanol
cd EstimaParCinetico
cd Estimacao
python principal.py
```
Output Files
Upon successful execution, the simulator will generate the following files in the directory:

relatorio.dat: The main output report containing the number of iterations, final Objective Function, degrees of freedom, statistical Chi-Square limits, and the estimated parameters with their standard deviations.

grafico.dat: Output data tailored for plotting the conversion and molecular weight curves.

RegConf.dat: (Generated if configured) Contains the parameter sets that fall within the statistical confidence region.

📁 Project Structure
principal.py: Main entry point and orchestrator.

leitura.py: Fortran-compatible data parser.

enxame0.py: Particle Swarm Optimization algorithm.

regres0.py: Gauss-Newton regression algorithm.

calcula.py & derivadas.py: Objective function evaluation and numerical Jacobian calculation.

modelo.py: ODE setup and SciPy integration.

res.py & taxa_reac.py: System of differential equations and chemical reaction rates.

gel.py & prop_fisicas.py: Free-volume gel effect theory and physical properties.

variaveis.py & parametros.py: Global state management and structural configurations.

Developed as part of a modernization effort for chemical reaction engineering and kinetic modeling.
